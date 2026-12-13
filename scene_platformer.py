import pygame
import math
import random
import sys

IS_WEB = (sys.platform == "emscripten")

if not pygame.font.get_init():
    pygame.font.init()

WIDTH, HEIGHT = 900, 650
HUD_HEIGHT = 50
TILE_SIZE = 50

FONT_BIG = pygame.font.Font(None, 64)
FONT_MED = pygame.font.Font(None, 34)
FONT_SMALL = pygame.font.Font(None, 24)
FONT_TINY = pygame.font.Font(None, 20)

# Physics tuned for a forgiving, responsive Mario feel
GRAVITY = 0.65
MAX_FALL = 13.5
RUN_SPEED = 5.4
JUMP_VEL = -15.4         # ~175px (3.5 tiles) -> easily clears 3-tile brick rows
DOUBLE_JUMP_VEL = -13.2  # Fun mid-air hop -> reaches every high yellow platform
SPRING_VEL = -21.2       # ~335px (6.5 tiles) -> springs clear Row 5 platforms
COYOTE_FRAMES = 7
JUMP_BUFFER_FRAMES = 7

THEMES = {
    "sunny": {
        "sky_top": (86, 178, 255),
        "sky_bot": (175, 226, 255),
        "hill_far": (104, 194, 128),
        "hill_near": (72, 168, 98),
        "ground": (158, 96, 52),
        "grass": (58, 190, 88),
        "stars": False,
    },
    "sunset": {
        "sky_top": (122, 68, 148),
        "sky_bot": (255, 168, 108),
        "hill_far": (146, 88, 118),
        "hill_near": (108, 62, 92),
        "ground": (132, 78, 56),
        "grass": (218, 148, 52),
        "stars": False,
    },
    "starlight": {
        "sky_top": (18, 24, 58),
        "sky_bot": (48, 58, 118),
        "hill_far": (38, 46, 92),
        "hill_near": (28, 36, 74),
        "ground": (72, 82, 116),
        "grass": (56, 189, 248),
        "stars": True,
    },
}


class PlatformerScene:
    """
    2D Mario-style linear side-scroller overworld:
      Run & Jump -> French École -> Run & Jump -> English School -> Flagpole!
    Implements the shared Overworld Scene contract:
      - reset_after_school(school_lang)
      - is_complete()
      - get_hud_text()
      - handles_multitouch = True
    """
    handles_multitouch = True

    def __init__(self, director, layout, theme_name="sunny"):
        self.director = director
        self.layout = layout
        self.theme = THEMES.get(theme_name, THEMES["sunny"])
        self.tile_size = TILE_SIZE

        # World geometry & entities
        self.solids = []       # list of dicts: {rect, kind, used, bump_y}
        self.oneways = []      # list of pygame.Rect
        self.springs = []      # list of dicts: {rect, bounce_timer}
        self.coins = []        # list of dicts: {rect, base_y, phase}
        self.critters = []     # list of dicts: {rect, vx, alive, squash_timer}
        self.particles = []    # confetti / sparkles
        self.popups = []       # floating "+25" text

        self.school_fr_rect = None
        self.school_en_rect = None
        self.flag_rect = None
        self.flag_top_y = HUD_HEIGHT + 150
        self.flag_y = HUD_HEIGHT + 170
        self.flag_reached = False

        # Player state
        self.player_rect = pygame.Rect(100, 500, 30, 42)
        self.vx = 0.0
        self.vy = 0.0
        self.facing_right = True
        self.on_ground = False
        self.jumps_left = 2
        self.coyote_timer = 0
        self.jump_buffer = 0
        self.invuln_timer = 0
        self.walk_frame = 0.0
        self.spawn_pos = (100, 500)
        self.last_safe_pos = (100, 500)

        # Stage state & banners
        self.state = "PLAYING"  # PLAYING | FLAG_SLIDE
        self.flag_timer = 0
        self.hovered_school = None
        self.banner_msg = ""
        self.banner_timer = 0
        self.coins_collected = 0
        self.total_coins = 0
        self.tick = 0

        # Camera
        self.world_width = WIDTH
        self.camera_x = 0.0

        # Multitouch / on-screen controls (auto-shown on Web/tablet or first touch)
        self.show_touch_ui = IS_WEB
        self.active_fingers = {}  # finger_id -> (x, y)
        self.mouse_touch_pos = None
        self.btn_left = pygame.Rect(24, HEIGHT - 96, 86, 76)
        self.btn_right = pygame.Rect(126, HEIGHT - 96, 86, 76)
        self.btn_jump = pygame.Rect(WIDTH - 122, HEIGHT - 102, 98, 82)
        self.btn_enter = pygame.Rect(WIDTH - 122, HEIGHT - 196, 98, 74)

        # Pre-render facing sprites from director's high-res character sprite
        self._cached_char_key = None
        self.sprite_right = None
        self.sprite_left = None
        self._sync_sprites()

        # Decorative parallax stars/clouds
        self.clouds = [(i * 260 + 80, 95 + (i % 3) * 42, 68 + (i % 2) * 24) for i in range(18)]
        self.stars = [
            (random.randint(10, WIDTH - 10), random.randint(HUD_HEIGHT + 10, 320), random.choice([1, 2]))
            for _ in range(45)
        ]

        self.load_map()

    def _sync_sprites(self):
        char_key = getattr(self.director, "character_key", "pippa")
        if char_key == self._cached_char_key and self.sprite_right is not None:
            return
        self._cached_char_key = char_key
        src = getattr(self.director, "math_player_sprite", None) or self.director.maze_player_sprite
        ow, oh = src.get_size()
        target_h = 44
        target_w = max(1, int(target_h * (ow / max(1, oh))))
        self.sprite_right = pygame.transform.smoothscale(src, (target_w, target_h))
        self.sprite_left = pygame.transform.flip(self.sprite_right, True, False)

    def load_map(self):
        self.solids.clear()
        self.oneways.clear()
        self.springs.clear()
        self.coins.clear()
        self.critters.clear()
        self.school_fr_rect = None
        self.school_en_rect = None
        self.flag_rect = None

        max_cols = max((len(r) for r in self.layout), default=18)
        self.world_width = max(WIDTH, max_cols * self.tile_size)

        for r_idx, row in enumerate(self.layout):
            y = HUD_HEIGHT + r_idx * self.tile_size
            for c_idx, ch in enumerate(row):
                x = c_idx * self.tile_size
                if ch in ("#", "B", "?"):
                    kind = "ground" if (ch == "#" and r_idx >= len(self.layout) - 1) else (
                        "brick" if ch == "B" else ("question" if ch == "?" else "stone")
                    )
                    self.solids.append({
                        "rect": pygame.Rect(x, y, self.tile_size, self.tile_size),
                        "kind": kind,
                        "used": False,
                        "bump_y": 0.0,
                    })
                elif ch == "=":
                    self.oneways.append(pygame.Rect(x, y, self.tile_size, 14))
                elif ch == "^":
                    self.springs.append({
                        "rect": pygame.Rect(x + 4, y + 26, self.tile_size - 8, 24),
                        "bounce_timer": 0,
                    })
                elif ch == "o":
                    self.coins.append({
                        "rect": pygame.Rect(x + 14, y + 14, 22, 22),
                        "base_y": y + 14,
                        "phase": c_idx * 0.45,
                    })
                elif ch == "M":
                    self.critters.append({
                        "rect": pygame.Rect(x + 6, y + 16, 36, 34),
                        "vx": -1.6,
                        "alive": True,
                        "squash_timer": 0,
                    })
                elif ch == "F":
                    # 2-tile-wide, 2-tile-tall schoolhouse sitting flush on ground below
                    self.school_fr_rect = pygame.Rect(x - 10, y - 48, 110, 98)
                elif ch == "E":
                    self.school_en_rect = pygame.Rect(x - 10, y - 48, 110, 98)
                elif ch == "G":
                    pole_h = 280
                    bottom_y = y + self.tile_size
                    self.flag_top_y = bottom_y - pole_h
                    self.flag_y = self.flag_top_y + 18
                    self.flag_rect = pygame.Rect(x + 18, self.flag_top_y, 20, pole_h)
                elif ch == "P":
                    self.player_rect.midbottom = (x + self.tile_size // 2, y + self.tile_size)
                    self.spawn_pos = self.player_rect.midbottom
                    self.last_safe_pos = self.spawn_pos

        self.total_coins = len(self.coins)

    # ---- Overworld Contract Methods ----
    def reset_after_school(self, school_lang):
        self.vx = 0.0
        self.vy = 0.0
        self.jumps_left = 2
        self.active_fingers.clear()
        self.mouse_touch_pos = None
        self.hovered_school = None
        target = self.school_fr_rect if school_lang == "fr" else self.school_en_rect
        if target:
            self.player_rect.midbottom = (target.centerx, target.bottom)
            self.last_safe_pos = self.player_rect.midbottom

    def is_complete(self):
        return (
            self.flag_reached
            and self.director.school_fr_done
            and self.director.school_en_done
        )

    def get_hud_text(self):
        fr_tag = "OK" if self.director.school_fr_done else ("--" if self.school_fr_rect else "N/A")
        en_tag = "OK" if self.director.school_en_done else ("--" if self.school_en_rect else "N/A")
        return f"Coins:{self.coins_collected} | FR:{fr_tag} EN:{en_tag} | Flag"

    # ---- Helpers ----
    def _play_sfx(self, method_name, fallback="play_gem"):
        sfx = getattr(self.director, "sfx", None)
        if not sfx:
            return
        if hasattr(sfx, method_name):
            getattr(sfx, method_name)()
        elif fallback and hasattr(sfx, fallback):
            getattr(sfx, fallback)()

    def _spawn_burst(self, wx, wy, color, count=10):
        for _ in range(count):
            self.particles.append({
                "x": float(wx),
                "y": float(wy),
                "vx": random.uniform(-4.0, 4.0),
                "vy": random.uniform(-7.0, -1.5),
                "color": color,
                "life": random.randint(20, 38),
                "size": random.randint(4, 7),
            })

    def _spawn_popup(self, wx, wy, text, color=(255, 230, 80)):
        self.popups.append({
            "x": float(wx),
            "y": float(wy),
            "text": text,
            "color": color,
            "life": 42,
        })

    def _set_banner(self, msg, frames=110):
        self.banner_msg = msg
        self.banner_timer = frames

    def _active_school_under_player(self):
        if self.school_fr_rect and self.player_rect.colliderect(self.school_fr_rect):
            return "fr"
        if self.school_en_rect and self.player_rect.colliderect(self.school_en_rect):
            return "en"
        return None

    def try_enter_school(self):
        school = self._active_school_under_player()
        if school == "fr":
            if not self.director.school_fr_done:
                self.active_fingers.clear()
                self.mouse_touch_pos = None
                self.director.enter_school("fr")
                return True
            self._play_sfx("play_buzz")
            self._set_banner("ÉCOLE (FR) déjà terminée ! Continue vers la droite ->", 90)
            return True
        elif school == "en":
            if not self.director.school_en_done:
                self.active_fingers.clear()
                self.mouse_touch_pos = None
                self.director.enter_school("en")
                return True
            self._play_sfx("play_buzz")
            self._set_banner("SCHOOL (EN) already complete! Head to the Flagpole ->", 90)
            return True
        return False

    def _trigger_jump(self):
        self.jump_buffer = JUMP_BUFFER_FRAMES

    def _check_door_tap(self, screen_pos):
        """Returns True if a screen tap hit an open school door Pippa is near, or the ENTER touch pad."""
        if self.show_touch_ui and self.hovered_school:
            is_done = self.director.school_fr_done if self.hovered_school == "fr" else self.director.school_en_done
            if not is_done and self.btn_enter.collidepoint(screen_pos):
                return self.try_enter_school()

        world_pos = (screen_pos[0] + self.camera_x, screen_pos[1])
        if self.school_fr_rect and self.school_fr_rect.collidepoint(world_pos):
            if self.player_rect.colliderect(self.school_fr_rect.inflate(60, 40)):
                return self.try_enter_school()
        if self.school_en_rect and self.school_en_rect.collidepoint(world_pos):
            if self.player_rect.colliderect(self.school_en_rect.inflate(60, 40)):
                return self.try_enter_school()
        return False

    # ---- Events ----
    def handle_event(self, event):
        if self.state != "PLAYING":
            return

        # True Multitouch (Android tablet / pygbag)
        if event.type == pygame.FINGERDOWN:
            self.show_touch_ui = True
            pos = (int(event.x * WIDTH), int(event.y * HEIGHT))
            if self._check_door_tap(pos):
                return
            self.active_fingers[event.finger_id] = pos
            if self.btn_jump.collidepoint(pos):
                self._trigger_jump()
            return
        elif event.type == pygame.FINGERMOTION:
            if event.finger_id in self.active_fingers:
                self.active_fingers[event.finger_id] = (int(event.x * WIDTH), int(event.y * HEIGHT))
            return
        elif event.type == pygame.FINGERUP:
            self.active_fingers.pop(event.finger_id, None)
            return

        # Mouse fallback (desktop testing & single-touch web)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._check_door_tap(event.pos):
                return
            if self.show_touch_ui:
                self.mouse_touch_pos = event.pos
                if self.btn_jump.collidepoint(event.pos):
                    self._trigger_jump()
        elif event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
            if self.show_touch_ui:
                self.mouse_touch_pos = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.mouse_touch_pos = None

        # Keyboard
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                self._trigger_jump()
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_DOWN, pygame.K_s, pygame.K_e):
                self.try_enter_school()
            elif event.key == pygame.K_ESCAPE:
                self.director.return_to_menu()
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and self.vy < -5.5:
                self.vy *= 0.72  # Gentle variable jump height for quick taps

        # Gamepad
        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:
                self._trigger_jump()
            elif event.button in (1, 2, 3, 7):
                if not self.try_enter_school() and event.button == 1:
                    self._trigger_jump()
        elif event.type == pygame.JOYBUTTONUP:
            if event.button == 0 and self.vy < -5.5:
                self.vy *= 0.72
        elif event.type == pygame.JOYHATMOTION:
            hx, hy = event.value
            if hy == 1:
                if not self.try_enter_school():
                    self._trigger_jump()

    # ---- Update Loop ----
    def _get_horizontal_input(self):
        move = 0.0
        # Keyboard
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move += 1.0

        # Gamepad stick / hat
        if move == 0.0 and hasattr(self.director, "get_stick_horizontal"):
            hx = self.director.get_stick_horizontal()
            if abs(hx) > 0.25:
                move = max(-1.0, min(1.0, hx))

        # Multitouch / Mouse touch pads
        if move == 0.0:
            touch_points = list(self.active_fingers.values())
            if self.mouse_touch_pos:
                touch_points.append(self.mouse_touch_pos)
            for pt in touch_points:
                if self.btn_left.collidepoint(pt):
                    move = -1.0
                elif self.btn_right.collidepoint(pt):
                    move = 1.0
        return move

    def _update_particles_and_popups(self):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.28
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)

        for pop in self.popups[:]:
            pop["y"] -= 1.2
            pop["life"] -= 1
            if pop["life"] <= 0:
                self.popups.remove(pop)

        for tile in self.solids:
            if tile["bump_y"] < 0:
                tile["bump_y"] = min(0.0, tile["bump_y"] + 1.2)

        for sp in self.springs:
            if sp["bounce_timer"] > 0:
                sp["bounce_timer"] -= 1

    def _bonk_block(self, tile):
        if tile["kind"] == "question" and not tile["used"]:
            tile["used"] = True
            tile["bump_y"] = -9.0
            self.coins_collected += 1
            self.director.score += 25
            self._play_sfx("play_gem")
            cx, cy = tile["rect"].centerx, tile["rect"].top - 6
            self._spawn_burst(cx, cy, (255, 220, 60), 10)
            self._spawn_popup(cx, cy, "+25", (255, 235, 80))
        elif tile["kind"] == "brick":
            tile["bump_y"] = -6.0
            self._play_sfx("play_jump", fallback="play_gem")
            self._spawn_burst(tile["rect"].centerx, tile["rect"].top, (215, 130, 75), 5)

    def _update_critters(self, prev_bottom):
        for c in self.critters[:]:
            if not c["alive"]:
                c["squash_timer"] -= 1
                if c["squash_timer"] <= 0:
                    self.critters.remove(c)
                continue

            c["rect"].x += int(round(c["vx"]))

            # Bounce off walls
            hit_wall = False
            for tile in self.solids:
                if c["rect"].colliderect(tile["rect"]):
                    if c["vx"] > 0:
                        c["rect"].right = tile["rect"].left
                    else:
                        c["rect"].left = tile["rect"].right
                    c["vx"] *= -1
                    hit_wall = True
                    break

            # Turn around at platform edges so critters stay on their ledge
            if not hit_wall:
                probe_x = c["rect"].right + 4 if c["vx"] > 0 else c["rect"].left - 4
                probe = pygame.Rect(probe_x, c["rect"].bottom + 2, 4, 8)
                has_floor = any(probe.colliderect(t["rect"]) for t in self.solids) or any(
                    probe.colliderect(ow) for ow in self.oneways
                )
                if not has_floor or c["rect"].left < 10 or c["rect"].right > self.world_width - 10:
                    c["vx"] *= -1

            # Player vs Critter interaction
            if self.player_rect.colliderect(c["rect"]):
                if self.vy > 0 and prev_bottom <= c["rect"].centery + 10:
                    # Stomp!
                    c["alive"] = False
                    c["squash_timer"] = 24
                    self.vy = -10.0
                    self.jumps_left = 1
                    self.director.score += 50
                    self._play_sfx("play_gem")
                    self._spawn_burst(c["rect"].centerx, c["rect"].centery, (255, 180, 70), 12)
                    self._spawn_popup(c["rect"].centerx, c["rect"].top, "+50", (100, 255, 150))
                elif self.invuln_timer == 0:
                    # Harmless bounce-back (never kills the player!)
                    self.invuln_timer = 50
                    self.vy = -7.5
                    push = -6 if self.player_rect.centerx < c["rect"].centerx else 6
                    self.player_rect.x = max(0, min(self.world_width - self.player_rect.width, self.player_rect.x + push * 3))
                    self._play_sfx("play_buzz")

    def update(self):
        self.tick += 1
        self._sync_sprites()
        self._update_particles_and_popups()

        if self.banner_timer > 0:
            self.banner_timer -= 1
            if self.banner_timer == 0:
                self.banner_msg = ""

        # Celebratory Mario flagpole slide!
        if self.state == "FLAG_SLIDE":
            self.flag_timer -= 1
            target_bottom = self.flag_rect.bottom
            if self.player_rect.bottom < target_bottom:
                self.player_rect.bottom = min(target_bottom, self.player_rect.bottom + 4)
            if self.flag_y < target_bottom - 48:
                self.flag_y = min(target_bottom - 48, self.flag_y + 4)
            if self.flag_timer % 12 == 0:
                self._spawn_burst(
                    self.flag_rect.centerx + random.randint(-30, 30),
                    self.flag_rect.top + random.randint(10, 120),
                    random.choice([(255, 204, 0), (34, 197, 94), (56, 189, 248), (244, 63, 94)]),
                    8,
                )
            if self.flag_timer <= 0:
                self.flag_reached = True
                self.director.advance_level()
            return

        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        # 1. Horizontal locomotion
        move_dir = self._get_horizontal_input()
        self.vx = move_dir * RUN_SPEED
        if move_dir > 0.1:
            self.facing_right = True
            self.walk_frame += 0.25
        elif move_dir < -0.1:
            self.facing_right = False
            self.walk_frame += 0.25
        else:
            self.walk_frame = 0.0

        self.player_rect.x += int(round(self.vx))
        self.player_rect.left = max(0, self.player_rect.left)
        self.player_rect.right = min(self.world_width, self.player_rect.right)

        for tile in self.solids:
            if self.player_rect.colliderect(tile["rect"]):
                if self.vx > 0:
                    self.player_rect.right = tile["rect"].left
                elif self.vx < 0:
                    self.player_rect.left = tile["rect"].right

        # 2. Coyote time, Jump Buffer & Kid-Friendly Double Jump
        if self.on_ground:
            self.coyote_timer = COYOTE_FRAMES
            self.jumps_left = 2
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1
        else:
            self.jumps_left = min(self.jumps_left, 1)

        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        if self.jump_buffer > 0:
            if self.coyote_timer > 0:
                self.vy = JUMP_VEL
                self.on_ground = False
                self.coyote_timer = 0
                self.jump_buffer = 0
                self.jumps_left = 1
                self._play_sfx("play_jump", fallback="play_gem")
            elif self.jumps_left > 0:
                self.vy = DOUBLE_JUMP_VEL
                self.on_ground = False
                self.jump_buffer = 0
                self.jumps_left -= 1
                self._play_sfx("play_jump", fallback="play_gem")
                self._spawn_burst(self.player_rect.centerx, self.player_rect.bottom, (255, 255, 255), 6)

        # 3. Gravity & Vertical Collisions
        prev_bottom = self.player_rect.bottom
        self.vy = min(MAX_FALL, self.vy + GRAVITY)
        self.player_rect.y += int(round(self.vy))
        self.on_ground = False

        # Solid tiles
        for tile in self.solids:
            if self.player_rect.colliderect(tile["rect"]):
                if self.vy > 0:
                    self.player_rect.bottom = tile["rect"].top
                    self.vy = 0.0
                    self.on_ground = True
                    # Remember safe landing spot away from ledge edges
                    if tile["kind"] == "ground":
                        self.last_safe_pos = self.player_rect.midbottom
                elif self.vy < 0:
                    self.player_rect.top = tile["rect"].bottom
                    self.vy = 1.0
                    self._bonk_block(tile)

        # One-way floating platforms (land from above only)
        if self.vy >= 0:
            for plat in self.oneways:
                if self.player_rect.colliderect(plat) and prev_bottom <= plat.top + 8:
                    self.player_rect.bottom = plat.top
                    self.vy = 0.0
                    self.on_ground = True

        # Prevent going above HUD bar
        if self.player_rect.top < HUD_HEIGHT:
            self.player_rect.top = HUD_HEIGHT
            if self.vy < 0:
                self.vy = 0.0

        # Forgiving pit rescue (pop right back onto last safe ledge with a silly toot!)
        if self.player_rect.top > HEIGHT + 30:
            self.player_rect.midbottom = (self.last_safe_pos[0], self.last_safe_pos[1] - 10)
            self.vx = 0.0
            self.vy = -7.0
            self.jumps_left = 1
            self.invuln_timer = 45
            self._play_sfx("play_fart", fallback="play_buzz")
            self._spawn_burst(self.player_rect.centerx, self.player_rect.bottom, (145, 210, 70), 10)
            self._spawn_popup(
                self.player_rect.centerx,
                self.player_rect.top - 10,
                random.choice(["PFFFT!", "TOOT!", "PRRRT!"]),
                (170, 240, 95),
            )
            self._set_banner(random.choice([
                "PFFFT! Hopped back onto safe ground!",
                "TOOT! Good thing pits are bouncy!",
                "PRRRT! Oops, back on solid ground!",
            ]), 80)

        # 4. Springs
        for sp in self.springs:
            if self.player_rect.colliderect(sp["rect"]) and self.vy >= 0:
                self.vy = SPRING_VEL
                self.on_ground = False
                self.jumps_left = 1
                sp["bounce_timer"] = 14
                self._play_sfx("play_spring", fallback="play_jump")
                self._spawn_burst(sp["rect"].centerx, sp["rect"].top, (255, 220, 80), 8)

        # 5. Coins
        for coin in self.coins[:]:
            if self.player_rect.colliderect(coin["rect"]):
                self.coins.remove(coin)
                self.coins_collected += 1
                self.director.score += 10
                self._play_sfx("play_gem")
                self._spawn_burst(coin["rect"].centerx, coin["rect"].centery, (255, 220, 60), 6)
                self._spawn_popup(coin["rect"].centerx, coin["rect"].top, "+10")

        # 6. Critters
        self._update_critters(prev_bottom)

        # 7. School Proximity & Voice Cue
        current_contact = self._active_school_under_player()
        if current_contact and current_contact != self.hovered_school:
            is_done = self.director.school_fr_done if current_contact == "fr" else self.director.school_en_done
            if not is_done:
                msg = (
                    "Entre à l'école !"
                    if current_contact == "fr"
                    else "Tap or press Enter to enter English School!"
                )
                self.director.speech.speak(msg, lang=current_contact)
        self.hovered_school = current_contact

        # 8. Flagpole Check
        if self.flag_rect and self.player_rect.colliderect(self.flag_rect.inflate(16, 0)):
            missing = []
            if not self.director.school_fr_done:
                missing.append("ÉCOLE (FR)")
            if not self.director.school_en_done:
                missing.append("SCHOOL (EN)")

            if missing:
                self._play_sfx("play_buzz")
                self.player_rect.right = self.flag_rect.left - 18
                self.vy = -5.0
                self._set_banner(f"Finish {' & '.join(missing)} before the Flagpole!", 130)
            else:
                self.state = "FLAG_SLIDE"
                self.flag_timer = 95
                self.vx = 0.0
                self.vy = 0.0
                self.player_rect.centerx = self.flag_rect.centerx
                self.director.score += 200
                self._play_sfx("play_level_up", fallback="play_success")
                self._spawn_popup(self.flag_rect.centerx, self.player_rect.top - 10, "STAGE CLEAR! +200", (255, 230, 70))
                self._set_banner("STAGE CLEAR! Bravo!", 95)

        # 9. Smooth 1D Camera Follow
        look_ahead = 90 if self.facing_right else -50
        target_cam = self.player_rect.centerx - WIDTH * 0.42 + look_ahead
        max_cam = max(0, self.world_width - WIDTH)
        target_cam = max(0.0, min(float(max_cam), target_cam))
        self.camera_x += (target_cam - self.camera_x) * 0.14

    # ---- Drawing ----
    def _draw_background(self, surface):
        # Vertical sky gradient (fast banded strips)
        top_c = self.theme["sky_top"]
        bot_c = self.theme["sky_bot"]
        bands = 16
        band_h = (HEIGHT - HUD_HEIGHT) // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            col = (
                int(top_c[0] + (bot_c[0] - top_c[0]) * t),
                int(top_c[1] + (bot_c[1] - top_c[1]) * t),
                int(top_c[2] + (bot_c[2] - top_c[2]) * t),
            )
            pygame.draw.rect(surface, col, (0, HUD_HEIGHT + i * band_h, WIDTH, band_h))

        # Twinkling stars for night theme
        if self.theme["stars"]:
            for idx, (sx, sy, rad) in enumerate(self.stars):
                if (self.tick // 20 + idx) % 5 != 0:
                    pygame.draw.circle(surface, (245, 248, 255), (sx, sy), rad)

        # Parallax clouds (0.2x speed)
        for cx, cy, cw in self.clouds:
            sx = int(cx - self.camera_x * 0.2)
            if -120 < sx < WIDTH + 120:
                cloud_col = (240, 248, 255) if not self.theme["stars"] else (86, 98, 152)
                pygame.draw.ellipse(surface, cloud_col, (sx, cy, cw, 28))
                pygame.draw.ellipse(surface, cloud_col, (sx + cw * 0.22, cy - 14, cw * 0.62, 30))

        # Parallax distant hills (0.35x speed)
        for i in range(-1, self.world_width // 240 + 3):
            hx = int(i * 260 - self.camera_x * 0.35)
            if -280 < hx < WIDTH + 280:
                pygame.draw.ellipse(surface, self.theme["hill_far"], (hx, HEIGHT - 205, 310, 230))
                pygame.draw.ellipse(surface, self.theme["hill_near"], (hx + 120, HEIGHT - 150, 250, 180))

    def _draw_school(self, surface, rect, lang, done):
        cam = int(self.camera_x)
        sr = rect.move(-cam, 0)
        if sr.right < -20 or sr.left > WIDTH + 20:
            return

        body_col = (95, 108, 130) if done else ((37, 99, 235) if lang == "fr" else (220, 38, 72))
        roof_col = (68, 78, 98) if done else ((30, 64, 175) if lang == "fr" else (159, 18, 57))

        # Schoolhouse walls
        pygame.draw.rect(surface, body_col, sr, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), sr, width=2, border_radius=8)

        # Pitched roof
        roof_pts = [
            (sr.left - 10, sr.top + 8),
            (sr.centerx, sr.top - 26),
            (sr.right + 10, sr.top + 8),
        ]
        pygame.draw.polygon(surface, roof_col, roof_pts)
        pygame.draw.polygon(surface, (255, 255, 255), roof_pts, width=2)

        # Doorway
        door = pygame.Rect(sr.centerx - 18, sr.bottom - 46, 36, 46)
        door_col = (40, 48, 64) if done else (255, 214, 70)
        pygame.draw.rect(surface, door_col, door, border_top_left_radius=12, border_top_right_radius=12)
        pygame.draw.rect(surface, (45, 30, 15), door, width=2, border_top_left_radius=12, border_top_right_radius=12)

        # Label sign
        lbl = ("ÉCOLE OK" if done else "ÉCOLE FR") if lang == "fr" else ("SCHOOL OK" if done else "SCHOOL EN")
        txt = FONT_TINY.render(lbl, True, (255, 255, 255))
        surface.blit(txt, txt.get_rect(center=(sr.centerx, sr.top + 26)))

        # Floating prompt when Pippa stands in front of an unfinished school
        if not done and self.hovered_school == lang:
            bob = int(math.sin(self.tick * 0.14) * 4)
            prompt = "ENTRÉE / TAP !" if lang == "fr" else "ENTER / TAP!"
            pill = pygame.Rect(0, 0, 150, 30)
            pill.center = (sr.centerx, sr.top - 42 + bob)
            pygame.draw.rect(surface, (20, 24, 38), pill, border_radius=10)
            pygame.draw.rect(surface, (255, 204, 0), pill, width=2, border_radius=10)
            pt = FONT_TINY.render(prompt, True, (255, 224, 80))
            surface.blit(pt, pt.get_rect(center=pill.center))

    def _draw_touch_controls(self, surface):
        if not self.show_touch_ui:
            return
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        def draw_pad(rect, label, fill=(20, 26, 44, 135), border=(255, 255, 255, 190)):
            pygame.draw.rect(overlay, fill, rect, border_radius=16)
            pygame.draw.rect(overlay, border, rect, width=3, border_radius=16)
            txt = FONT_MED.render(label, True, (255, 255, 255))
            overlay.blit(txt, txt.get_rect(center=rect.center))

        draw_pad(self.btn_left, "<")
        draw_pad(self.btn_right, ">")
        draw_pad(self.btn_jump, "JUMP", fill=(34, 197, 94, 150))

        if self.hovered_school:
            is_done = self.director.school_fr_done if self.hovered_school == "fr" else self.director.school_en_done
            if not is_done:
                draw_pad(self.btn_enter, "ENTER", fill=(255, 180, 0, 195), border=(255, 255, 255, 235))

        surface.blit(overlay, (0, 0))

    def draw(self, surface):
        cam = int(self.camera_x)
        self._draw_background(surface)

        # 1. Schools (behind player)
        if self.school_fr_rect:
            self._draw_school(surface, self.school_fr_rect, "fr", self.director.school_fr_done)
        if self.school_en_rect:
            self._draw_school(surface, self.school_en_rect, "en", self.director.school_en_done)

        # 2. Goal Flagpole & Mini Castle
        if self.flag_rect:
            fr = self.flag_rect.move(-cam, 0)
            if -80 < fr.right and fr.left < WIDTH + 120:
                # Pole & golden finial
                pygame.draw.rect(surface, (230, 235, 245), (fr.centerx - 4, fr.top, 8, fr.height))
                pygame.draw.circle(surface, (255, 210, 40), (fr.centerx, fr.top), 11)
                # Flag pennant
                all_done = self.director.school_fr_done and self.director.school_en_done
                flag_col = (34, 197, 94) if all_done else (255, 165, 30)
                fy = int(self.flag_y)
                pts = [(fr.centerx + 4, fy), (fr.centerx + 56, fy + 16), (fr.centerx + 4, fy + 34)]
                pygame.draw.polygon(surface, flag_col, pts)
                pygame.draw.polygon(surface, (255, 255, 255), pts, width=2)

        # 3. Solid Blocks
        for tile in self.solids:
            r = tile["rect"].move(-cam, int(tile["bump_y"]))
            if r.right < 0 or r.left > WIDTH:
                continue
            kind = tile["kind"]
            if kind == "ground":
                pygame.draw.rect(surface, self.theme["ground"], r)
                pygame.draw.rect(surface, self.theme["grass"], (r.x, r.y, r.w, 12))
                pygame.draw.rect(surface, (0, 0, 0), r, width=1)
            elif kind == "stone":
                pygame.draw.rect(surface, (118, 126, 148), r, border_radius=4)
                pygame.draw.rect(surface, (74, 82, 102), r, width=2, border_radius=4)
            elif kind == "brick":
                pygame.draw.rect(surface, (186, 86, 48), r, border_radius=3)
                pygame.draw.line(surface, (120, 50, 26), (r.left, r.centery), (r.right, r.centery), 2)
                pygame.draw.line(surface, (120, 50, 26), (r.centerx, r.top), (r.centerx, r.centery), 2)
                pygame.draw.rect(surface, (100, 40, 20), r, width=2, border_radius=3)
            elif kind == "question":
                if tile["used"]:
                    pygame.draw.rect(surface, (132, 108, 86), r, border_radius=5)
                    pygame.draw.rect(surface, (82, 66, 52), r, width=2, border_radius=5)
                else:
                    glow = 200 + int(math.sin(self.tick * 0.12) * 35)
                    pygame.draw.rect(surface, (255, glow, 30), r, border_radius=5)
                    pygame.draw.rect(surface, (180, 110, 10), r, width=3, border_radius=5)
                    q = FONT_MED.render("?", True, (110, 55, 0))
                    surface.blit(q, q.get_rect(center=r.center))

        # 4. One-way Floating Platforms
        for plat in self.oneways:
            pr = plat.move(-cam, 0)
            if pr.right < 0 or pr.left > WIDTH:
                continue
            pygame.draw.rect(surface, (218, 152, 68), pr, border_radius=6)
            pygame.draw.rect(surface, (255, 224, 140), (pr.x + 2, pr.y + 2, pr.w - 4, 4), border_radius=3)
            pygame.draw.rect(surface, (120, 74, 28), pr, width=2, border_radius=6)

        # 5. Spring Pads
        for sp in self.springs:
            sr = sp["rect"].move(-cam, 0)
            if sr.right < 0 or sr.left > WIDTH:
                continue
            stretch = -8 if sp["bounce_timer"] > 0 else 0
            pygame.draw.rect(surface, (200, 200, 215), (sr.x + 8, sr.y + 8 + stretch, sr.w - 16, sr.h - 8 - stretch))
            pygame.draw.rect(surface, (239, 68, 68), (sr.x, sr.y + stretch, sr.w, 10), border_radius=4)
            pygame.draw.rect(surface, (255, 230, 80), (sr.x, sr.y + stretch, sr.w, 10), width=2, border_radius=4)

        # 6. Spinning Gold Coins
        for coin in self.coins:
            cr = coin["rect"].move(-cam, 0)
            if cr.right < 0 or cr.left > WIDTH:
                continue
            bob = int(math.sin(self.tick * 0.1 + coin["phase"]) * 3)
            w_scale = max(6, int(abs(math.cos(self.tick * 0.08 + coin["phase"])) * 20))
            draw_r = pygame.Rect(0, 0, w_scale, 22)
            draw_r.center = (cr.centerx, cr.centery + bob)
            pygame.draw.ellipse(surface, (255, 212, 36), draw_r)
            pygame.draw.ellipse(surface, (205, 138, 0), draw_r, width=2)

        # 7. Patrolling Critters
        for c in self.critters:
            cr = c["rect"].move(-cam, 0)
            if cr.right < -20 or cr.left > WIDTH + 20:
                continue
            if not c["alive"]:
                flat = pygame.Rect(cr.x, cr.bottom - 12, cr.w + 4, 12)
                pygame.draw.ellipse(surface, (168, 85, 48), flat)
            else:
                # Cute mushroom-cap critter
                cap = pygame.Rect(cr.x, cr.y, cr.w, 22)
                stem = pygame.Rect(cr.x + 8, cr.y + 18, cr.w - 16, 16)
                pygame.draw.rect(surface, (245, 222, 185), stem, border_radius=6)
                pygame.draw.ellipse(surface, (186, 72, 48), cap)
                # Little eyes
                eye_dx = 4 if c["vx"] > 0 else -4
                pygame.draw.circle(surface, (30, 30, 40), (cr.centerx - 4 + eye_dx, cr.y + 23), 3)
                pygame.draw.circle(surface, (30, 30, 40), (cr.centerx + 5 + eye_dx, cr.y + 23), 3)

        # 8. Player Sprite (blink gently when invulnerable)
        if self.invuln_timer == 0 or (self.invuln_timer // 4) % 2 == 0:
            spr = self.sprite_right if self.facing_right else self.sprite_left
            bob = int(abs(math.sin(self.walk_frame)) * 3) if self.on_ground and abs(self.vx) > 0.5 else 0
            spr_r = spr.get_rect(midbottom=(self.player_rect.centerx - cam, self.player_rect.bottom - bob))
            surface.blit(spr, spr_r)

        # 9. Particles & Floating Score Popups
        for p in self.particles:
            pygame.draw.circle(surface, p["color"], (int(p["x"] - cam), int(p["y"])), p["size"])

        for pop in self.popups:
            pt = FONT_SMALL.render(pop["text"], True, pop["color"])
            surface.blit(pt, pt.get_rect(center=(int(pop["x"] - cam), int(pop["y"]))))

        # 10. Status Banner (e.g., missing school / stage clear)
        if self.banner_msg:
            box = pygame.Rect(WIDTH // 2 - 280, HUD_HEIGHT + 16, 560, 42)
            pygame.draw.rect(surface, (18, 22, 36), box, border_radius=12)
            pygame.draw.rect(surface, (255, 204, 0), box, width=2, border_radius=12)
            bt = FONT_SMALL.render(self.banner_msg, True, (255, 232, 110))
            surface.blit(bt, bt.get_rect(center=box.center))

        # 11. Subtle bottom control hint (desktop) or Multitouch Pads (tablet/web)
        if self.show_touch_ui:
            self._draw_touch_controls(surface)
        else:
            hint = FONT_TINY.render("Arrows/A-D: Run  |  SPACE/W: Jump (x2 Double Jump)  |  ENTER at School  |  ESC: Menu", True, (240, 245, 255))
            pill = pygame.Rect(WIDTH // 2 - 315, HEIGHT - 28, 630, 22)
            pygame.draw.rect(surface, (18, 22, 36), pill, border_radius=6)
            surface.blit(hint, hint.get_rect(center=pill.center))


# -------------------------------------------------------------
# ISOLATED STANDALONE TEST HARNESS (python3 scene_platformer.py)
# -------------------------------------------------------------
if __name__ == "__main__":
    from pippa_educational_retrogame import GameDirector, draw_persistent_hud, FPS
    from gameplay_parameters import load_worlds

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
    pygame.display.set_caption("Platformer Stage Test — Pippa's School Quest")
    clock = pygame.time.Clock()

    director = GameDirector()
    worlds = load_worlds()
    w1 = worlds.get("WORLD_1", {"layout": [], "theme": "sunny"})
    scene = PlatformerScene(director, w1["layout"], theme_name=w1["theme"])
    director.overworld_scene = scene
    director.active_scene = scene

    # Mock school completion in standalone test so you can test the Flagpole immediately
    def _mock_enter(lang="en"):
        print(f"Entered {lang.upper()} school! Marking as complete for standalone test.")
        if lang == "fr":
            director.school_fr_done = True
        else:
            director.school_en_done = True
        scene.reset_after_school(lang)

    director.enter_school = _mock_enter
    director.advance_level = lambda: print("STAGE CLEAR! Would advance to Level 2.")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                director.speech.stop()
                pygame.quit()
                sys.exit()
            director.handle_event(event)

        director.update()
        director.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
