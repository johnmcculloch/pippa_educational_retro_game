import math
import random
import sys
import pygame
from carry_mechanics import CarryManager
from classroom_themes import (
    get_classroom_theme,
    build_classroom_backdrop,
    draw_themed_panel,
    draw_themed_block,
    draw_themed_slot,
    draw_themed_button,
)
from scene_compare import num_to_words_en, num_to_words_fr

if not pygame.font.get_init():
    pygame.font.init()

# Fallback feedback colors
COLOR_TEXT_LIT = (255, 255, 255)
COLOR_ACCENT = (255, 204, 0)
COLOR_CYAN = (56, 189, 248)
COLOR_GOLD = (250, 204, 21)
COLOR_SUCCESS = (34, 197, 94)
COLOR_FEEDBACK = (239, 68, 68)
COLOR_TARGET = (129, 140, 248)
COLOR_BRIDGE = (251, 191, 36)

GEM_STYLES = {
    "ruby": {
        "light": (255, 190, 202),
        "table": (255, 102, 128),
        "mid_bright": (242, 48, 78),
        "base": (206, 22, 54),
        "mid": (178, 18, 46),
        "deep": (128, 10, 32),
        "edge": (255, 150, 168),
        "rim": (255, 224, 230),
    },
    "sapphire": {
        "light": (202, 236, 255),
        "table": (98, 184, 255),
        "mid_bright": (48, 138, 248),
        "base": (26, 96, 214),
        "mid": (22, 78, 184),
        "deep": (14, 46, 128),
        "edge": (156, 212, 255),
        "rim": (220, 242, 255),
    },
    "emerald": {
        "light": (200, 255, 224),
        "table": (86, 236, 154),
        "mid_bright": (34, 202, 114),
        "base": (16, 164, 86),
        "mid": (14, 138, 72),
        "deep": (8, 92, 48),
        "edge": (152, 246, 194),
        "rim": (216, 255, 232),
    },
}
GEM_PAIRINGS = [("ruby", "sapphire"), ("emerald", "ruby"), ("sapphire", "emerald")]

BALLOON_PALETTE = [
    ((239, 68, 68), (252, 165, 165)),    # Coral red
    ((59, 130, 246), (147, 197, 253)),  # Sky blue
    ((34, 197, 94), (134, 239, 172)),   # Mint green
    ((168, 85, 247), (216, 180, 254)),  # Grape purple
    ((249, 115, 22), (253, 186, 116)),  # Tangerine
    ((236, 72, 153), (249, 168, 212)),  # Bubblegum pink
]

FONT_BIG = pygame.font.Font(None, 72)
FONT_MED = pygame.font.Font(None, 34)
FONT_SMALL = pygame.font.Font(None, 24)
FONT_TINY = pygame.font.Font(None, 20)

ALL_STAGES = ["gem_splitter", "bond_builder", "make_ten", "balloon_pop"]

STAGE_LABELS = {
    "en": {
        "gem_splitter": "1. Gems",
        "bond_builder": "2. Builder",
        "make_ten": "3. Make 10",
        "balloon_pop": "4. Balloons",
    },
    "fr": {
        "gem_splitter": "1. Gemmes",
        "bond_builder": "2. Lien",
        "make_ten": "3. Pont 10",
        "balloon_pop": "4. Ballons",
    },
}

STAGE_ANNOUNCEMENTS = {
    "en": {
        "gem_splitter": "Stage 1: Gem Splitter!",
        "bond_builder": "Stage 2: Number Bond Builder!",
        "make_ten": "Stage 3: Make-a-Ten Bridge!",
        "balloon_pop": "Stage 4: Friends-of-10 Balloons!",
    },
    "fr": {
        "gem_splitter": "Étape 1 : Partageur de Gemmes !",
        "bond_builder": "Étape 2 : Lien Numérique !",
        "make_ten": "Étape 3 : Pont du Dix !",
        "balloon_pop": "Étape 4 : Ballons Amis de 10 !",
    },
}


# -------------------------------------------------------------
# BILINGUAL VOICE PHRASE HELPERS (Single Source of Truth)
# -------------------------------------------------------------
def _nw(n, lang):
    return num_to_words_fr(n) if lang == "fr" else num_to_words_en(n)


def phrase_gem_prompt(whole, lang):
    w = _nw(whole, lang)
    if lang == "fr":
        return f"Glisse pour séparer {w} gemmes en deux parties !"
    return f"Slide to split {w} gems into two parts!"


def phrase_bond_celebrate(left, right, whole, lang):
    l_w, r_w, w_w = _nw(left, lang), _nw(right, lang), _nw(whole, lang)
    if lang == "fr":
        return f"Bravo ! {l_w} et {r_w} font {w_w} !"
    return f"Awesome! {l_w} and {r_w} make {w_w}!"


def phrase_duplicate_pair(lang):
    if lang == "fr":
        return "Tu as déjà trouvé cette paire ! Glisse pour en trouver une autre."
    return "You already found that pair! Slide to find a new one."


def phrase_missing_part(whole, given, lang):
    w_w, g_w = _nw(whole, lang), _nw(given, lang)
    if lang == "fr":
        return f"Décompose {w_w} ! {g_w} et combien font {w_w} ?"
    return f"Break apart {w_w}! {g_w} and what make {w_w}?"


def phrase_open_split(whole, lang):
    w_w = _nw(whole, lang)
    if lang == "fr":
        return f"Choisis deux nombres qui font {w_w} !"
    return f"Pick any two numbers that make {w_w}!"


def phrase_wrong_bond(lang):
    if lang == "fr":
        return "Essaie encore ! Compte bien."
    return "Try again! Count carefully."


def phrase_make_ten_step1(a, lang):
    a_w = _nw(a, lang)
    if lang == "fr":
        return f"Fais dix ! Combien faut-il à {a_w} pour faire dix ?"
    return f"Make ten! What does {a_w} need to make ten?"


def phrase_make_ten_step2(b, need, lang):
    b_w, n_w = _nw(b, lang), _nw(need, lang)
    if lang == "fr":
        return f"Super ! On sépare {b_w} en {n_w} et combien ?"
    return f"Great! You split {b_w} into {n_w} and what?"


def phrase_make_ten_step3(leftover, lang):
    l_w = _nw(leftover, lang)
    if lang == "fr":
        return f"Maintenant termine ! Dix plus {l_w} font combien ?"
    return f"Now finish! Ten plus {l_w} equals what?"


def phrase_make_ten_celebrate(a, b, total, lang):
    a_w, b_w, t_w = _nw(a, lang), _nw(b, lang), _nw(total, lang)
    if lang == "fr":
        return f"Bravo ! {a_w} plus {b_w} font {t_w} !"
    return f"Awesome! {a_w} plus {b_w} equals {t_w}!"


def phrase_wrong_block(lang):
    if lang == "fr":
        return "Pas tout à fait ! Essaie un autre bloc."
    return "Not quite! Try another block."


def phrase_balloon_prompt(whole, given, lang):
    w_w, g_w = _nw(whole, lang), _nw(given, lang)
    if lang == "fr":
        return f"Éclate l'ami de {g_w} pour faire {w_w} !"
    return f"Pop the friend of {g_w} to make {w_w}!"


def get_number_bond_voice_phrases():
    """Returns deduplicated (text, lang) tuples for all 4 Number Bond modes."""
    seen = set()
    phrases = []

    def add(text, lang):
        key = (text, lang)
        if key not in seen:
            seen.add(key)
            phrases.append(key)

    for lang in ("en", "fr"):
        add(phrase_duplicate_pair(lang), lang)
        add(phrase_wrong_bond(lang), lang)
        add(phrase_wrong_block(lang), lang)

        # gem_splitter, bond_builder, balloon_pop (wholes 5..10)
        for w in range(5, 11):
            add(phrase_gem_prompt(w, lang), lang)
            add(phrase_open_split(w, lang), lang)
            for g in range(1, w):
                add(phrase_missing_part(w, g, lang), lang)
                add(phrase_bond_celebrate(g, w - g, w, lang), lang)
                if w >= 7:
                    add(phrase_balloon_prompt(w, g, lang), lang)

        # make_ten (a in 6..9, b in (10-a)+1..9)
        for a in (6, 7, 8, 9):
            need = 10 - a
            add(phrase_make_ten_step1(a, lang), lang)
            for b in range(need + 1, 10):
                leftover = b - need
                add(phrase_make_ten_step2(b, need, lang), lang)
                add(phrase_make_ten_step3(leftover, lang), lang)
                add(phrase_make_ten_celebrate(a, b, a + b, lang), lang)

    return phrases


# -------------------------------------------------------------
# CARRYABLE NUMBER TILE
# -------------------------------------------------------------
class NumberBlock:
    def __init__(self, value, center_pos, size=(66, 66)):
        self.value = int(value)
        self.char = str(self.value)
        self.home_pos = center_pos
        self.rect = pygame.Rect(0, 0, size[0], size[1])
        self.rect.center = center_pos

    def reset(self):
        self.rect.center = self.home_pos


# -------------------------------------------------------------
# UNIFIED NUMBER BOND SCENE (4 Progressive Modes)
# -------------------------------------------------------------
class NumberBondScene:
    """
    Unified Number Bond (Lien Numérique) classroom aligned with MCPS Grade 1 Math:
      1. gem_splitter : Concrete visual splitter over a 5-group gem bar.
      2. bond_builder : Classic circled lambda bond with CarryManager (missing part & open split).
      3. make_ten     : Eureka Math Module 2 bridge-to-10 decomposition strategy.
      4. balloon_pop  : Friends-of-10 arcade fluency mini-game.
    """

    def __init__(
        self,
        director,
        total_challenges=4,
        language=None,
        mode="progressive",
        stages=None,
        whole_range=(5, 10),
        allow_mode_switch=False,
        theme_name=None,
    ):
        self.director = director
        self.language = language or getattr(director, "language", "en")
        self.remaining_challenges = total_challenges
        self.whole_range = (max(5, whole_range[0]), min(10, max(5, whole_range[1])))
        self.carry = CarryManager()

        # Classroom theme & pre-baked static backdrop (no per-frame SRCALPHA)
        self.theme = get_classroom_theme(self.director, theme_name=theme_name)
        self.backdrop = build_classroom_backdrop(self.theme, 900, 650, 50)

        # Progression setup
        if mode == "progressive":
            self.is_progressive = True
            valid_stages = [s for s in (stages or ALL_STAGES) if s in ALL_STAGES]
            self.stages = valid_stages if valid_stages else list(ALL_STAGES)
            self.stage_idx = 0
            self.active_mode = self.stages[0]
        else:
            self.is_progressive = False
            chosen = mode if mode in ALL_STAGES else "bond_builder"
            self.stages = [chosen]
            self.stage_idx = 0
            self.active_mode = chosen

        self.problems_per_stage = (
            3 if getattr(director, "practice_mode", False)
            else max(1, total_challenges // max(1, len(self.stages)))
        )
        self.stage_solved = 0
        self.solved_total = 0
        self.stage_banner_timer = 0
        self.stage_banner_text = ""

        self.allow_mode_switch = bool(allow_mode_switch or getattr(director, "practice_mode", False))

        # Layout rects (Hint & Replay sit beside Header so they never overlap cards)
        self.stage_tab_rects = []
        if self.allow_mode_switch:
            tab_w, gap = 180, 16
            start_x = (900 - (4 * tab_w + 3 * gap)) // 2
            for i, st_key in enumerate(ALL_STAGES):
                self.stage_tab_rects.append((st_key, pygame.Rect(start_x + i * (tab_w + gap), 56, tab_w, 32)))
            header_y, header_h = 95, 42
        else:
            header_y, header_h = 62, 44
        self.hint_rect = pygame.Rect(18, header_y, 118, header_h)
        self.header_rect = pygame.Rect(146, header_y, 608, header_h)
        self.audio_rect = pygame.Rect(764, header_y, 118, header_h)

        # Gem splitter state & touch buttons
        self.left_gem_kind, self.right_gem_kind = ("ruby", "sapphire")
        self.btn_left_rect = pygame.Rect(240, 496, 100, 48)
        self.btn_lock_rect = pygame.Rect(360, 496, 180, 48)
        self.btn_right_rect = pygame.Rect(560, 496, 100, 48)
        self.gem_bar_rect = pygame.Rect(130, 185, 480, 72)
        self.dragging_splitter = False

        # Character sprite & physics
        pw, ph = director.math_player_sprite.get_size()
        self.player_rect = pygame.Rect(420, 550, pw, ph)
        self.speed = 5

        # Common state
        self.state = "PLAYING"
        self.feedback_msg = ""
        self.feedback_color = COLOR_SUCCESS
        self.success_timer = 0
        self.success_lockout = 0
        self.first_try = True
        self.stick_cooldown = 0
        self.pulse = 0
        self.current_prompt = ""
        self.particles = []
        self.show_hint = False
        self.fact_family_lines = []

        # Mode-specific state containers
        self.whole = 7
        self.split_idx = 5
        self.target_splits = 3
        self.found_pairs = []
        self.found_unordered = set()

        self.sub_mode = "missing_part"
        self.missing_side = "right"
        self.given_part = 5
        self.left_val = 5
        self.right_val = None
        self.blocks = []
        self.left_slot_rect = pygame.Rect(0, 0, 82, 82)
        self.right_slot_rect = pygame.Rect(0, 0, 82, 82)
        self.answer_slot_rect = pygame.Rect(0, 0, 86, 72)

        # Make-a-Ten state
        self.mt_a = 8
        self.mt_b = 5
        self.mt_need = 2
        self.mt_leftover = 3
        self.make_ten_step = 1
        self.mt_left_filled = False
        self.mt_right_filled = False
        self.mt_sum_filled = False

        # Balloon pop state
        self.balloons = []
        self.balloon_grace = 0
        self.balloon_target = 4

        # Announce initial stage if progressive
        if self.is_progressive:
            self.stage_banner_text = STAGE_ANNOUNCEMENTS[self.language][self.active_mode]
            self.stage_banner_timer = 100

        self.spawn_new_problem()

    # ---------------------------------------------------------
    # HUD & MODE SWITCHING
    # ---------------------------------------------------------
    def get_hud_text(self):
        short = STAGE_LABELS[self.language][self.active_mode].split(". ", 1)[-1]
        if getattr(self.director, "practice_mode", False):
            return f"{short}  |  Solved: {self.solved_total}"
        return f"{short}  |  Left: {max(0, self.remaining_challenges)}"

    def switch_mode(self, mode_key):
        if mode_key not in ALL_STAGES:
            return
        self.active_mode = mode_key
        if mode_key in self.stages:
            self.stage_idx = self.stages.index(mode_key)
        self.stage_solved = 0
        self.stage_banner_text = STAGE_ANNOUNCEMENTS[self.language][mode_key]
        self.stage_banner_timer = 90
        self.director.sfx.play_gem()
        self.spawn_new_problem()

    def _speak(self, text):
        self.current_prompt = text
        self.director.speech.speak(text, lang=self.language)

    def _spawn_confetti(self, pos, count=18):
        colors = [COLOR_ACCENT, COLOR_SUCCESS, COLOR_CYAN, (244, 114, 182), (251, 191, 36)]
        for _ in range(count):
            self.particles.append({
                "x": float(pos[0]),
                "y": float(pos[1]),
                "vx": random.uniform(-4.5, 4.5),
                "vy": random.uniform(-6.5, -1.2),
                "color": random.choice(colors),
                "life": random.randint(24, 46),
                "size": random.randint(3, 6),
            })

    # ---------------------------------------------------------
    # PROBLEM GENERATORS
    # ---------------------------------------------------------
    def spawn_new_problem(self):
        self.carry.reset()
        self.blocks = []
        self.balloons = []
        self.fact_family_lines = []
        self.state = "PLAYING"
        self.first_try = True
        self.show_hint = False
        self.dragging_splitter = False
        self.feedback_msg = ""
        self.feedback_color = COLOR_TARGET
        self.success_timer = 0
        self.success_lockout = 0

        if self.active_mode == "gem_splitter":
            self._spawn_gem_splitter()
        elif self.active_mode == "bond_builder":
            self._spawn_bond_builder()
        elif self.active_mode == "make_ten":
            self._spawn_make_ten()
        elif self.active_mode == "balloon_pop":
            self._spawn_balloon_pop()

    def _spawn_gem_splitter(self):
        self.whole = random.randint(self.whole_range[0], self.whole_range[1])
        self.target_splits = 2 if self.whole <= 5 else 3
        self.found_pairs = []
        self.found_unordered = set()
        self.left_gem_kind, self.right_gem_kind = random.choice(GEM_PAIRINGS)
        self.split_idx = random.randint(1, self.whole - 1)
        self.player_rect.midbottom = (450, 608)
        self.feedback_msg = (
            f"Find {self.target_splits} ways to split {self.whole}! (Arrows/Drag, ENTER to lock)"
            if self.language == "en"
            else f"Trouve {self.target_splits} façons de séparer {self.whole} ! (Flèches/Glisser, ENTRÉE)"
        )
        self._speak(phrase_gem_prompt(self.whole, self.language))

    def _build_choice_blocks(self, required_val, pool_range, count=5, row_y=458, exclude=None):
        lo, hi = pool_range
        exclude_set = set(exclude or ())
        candidates = [v for v in range(lo, hi + 1) if v != required_val and v not in exclude_set]
        random.shuffle(candidates)
        vals = [required_val] + candidates[: max(0, count - 1)]
        random.shuffle(vals)
        spacing = 112
        start_x = 450 - ((len(vals) - 1) * spacing) // 2
        self.blocks = [
            NumberBlock(v, (start_x + i * spacing, row_y), size=(66, 66))
            for i, v in enumerate(vals)
        ]

    def _spawn_bond_builder(self):
        self.whole = random.randint(self.whole_range[0], self.whole_range[1])
        self.sub_mode = "missing_part" if random.random() < 0.6 else "open_split"

        wy = 214 if self.allow_mode_switch else 198
        drop_y = 122
        dx = int(drop_y * math.tan(math.radians(30)))
        self.left_slot_rect.center = (450 - dx, wy + drop_y)
        self.right_slot_rect.center = (450 + dx, wy + drop_y)
        self.player_rect.midbottom = (450, 594)

        if self.sub_mode == "missing_part":
            self.given_part = random.randint(1, self.whole - 1)
            self.missing_side = random.choice(["left", "right"])
            needed = self.whole - self.given_part
            if self.missing_side == "left":
                self.left_val = None
                self.right_val = self.given_part
            else:
                self.left_val = self.given_part
                self.right_val = None
            self._build_choice_blocks(needed, (1, max(9, self.whole - 1)), count=5, row_y=458)
            self.feedback_msg = (
                "Carry or drag the missing part into the glowing circle! (SPACE = replay)"
                if self.language == "en"
                else "Porte ou glisse la partie manquante dans le cercle ! (ESPACE = écouter)"
            )
            self._speak(phrase_missing_part(self.whole, self.given_part, self.language))
        else:
            self.left_val = None
            self.right_val = None
            self.missing_side = "left"
            max_choice = self.whole - 1
            pool_vals = list(range(1, max_choice + 1))
            random.shuffle(pool_vals)
            chosen = sorted(pool_vals[: min(5, len(pool_vals))])
            spacing = 112
            start_x = 450 - ((len(chosen) - 1) * spacing) // 2
            self.blocks = [
                NumberBlock(v, (start_x + i * spacing, 458), size=(66, 66))
                for i, v in enumerate(chosen)
            ]
            self.feedback_msg = (
                "Pick any two numbers that add up to the whole! (SPACE = replay)"
                if self.language == "en"
                else "Choisis deux nombres qui forment le tout ! (ESPACE = écouter)"
            )
            self._speak(phrase_open_split(self.whole, self.language))

    def _spawn_make_ten(self):
        self.mt_a = random.choice([9, 9, 8, 8, 7, 7, 6])
        self.mt_need = 10 - self.mt_a
        self.mt_b = random.randint(self.mt_need + 1, 9)
        self.mt_leftover = self.mt_b - self.mt_need
        self.make_ten_step = 1
        self.mt_left_filled = False
        self.mt_right_filled = False
        self.mt_sum_filled = False

        wy = 214 if self.allow_mode_switch else 198
        drop_y = 118
        dx = int(drop_y * math.tan(math.radians(30)))
        self.left_slot_rect.center = (445 - dx, wy + drop_y)
        self.right_slot_rect.center = (445 + dx, wy + drop_y)
        self.answer_slot_rect.center = (620, wy)
        self.player_rect.midbottom = (450, 594)

        self._build_choice_blocks(self.mt_need, (1, 9), count=5, row_y=458)
        self.feedback_msg = (
            f"Step 1: How much does {self.mt_a} need to make 10?"
            if self.language == "en"
            else f"Étape 1 : Combien faut-il à {self.mt_a} pour faire 10 ?"
        )
        self._speak(phrase_make_ten_step1(self.mt_a, self.language))

    def _spawn_balloon_pop(self):
        self.whole = 10 if random.random() < 0.75 else random.randint(7, 9)
        self.given_part = random.randint(1, self.whole - 1)
        self.balloon_target = self.whole - self.given_part
        self.missing_side = random.choice(["left", "right"])
        if self.missing_side == "left":
            self.left_val = None
            self.right_val = self.given_part
        else:
            self.left_val = self.given_part
            self.right_val = None

        distractor_pool = [v for v in range(1, 10) if v != self.balloon_target]
        random.shuffle(distractor_pool)
        values = [self.balloon_target] + distractor_pool[:4]
        random.shuffle(values)

        palette = list(BALLOON_PALETTE)
        random.shuffle(palette)

        self.balloons = []
        top_y = 352 if self.allow_mode_switch else 334
        for i, val in enumerate(values):
            base_x = 125 + i * 162 + random.randint(-14, 14)
            base_y = top_y + (0 if i % 2 == 0 else 66) + random.randint(-12, 12)
            col_fill, col_hi = palette[i % len(palette)]
            self.balloons.append({
                "value": val,
                "x": float(base_x),
                "y": float(base_y),
                "base_y": float(base_y),
                "vx": random.choice([-1, 1]) * random.uniform(0.55, 1.15),
                "phase": random.uniform(0.0, math.tau),
                "radius": 34,
                "fill": col_fill,
                "hi": col_hi,
                "popped": False,
                "wobble": 0,
            })

        self.balloon_grace = 20
        self.player_rect.midbottom = (450, 594)
        self.feedback_msg = (
            f"Move or tap the balloon that pairs with {self.given_part} to make {self.whole}!"
            if self.language == "en"
            else f"Touche ou attrape le ballon qui va avec {self.given_part} pour faire {self.whole} !"
        )
        self._speak(phrase_balloon_prompt(self.whole, self.given_part, self.language))

    # ---------------------------------------------------------
    # ACTIVE TARGET SLOT & DELIVERY HANDLERS
    # ---------------------------------------------------------
    def _get_active_target_rect(self):
        if self.active_mode == "bond_builder":
            if self.sub_mode == "missing_part":
                return self.left_slot_rect if self.missing_side == "left" else self.right_slot_rect
            return self.left_slot_rect if self.left_val is None else self.right_slot_rect
        if self.active_mode == "make_ten":
            if self.make_ten_step == 1:
                return self.left_slot_rect
            if self.make_ten_step == 2:
                return self.right_slot_rect
            if self.make_ten_step == 3:
                return self.answer_slot_rect
        return None

    def _on_block_delivered(self, block):
        if self.active_mode == "bond_builder":
            self._handle_bond_builder_drop(block)
        elif self.active_mode == "make_ten":
            self._handle_make_ten_drop(block)

    def _handle_bond_builder_drop(self, block):
        if self.sub_mode == "missing_part":
            expected = self.whole - self.given_part
            if block.value == expected:
                if self.missing_side == "left":
                    self.left_val = block.value
                    spot = self.left_slot_rect.center
                else:
                    self.right_val = block.value
                    spot = self.right_slot_rect.center
                if block in self.blocks:
                    self.blocks.remove(block)
                self._spawn_confetti(spot, count=24)
                self.fact_family_lines = [
                    f"{self.left_val} + {self.right_val} = {self.whole}",
                    f"{self.whole} - {self.left_val} = {self.right_val}",
                ]
                self._complete_challenge(
                    phrase_bond_celebrate(self.left_val, self.right_val, self.whole, self.language),
                    f"{self.left_val} + {self.right_val} = {self.whole}",
                )
            else:
                self._penalize_wrong_block(block, phrase_wrong_bond(self.language))
        else:
            # open_split: left circle first, then matching right circle
            if self.left_val is None:
                if 1 <= block.value < self.whole:
                    self.left_val = block.value
                    self.missing_side = "right"
                    if block in self.blocks:
                        self.blocks.remove(block)
                    self.director.sfx.play_gem()
                    self._spawn_confetti(self.left_slot_rect.center, count=14)
                    needed = self.whole - self.left_val
                    # Guarantee the matching partner block is available (handles doubles like 3 + 3 = 6)
                    if not any(b.value == needed for b in self.blocks):
                        self._build_choice_blocks(needed, (1, max(9, self.whole - 1)), count=5, row_y=458)
                    self.feedback_msg = (
                        f"Great start! {self.left_val} and what make {self.whole}?"
                        if self.language == "en"
                        else f"Super début ! {self.left_val} et combien font {self.whole} ?"
                    )
                    self.feedback_color = COLOR_SUCCESS
                    self._speak(phrase_missing_part(self.whole, self.left_val, self.language))
                else:
                    self._penalize_wrong_block(block, phrase_wrong_bond(self.language))
            else:
                expected = self.whole - self.left_val
                if block.value == expected:
                    self.right_val = block.value
                    if block in self.blocks:
                        self.blocks.remove(block)
                    self._spawn_confetti(self.right_slot_rect.center, count=24)
                    self.fact_family_lines = [
                        f"{self.left_val} + {self.right_val} = {self.whole}",
                        f"{self.whole} - {self.left_val} = {self.right_val}",
                    ]
                    self._complete_challenge(
                        phrase_bond_celebrate(self.left_val, self.right_val, self.whole, self.language),
                        f"{self.left_val} + {self.right_val} = {self.whole}",
                    )
                else:
                    self._penalize_wrong_block(block, phrase_wrong_bond(self.language))

    def _handle_make_ten_drop(self, block):
        if self.make_ten_step == 1:
            if block.value == self.mt_need:
                self.mt_left_filled = True
                self.make_ten_step = 2
                self.director.sfx.play_gem()
                self._spawn_confetti(self.left_slot_rect.center, count=20)
                self._build_choice_blocks(self.mt_leftover, (1, 9), count=5, row_y=458)
                self.feedback_msg = (
                    f"10 Bridge! Now split {self.mt_b} into {self.mt_need} and what?"
                    if self.language == "en"
                    else f"Pont de 10 ! Sépare {self.mt_b} en {self.mt_need} et combien ?"
                )
                self.feedback_color = COLOR_SUCCESS
                self._speak(phrase_make_ten_step2(self.mt_b, self.mt_need, self.language))
            else:
                self._penalize_wrong_block(block, phrase_wrong_block(self.language))
        elif self.make_ten_step == 2:
            if block.value == self.mt_leftover:
                self.mt_right_filled = True
                self.make_ten_step = 3
                self.director.sfx.play_gem()
                self._spawn_confetti(self.right_slot_rect.center, count=20)
                total = self.mt_a + self.mt_b
                self._build_choice_blocks(total, (10, 19), count=5, row_y=458)
                self.feedback_msg = (
                    f"Easy now! 10 + {self.mt_leftover} = ?"
                    if self.language == "en"
                    else f"Facile ! 10 + {self.mt_leftover} = ?"
                )
                self.feedback_color = COLOR_SUCCESS
                self._speak(phrase_make_ten_step3(self.mt_leftover, self.language))
            else:
                self._penalize_wrong_block(block, phrase_wrong_block(self.language))
        elif self.make_ten_step == 3:
            total = self.mt_a + self.mt_b
            if block.value == total:
                self.mt_sum_filled = True
                if block in self.blocks:
                    self.blocks.remove(block)
                self._spawn_confetti(self.answer_slot_rect.center, count=28)
                self.fact_family_lines = [
                    f"{self.mt_a} + {self.mt_need} = 10",
                    f"10 + {self.mt_leftover} = {total}",
                ]
                self._complete_challenge(
                    phrase_make_ten_celebrate(self.mt_a, self.mt_b, total, self.language),
                    f"{self.mt_a} + {self.mt_b} = {total}",
                )
            else:
                self._penalize_wrong_block(block, phrase_wrong_block(self.language))

    def _penalize_wrong_block(self, block, spoken_msg):
        self.director.sfx.play_buzz()
        block.reset()
        self.first_try = False
        if hasattr(self.director, "streak"):
            self.director.streak = 0
        self.feedback_msg = spoken_msg
        self.feedback_color = COLOR_FEEDBACK
        self._speak(spoken_msg)

    def _lock_gem_split(self):
        left = self.split_idx
        right = self.whole - self.split_idx
        key = (min(left, right), max(left, right))
        if key in self.found_unordered:
            self.director.sfx.play_buzz()
            self.feedback_msg = phrase_duplicate_pair(self.language)
            self.feedback_color = COLOR_FEEDBACK
            self._speak(self.feedback_msg)
            return

        self.found_unordered.add(key)
        self.found_pairs.append((left, right))
        self.director.sfx.play_gem()
        self._spawn_confetti((370, 340), count=18)

        if len(self.found_pairs) >= self.target_splits:
            self._complete_challenge(
                phrase_bond_celebrate(left, right, self.whole, self.language),
                f"{self.whole} = {left} + {right}",
            )
        else:
            rem = self.target_splits - len(self.found_pairs)
            self.feedback_msg = (
                f"Nice! {left} + {right} = {self.whole}. Find {rem} more!"
                if self.language == "en"
                else f"Super ! {left} + {right} = {self.whole}. Encore {rem} !"
            )
            self.feedback_color = COLOR_SUCCESS
            self._speak(phrase_bond_celebrate(left, right, self.whole, self.language))

    def _try_pop_balloon(self, balloon):
        if balloon["popped"] or self.state != "PLAYING":
            return
        if balloon["value"] == self.balloon_target:
            balloon["popped"] = True
            if self.missing_side == "left":
                self.left_val = balloon["value"]
            else:
                self.right_val = balloon["value"]
            self._spawn_confetti((balloon["x"], balloon["y"]), count=28)
            self._complete_challenge(
                phrase_bond_celebrate(self.left_val, self.right_val, self.whole, self.language),
                f"{self.left_val} + {self.right_val} = {self.whole}",
                timer=75,
            )
        else:
            balloon["wobble"] = 22
            push = 2.6 if balloon["x"] >= self.player_rect.centerx else -2.6
            balloon["vx"] = push
            self.director.sfx.play_buzz()
            self.first_try = False
            if hasattr(self.director, "streak"):
                self.director.streak = 0
            self.feedback_msg = phrase_wrong_bond(self.language)
            self.feedback_color = COLOR_FEEDBACK

    def _complete_challenge(self, spoken_msg, summary_label, timer=115):
        self.state = "SUCCESS"
        self.director.sfx.play_success()
        streak = getattr(self.director, "streak", 0)
        if self.first_try:
            streak += 1
        self.director.streak = streak
        mult = min(3, max(1, streak))
        pts = 500 * mult
        self.director.score += pts
        self.remaining_challenges -= 1
        self.solved_total += 1
        self.success_timer = timer
        self.success_lockout = 20

        prefix = "Bravo !" if self.language == "fr" else "Awesome!"
        self.feedback_msg = f"{prefix} {summary_label} (+{pts} pts)"
        self.feedback_color = COLOR_SUCCESS
        self._speak(spoken_msg)

    def _advance_after_success(self):
        if self.remaining_challenges <= 0:
            self.state = "DISMISSED"
            self.success_timer = 70
            msg = (
                "Bravo ! Fin des cours, retour à l'aventure !"
                if self.language == "fr"
                else "School Complete! Back to the platform world!"
            )
            self.feedback_msg = msg
            self.director.speech.speak(msg, lang=self.language)
            return

        if self.is_progressive:
            self.stage_solved += 1
            if self.stage_solved >= self.problems_per_stage:
                self.stage_solved = 0
                if getattr(self.director, "practice_mode", False):
                    self.stage_idx = (self.stage_idx + 1) % len(self.stages)
                else:
                    self.stage_idx = min(len(self.stages) - 1, self.stage_idx + 1)
                new_mode = self.stages[self.stage_idx]
                if new_mode != self.active_mode:
                    self.active_mode = new_mode
                    self.director.sfx.play_level_up()
                    self.stage_banner_text = STAGE_ANNOUNCEMENTS[self.language][new_mode]
                    self.stage_banner_timer = 110

        self.spawn_new_problem()

    # ---------------------------------------------------------
    # GEM BAR GEOMETRY HELPERS
    # ---------------------------------------------------------
    def _gem_base_positions(self):
        """Uniform base centers for stable hit-testing & dragging (no jitter on split change)."""
        gap_step = 48
        total_w = (self.whole - 1) * gap_step
        center_x = 348
        start_x = center_x - total_w // 2
        cy = (150 + 56) if self.allow_mode_switch else (122 + 56)
        return [(start_x + i * gap_step, cy) for i in range(self.whole)]

    def _gem_positions(self):
        """Display centers parted slightly left/right across the live splitter gate."""
        base = self._gem_base_positions()
        return [
            (gx - 9 if i < self.split_idx else gx + 9, gy)
            for i, (gx, gy) in enumerate(base)
        ]

    def _snap_splitter_to_x(self, mx):
        coords = self._gem_base_positions()
        if len(coords) < 2:
            return
        best_idx = 1
        best_dist = 10 ** 9
        for idx in range(1, len(coords)):
            mid_x = (coords[idx - 1][0] + coords[idx][0]) / 2.0
            d = abs(mx - mid_x)
            if d < best_dist:
                best_dist = d
                best_idx = idx
        if best_idx != self.split_idx:
            self.split_idx = best_idx
            self.director.sfx.play_gem()

    # ---------------------------------------------------------
    # EVENTS & UPDATE
    # ---------------------------------------------------------
    def handle_event(self, event):
        # Quick stage switching in Practice mode
        if self.allow_mode_switch:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for st_key, rect in self.stage_tab_rects:
                    if rect.collidepoint(event.pos):
                        self.switch_mode(st_key)
                        return
            elif event.type == pygame.KEYDOWN:
                key_map = {
                    pygame.K_1: ALL_STAGES[0],
                    pygame.K_2: ALL_STAGES[1],
                    pygame.K_3: ALL_STAGES[2],
                    pygame.K_4: ALL_STAGES[3],
                }
                if event.key in key_map:
                    self.switch_mode(key_map[event.key])
                    return

        if self.state == "DISMISSED":
            return

        if self.state == "SUCCESS":
            skip = (
                (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
                or (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER))
                or (event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1))
            )
            if skip and self.success_lockout <= 0:
                self._advance_after_success()
            return

        def check_helper_tap(pos):
            if self.audio_rect.collidepoint(pos):
                if self.current_prompt:
                    self.director.speech.speak(self.current_prompt, lang=self.language)
                return True
            if self.active_mode in ("bond_builder", "make_ten") and self.hint_rect.collidepoint(pos):
                self.show_hint = not self.show_hint
                self.director.sfx.play_gem()
                return True
            return False

        # --- Carry-based modes ---
        if self.active_mode in ("bond_builder", "make_ten"):
            target_rect = self._get_active_target_rect()
            if self.carry.handle_event(
                event,
                self.blocks,
                target_rect,
                self._on_block_delivered,
                player_rect=self.player_rect,
                sfx=self.director.sfx,
                extra_tap_Callback=check_helper_tap,
            ):
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.current_prompt:
                    self.director.speech.speak(self.current_prompt, lang=self.language)
                elif event.key == pygame.K_h:
                    self.show_hint = not self.show_hint
                    self.director.sfx.play_gem()
            return

        # --- Gem Splitter mode ---
        if self.active_mode == "gem_splitter":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if check_helper_tap(pos):
                    return
                if self.btn_left_rect.collidepoint(pos):
                    if self.split_idx > 1:
                        self.split_idx -= 1
                        self.director.sfx.play_gem()
                    return
                if self.btn_right_rect.collidepoint(pos):
                    if self.split_idx < self.whole - 1:
                        self.split_idx += 1
                        self.director.sfx.play_gem()
                    return
                if self.btn_lock_rect.collidepoint(pos):
                    self._lock_gem_split()
                    return
                coords = self._gem_base_positions()
                bar_hit = pygame.Rect(coords[0][0] - 40, coords[0][1] - 46, (coords[-1][0] - coords[0][0]) + 80, 92)
                if bar_hit.collidepoint(pos):
                    self.dragging_splitter = True
                    self._snap_splitter_to_x(pos[0])
                    return
            elif event.type == pygame.MOUSEMOTION and self.dragging_splitter:
                self._snap_splitter_to_x(event.pos[0])
                return
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_splitter = False
                return
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    if self.split_idx > 1:
                        self.split_idx -= 1
                        self.director.sfx.play_gem()
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    if self.split_idx < self.whole - 1:
                        self.split_idx += 1
                        self.director.sfx.play_gem()
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._lock_gem_split()
                elif event.key == pygame.K_SPACE and self.current_prompt:
                    self.director.speech.speak(self.current_prompt, lang=self.language)
            elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1):
                self._lock_gem_split()
            elif event.type == pygame.JOYHATMOTION and event.value[0] != 0:
                nxt = self.split_idx + event.value[0]
                if 1 <= nxt <= self.whole - 1:
                    self.split_idx = nxt
                    self.director.sfx.play_gem()
            return

        # --- Balloon Pop mode ---
        if self.active_mode == "balloon_pop":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if check_helper_tap(pos):
                    return
                for b in self.balloons:
                    if b["popped"]:
                        continue
                    if math.hypot(pos[0] - b["x"], pos[1] - b["y"]) <= b["radius"] + 12:
                        self.player_rect.center = (int(b["x"]), min(575, int(b["y"] + b["radius"] + 18)))
                        self._try_pop_balloon(b)
                        return
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.current_prompt:
                    self.director.speech.speak(self.current_prompt, lang=self.language)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._pop_nearest_balloon()
            elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1):
                self._pop_nearest_balloon()

    def _pop_nearest_balloon(self):
        for b in self.balloons:
            if b["popped"]:
                continue
            b_rect = pygame.Rect(0, 0, b["radius"] * 2 + 12, b["radius"] * 2 + 12)
            b_rect.center = (int(b["x"]), int(b["y"]))
            if self.player_rect.colliderect(b_rect):
                self._try_pop_balloon(b)
                return

    def update(self):
        self.pulse += 1
        if self.stage_banner_timer > 0:
            self.stage_banner_timer -= 1
        if self.stick_cooldown > 0:
            self.stick_cooldown -= 1

        # Update confetti particles
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.22
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)

        if self.state == "DISMISSED":
            self.success_timer -= 1
            if self.success_timer <= 0:
                self.director.exit_school()
            return

        if self.state == "SUCCESS":
            if self.success_lockout > 0:
                self.success_lockout -= 1
            self.success_timer -= 1
            if self.success_timer <= 0:
                self._advance_after_success()
            return

        # Mode updates while PLAYING
        if self.active_mode == "gem_splitter":
            if self.stick_cooldown == 0:
                hx = self.director.get_stick_horizontal()
                if abs(hx) > 0.55:
                    nxt = self.split_idx + (1 if hx > 0 else -1)
                    if 1 <= nxt <= self.whole - 1:
                        self.split_idx = nxt
                        self.director.sfx.play_gem()
                    self.stick_cooldown = 12
        elif self.active_mode in ("bond_builder", "make_ten"):
            mx, my = self.director.get_movement_vector(self.speed)
            self.player_rect.x += int(mx)
            self.player_rect.y += int(my)
            self.player_rect.clamp_ip(pygame.Rect(24, 140, 852, 460))
            self.carry.update(
                self.player_rect,
                self.blocks,
                self._get_active_target_rect(),
                self._on_block_delivered,
                sfx=self.director.sfx,
            )
        elif self.active_mode == "balloon_pop":
            if self.balloon_grace > 0:
                self.balloon_grace -= 1
            mx, my = self.director.get_movement_vector(6)
            self.player_rect.x += int(mx)
            self.player_rect.y += int(my)
            self.player_rect.clamp_ip(pygame.Rect(30, 275, 840, 325))

            for b in self.balloons:
                if b["popped"]:
                    continue
                b["x"] += b["vx"]
                if b["x"] < 70:
                    b["x"] = 70
                    b["vx"] = abs(b["vx"])
                elif b["x"] > 830:
                    b["x"] = 830
                    b["vx"] = -abs(b["vx"])
                b["phase"] += 0.045
                b["y"] = b["base_y"] + math.sin(b["phase"]) * 12.0
                if b["wobble"] > 0:
                    b["wobble"] -= 1

                if self.balloon_grace == 0:
                    b_rect = pygame.Rect(0, 0, b["radius"] * 2, b["radius"] * 2)
                    b_rect.center = (int(b["x"]), int(b["y"]))
                    if self.player_rect.colliderect(b_rect):
                        self._try_pop_balloon(b)
                        break

    # ---------------------------------------------------------
    # PROCEDURAL DRAWING HELPERS (No per-frame SRCALPHA)
    # ---------------------------------------------------------
    def _draw_lambda_bond(
        self,
        surface,
        whole_center,
        whole_label,
        left_label,
        right_label,
        drop_y=120,
        r_whole=40,
        r_part=35,
        highlight_left=False,
        highlight_right=False,
        left_filled=True,
        right_filled=True,
        left_ring_override=None,
        right_ring_override=None,
    ):
        wx, wy = whole_center
        dx = int(drop_y * math.tan(math.radians(30)))  # Exact 60° lambda angle
        lc = (wx - dx, wy + drop_y)
        rc = (wx + dx, wy + drop_y)

        line_col = self.theme["panel_border"]
        accent_col = self.theme["panel_accent"]

        # Draw legs clipped cleanly between circle rims
        for (px, py) in (lc, rc):
            vx, vy = px - wx, py - wy
            dist = max(1.0, math.hypot(vx, vy))
            ux, uy = vx / dist, vy / dist
            sx, sy = int(wx + ux * r_whole), int(wy + uy * r_whole)
            ex, ey = int(px - ux * r_part), int(py - uy * r_part)
            pygame.draw.line(surface, line_col, (sx, sy), (ex, ey), 8)
            pygame.draw.line(surface, accent_col, (sx, sy), (ex, ey), 3)

        # Whole circle
        pygame.draw.circle(surface, self.theme["block_bg"], (wx, wy), r_whole)
        pygame.draw.circle(surface, self.theme["panel_accent"], (wx, wy), r_whole, width=4)
        w_font = FONT_BIG if r_whole >= 36 else FONT_MED
        w_surf = w_font.render(str(whole_label), True, self.theme["text_primary"])
        surface.blit(w_surf, w_surf.get_rect(center=(wx, wy)))

        # Part circles
        pulse_extra = 3 if (self.pulse // 14) % 2 == 0 else 0
        for (cx, cy), lbl, hi, filled, ring_ovr in (
            (lc, left_label, highlight_left, left_filled, left_ring_override),
            (rc, right_label, highlight_right, right_filled, right_ring_override),
        ):
            if hi:
                pygame.draw.circle(surface, COLOR_ACCENT, (cx, cy), r_part + 5 + pulse_extra, width=3)
            bg = self.theme["ok_bg"] if (self.state == "SUCCESS" and filled) else (
                self.theme["block_bg"] if filled else self.theme["slot_bg"]
            )
            ring = self.theme["ok_border"] if (self.state == "SUCCESS" and filled) else (
                COLOR_ACCENT if hi else (
                    ring_ovr if ring_ovr is not None else (
                        self.theme["block_border"] if filled else self.theme["slot_border"]
                    )
                )
            )
            pygame.draw.circle(surface, bg, (cx, cy), r_part)
            pygame.draw.circle(surface, ring, (cx, cy), r_part, width=4 if (hi or ring_ovr is not None) else 3)
            p_font = FONT_BIG if (r_part >= 34 and len(str(lbl)) <= 2) else FONT_MED
            txt_col = self.theme["text_primary"] if filled else (COLOR_ACCENT if hi else self.theme["text_muted"])
            p_surf = p_font.render(str(lbl), True, txt_col)
            surface.blit(p_surf, p_surf.get_rect(center=(cx, cy)))

        return lc, rc

    def _draw_five_group_dots(self, surface, center_x, top_y, count, highlight_first=0, dot_r=10):
        """Draws a MCPS 5-group visual dot pattern (rows of 5, gold + cyan)."""
        cols = min(5, max(1, count))
        step = dot_r * 2 + 8
        start_x = center_x - ((cols - 1) * step) // 2
        for i in range(count):
            row = i // 5
            col = i % 5
            dx = start_x + col * step
            dy = top_y + row * (dot_r * 2 + 8)
            base_col = COLOR_GOLD if i < 5 else COLOR_CYAN
            pygame.draw.circle(surface, base_col, (dx, dy), dot_r)
            pygame.draw.circle(surface, (255, 255, 255), (dx, dy), dot_r, width=2)
            if highlight_first > 0 and i < highlight_first:
                pygame.draw.circle(surface, COLOR_SUCCESS, (dx, dy), dot_r + 3, width=2)

    def _draw_ten_frame(self, surface, top_left, filled_a, need_b):
        """Draws a compact 2x5 ten-frame showing 'a' filled + 'need' glowing slots."""
        x0, y0 = top_left
        cell = 26
        for idx in range(10):
            r = idx // 5
            c = idx % 5
            rect = pygame.Rect(x0 + c * (cell + 4), y0 + r * (cell + 4), cell, cell)
            pygame.draw.rect(surface, self.theme["slot_bg"], rect, border_radius=5)
            pygame.draw.rect(surface, self.theme["panel_border"], rect, width=2, border_radius=5)
            if idx < filled_a:
                pygame.draw.circle(surface, COLOR_CYAN, rect.center, 8)
            elif idx < filled_a + need_b:
                pygame.draw.circle(surface, COLOR_ACCENT, rect.center, 8, width=2)

    def _draw_gem_shape(self, surface, cx, cy, style_key="ruby", gem_idx=0):
        """Draws a multi-faceted brilliant-cut gemstone (crown, table, girdle, pavilion) with animated glint."""
        pal = GEM_STYLES.get(style_key, GEM_STYLES["ruby"])
        tl = (cx - 11, cy - 15)
        tr = (cx + 11, cy - 15)
        gl = (cx - 19, cy - 4)
        gr = (cx + 19, cy - 4)
        gml = (cx - 7, cy - 4)
        gmr = (cx + 7, cy - 4)
        culet = (cx, cy + 17)

        # 6 faceted polygons (3 crown, 3 pavilion)
        pygame.draw.polygon(surface, pal["light"], [tl, gl, gml])
        pygame.draw.polygon(surface, pal["table"], [tl, tr, gmr, gml])
        pygame.draw.polygon(surface, pal["mid"], [tr, gr, gmr])
        pygame.draw.polygon(surface, pal["mid_bright"], [gl, gml, culet])
        pygame.draw.polygon(surface, pal["base"], [gml, gmr, culet])
        pygame.draw.polygon(surface, pal["deep"], [gmr, gr, culet])

        # Internal facet edges
        pygame.draw.line(surface, pal["edge"], gl, gr, 1)
        pygame.draw.line(surface, pal["edge"], tl, gml, 1)
        pygame.draw.line(surface, pal["edge"], tr, gmr, 1)
        pygame.draw.line(surface, pal["edge"], gml, culet, 1)
        pygame.draw.line(surface, pal["edge"], gmr, culet, 1)

        # Outer silhouette & crown specular gleam
        pygame.draw.polygon(surface, pal["rim"], [tl, tr, gr, culet, gl], width=2)
        pygame.draw.polygon(surface, (255, 255, 255), [(cx - 9, cy - 13), (cx - 2, cy - 13), (cx - 6, cy - 7)])

        # Animated glint sparkle (zero SRCALPHA)
        phase = (self.pulse + gem_idx * 17) % 72
        if phase < 18:
            arm = int(6 * math.sin(math.pi * phase / 18.0))
            if arm >= 2:
                gx_g, gy_g = cx - 9, cy - 12
                pygame.draw.line(surface, (255, 255, 255), (gx_g - arm, gy_g), (gx_g + arm, gy_g), 2)
                pygame.draw.line(surface, (255, 255, 255), (gx_g, gy_g - arm), (gx_g, gy_g + arm), 2)
                d = max(1, arm // 2)
                pygame.draw.line(surface, (255, 250, 210), (gx_g - d, gy_g - d), (gx_g + d, gy_g + d), 1)
                pygame.draw.line(surface, (255, 250, 210), (gx_g - d, gy_g + d), (gx_g + d, gy_g - d), 1)
                pygame.draw.circle(surface, (255, 255, 255), (gx_g, gy_g), 1)

    def _draw_player_sprite(self, surface):
        spr = self.director.math_player_sprite
        surface.blit(spr, spr.get_rect(center=self.player_rect.center))

    def _draw_particles(self, surface):
        for p in self.particles:
            pygame.draw.circle(surface, p["color"], (int(p["x"]), int(p["y"])), p["size"])

    def _draw_stage_tabs(self, surface):
        if not self.allow_mode_switch:
            return
        for st_key, rect in self.stage_tab_rects:
            is_active = (st_key == self.active_mode)
            lbl = STAGE_LABELS[self.language][st_key]
            state = "active" if is_active else "normal"
            draw_themed_block(surface, self.theme, rect, label=lbl, font=FONT_TINY, state=state)

    def draw(self, surface):
        surface.fill((18, 20, 28), (0, 0, 900, 50))
        surface.blit(self.backdrop, (0, 50))

        self._draw_stage_tabs(surface)

        # Top header banner
        draw_themed_panel(surface, self.theme, self.header_rect, variant="header")
        titles = {
            "en": {
                "gem_splitter": "Gem Splitter — Slide & Lock Different Pairs!",
                "bond_builder": "Number Bond Builder — Complete the Lambda Bond!",
                "make_ten": "Make-a-Ten Bridge — Break Apart to Make 10!",
                "balloon_pop": "Friends-of-10 Balloons — Pop the Partner!",
            },
            "fr": {
                "gem_splitter": "Partageur de Gemmes — Trouve les Paires !",
                "bond_builder": "Lien Numérique — Complète le Modèle !",
                "make_ten": "Pont du 10 — Décompose pour Faire Dix !",
                "balloon_pop": "Ballons Amis de 10 — Éclate le Bon !",
            },
        }
        title_str = titles[self.language][self.active_mode]
        h_font = FONT_MED if FONT_MED.size(title_str)[0] <= 580 else FONT_SMALL
        h_surf = h_font.render(title_str, True, self.theme["text_primary"])
        surface.blit(h_surf, h_surf.get_rect(center=self.header_rect.center))

        # Helper buttons (Replay + Hint for CarryManager modes)
        audio_lbl = "Écouter" if self.language == "fr" else "Replay"
        draw_themed_button(surface, self.theme, self.audio_rect, audio_lbl, FONT_SMALL,
                           hovered=self.audio_rect.collidepoint(pygame.mouse.get_pos()))
        if self.active_mode in ("bond_builder", "make_ten"):
            hint_lbl = ("Cacher" if self.show_hint else "Indice") if self.language == "fr" else (
                "Hide" if self.show_hint else "Hint"
            )
            draw_themed_button(surface, self.theme, self.hint_rect, hint_lbl, FONT_SMALL,
                               hovered=self.show_hint or self.hint_rect.collidepoint(pygame.mouse.get_pos()))

        # Active mode body
        if self.active_mode == "gem_splitter":
            self._draw_gem_splitter(surface)
        elif self.active_mode == "bond_builder":
            self._draw_bond_builder(surface)
        elif self.active_mode == "make_ten":
            self._draw_make_ten(surface)
        elif self.active_mode == "balloon_pop":
            self._draw_balloon_pop(surface)

        # Bottom status pill
        if self.feedback_msg:
            pill_r = pygame.Rect(70, 602, 760, 38)
            draw_themed_panel(surface, self.theme, pill_r, variant="pill")
            f_col = (
                self.theme["text_primary"]
                if self.feedback_color == COLOR_TARGET
                else self.feedback_color
            )
            fb_font = FONT_SMALL if FONT_SMALL.size(self.feedback_msg)[0] <= 730 else FONT_TINY
            fb_surf = fb_font.render(self.feedback_msg, True, f_col)
            surface.blit(fb_surf, fb_surf.get_rect(center=pill_r.center))

        # Stage-up banner
        if self.stage_banner_timer > 0 and self.stage_banner_text:
            b_rect = pygame.Rect(210, 290, 480, 62)
            draw_themed_panel(surface, self.theme, b_rect, variant="card")
            pygame.draw.rect(surface, COLOR_ACCENT, b_rect, width=4, border_radius=12)
            b_surf = FONT_MED.render(self.stage_banner_text, True, COLOR_ACCENT)
            surface.blit(b_surf, b_surf.get_rect(center=b_rect.center))

        self._draw_particles(surface)

    def _draw_gem_splitter(self, surface):
        # Main card for gems + live lambda bond
        card_top = 150 if self.allow_mode_switch else 122
        card_r = pygame.Rect(50, card_top, 595, 326)
        draw_themed_panel(surface, self.theme, card_r, variant="card")

        # Draw parted multi-faceted gemstones colored dynamically by the live split
        base_coords = self._gem_base_positions()
        coords = self._gem_positions()
        for i, (gx, gy) in enumerate(coords):
            kind = self.left_gem_kind if i < self.split_idx else self.right_gem_kind
            self._draw_gem_shape(surface, gx, gy, kind, gem_idx=i)

        # Glowing splitter gate bar centered between base positions
        if 1 <= self.split_idx < len(base_coords):
            gate_x = int((base_coords[self.split_idx - 1][0] + base_coords[self.split_idx][0]) / 2)
            gy = base_coords[0][1]
            pygame.draw.line(surface, COLOR_ACCENT, (gate_x, gy - 32), (gate_x, gy + 32), 6)
            pygame.draw.polygon(surface, COLOR_ACCENT, [(gate_x, gy - 40), (gate_x - 8, gy - 28), (gate_x + 8, gy - 28)])
            pygame.draw.polygon(surface, COLOR_ACCENT, [(gate_x, gy + 40), (gate_x - 8, gy + 28), (gate_x + 8, gy + 28)])

        # Live lambda bond below gem bar with matching jewel-toned rings
        left_n = self.split_idx
        right_n = self.whole - self.split_idx
        wy = base_coords[0][1] + 92
        self._draw_lambda_bond(
            surface,
            whole_center=(348, wy),
            whole_label=str(self.whole),
            left_label=str(left_n),
            right_label=str(right_n),
            drop_y=114,
            r_whole=35,
            r_part=33,
            left_filled=True,
            right_filled=True,
            left_ring_override=GEM_STYLES[self.left_gem_kind]["table"],
            right_ring_override=GEM_STYLES[self.right_gem_kind]["table"],
        )

        # Found Pairs chalkboard on the right
        board_r = pygame.Rect(665, card_top, 195, 326)
        draw_themed_panel(surface, self.theme, board_r, variant="card")
        b_title = "Paires" if self.language == "fr" else "Found Pairs"
        bt = FONT_SMALL.render(f"{b_title} ({len(self.found_pairs)}/{self.target_splits})", True, COLOR_ACCENT)
        surface.blit(bt, bt.get_rect(center=(board_r.centerx, board_r.top + 30)))

        for i in range(self.target_splits):
            py = board_r.top + 78 + i * 64
            slot_r = pygame.Rect(board_r.x + 20, py - 20, board_r.w - 40, 44)
            if i < len(self.found_pairs):
                l_val, r_val = self.found_pairs[i]
                draw_themed_block(surface, self.theme, slot_r, label=f"{l_val} + {r_val} = {self.whole}",
                                  font=FONT_SMALL, state="correct")
            else:
                draw_themed_slot(surface, self.theme, slot_r, label="?", font=FONT_SMALL, filled=False)

        # Touch/Mouse buttons
        mpos = pygame.mouse.get_pos()
        draw_themed_button(surface, self.theme, self.btn_left_rect, "◀", FONT_MED,
                           hovered=self.btn_left_rect.collidepoint(mpos))
        lock_lbl = "VALIDER" if self.language == "fr" else "LOCK PAIR"
        draw_themed_block(surface, self.theme, self.btn_lock_rect, label=lock_lbl, font=FONT_SMALL,
                          state="active" if self.btn_lock_rect.collidepoint(mpos) else "normal")
        draw_themed_button(surface, self.theme, self.btn_right_rect, "▶", FONT_MED,
                           hovered=self.btn_right_rect.collidepoint(mpos))

        self._draw_player_sprite(surface)

    def _draw_bond_builder(self, surface):
        wy = 214 if self.allow_mode_switch else 198
        card_r = pygame.Rect(140, wy - 62, 620, 268)
        draw_themed_panel(surface, self.theme, card_r, variant="card")

        highlight_left = (self.state == "PLAYING" and self.left_val is None)
        highlight_right = (self.state == "PLAYING" and self.left_val is not None and self.right_val is None)

        l_lbl = "?" if self.left_val is None else str(self.left_val)
        r_lbl = "?" if self.right_val is None else str(self.right_val)

        self._draw_lambda_bond(
            surface,
            whole_center=(450, wy),
            whole_label=str(self.whole),
            left_label=l_lbl,
            right_label=r_lbl,
            drop_y=122,
            r_whole=42,
            r_part=36,
            highlight_left=highlight_left,
            highlight_right=highlight_right,
            left_filled=(self.left_val is not None),
            right_filled=(self.right_val is not None),
        )

        # Optional 5-group visual dot scaffold
        if self.show_hint:
            given_hl = self.given_part if self.sub_mode == "missing_part" else (self.left_val or 0)
            self._draw_five_group_dots(surface, 245, wy - 6, self.whole, highlight_first=given_hl, dot_r=9)

        # Fact-family celebration box on right side of card once solved
        if self.fact_family_lines:
            for idx, line in enumerate(self.fact_family_lines):
                ft = FONT_MED.render(line, True, COLOR_SUCCESS)
                surface.blit(ft, ft.get_rect(center=(652, wy + 22 + idx * 42)))

        # Choice blocks
        carried = getattr(self.carry, "carried_block", None)
        for b in self.blocks:
            b_state = "active" if carried is b else "normal"
            draw_themed_block(surface, self.theme, b.rect, label=b.char, font=FONT_BIG, state=b_state)

        self._draw_player_sprite(surface)
        self.carry.draw_carried_highlight(surface, self.player_rect)

    def _draw_make_ten(self, surface):
        wy = 214 if self.allow_mode_switch else 198
        card_r = pygame.Rect(90, wy - 64, 720, 270)
        draw_themed_panel(surface, self.theme, card_r, variant="card")

        # Draw 10-Bridge golden rainbow arc once Step 1 is done
        if self.mt_left_filled:
            arc_rect = pygame.Rect(272, wy - 60, 114, 150)
            pygame.draw.arc(surface, COLOR_BRIDGE, arc_rect, 0.05, math.pi - 0.05, 5)
            badge = pygame.Rect(0, 0, 52, 28)
            badge.center = (329, wy - 50)
            pygame.draw.rect(surface, COLOR_BRIDGE, badge, border_radius=10)
            bt = FONT_SMALL.render("10", True, (30, 20, 5))
            surface.blit(bt, bt.get_rect(center=badge.center))

        # Equation terms: a  +  (b)  =  [ ? ]
        a_surf = FONT_BIG.render(str(self.mt_a), True, self.theme["text_primary"])
        surface.blit(a_surf, a_surf.get_rect(center=(280, wy)))

        plus_surf = FONT_BIG.render("+", True, self.theme["panel_accent"])
        surface.blit(plus_surf, plus_surf.get_rect(center=(352, wy)))

        eq_surf = FONT_BIG.render("=", True, self.theme["panel_accent"])
        surface.blit(eq_surf, eq_surf.get_rect(center=(532, wy)))

        # Final answer slot
        if self.mt_sum_filled:
            draw_themed_block(
                surface, self.theme, self.answer_slot_rect,
                label=str(self.mt_a + self.mt_b), font=FONT_BIG, state="correct"
            )
        else:
            draw_themed_slot(
                surface, self.theme, self.answer_slot_rect,
                label="?", font=FONT_BIG, filled=False,
                highlighted=(self.make_ten_step == 3 and self.state == "PLAYING"),
            )

        # Lambda bond hanging under b
        l_lbl = str(self.mt_need) if self.mt_left_filled else "?"
        r_lbl = str(self.mt_leftover) if self.mt_right_filled else "?"
        self._draw_lambda_bond(
            surface,
            whole_center=(445, wy),
            whole_label=str(self.mt_b),
            left_label=l_lbl,
            right_label=r_lbl,
            drop_y=118,
            r_whole=36,
            r_part=34,
            highlight_left=(self.make_ten_step == 1 and self.state == "PLAYING"),
            highlight_right=(self.make_ten_step == 2 and self.state == "PLAYING"),
            left_filled=self.mt_left_filled,
            right_filled=self.mt_right_filled,
        )

        # Helper equation once both parts are filled
        if self.mt_right_filled and not self.mt_sum_filled:
            helper = FONT_MED.render(f"10 + {self.mt_leftover} = ?", True, COLOR_ACCENT)
            surface.blit(helper, helper.get_rect(center=(690, wy + 106)))

        # Optional 10-frame scaffold
        if self.show_hint:
            self._draw_ten_frame(surface, (108, wy + 72), self.mt_a, self.mt_need)

        # Choice blocks
        carried = getattr(self.carry, "carried_block", None)
        for b in self.blocks:
            b_state = "active" if carried is b else "normal"
            draw_themed_block(surface, self.theme, b.rect, label=b.char, font=FONT_BIG, state=b_state)

        self._draw_player_sprite(surface)
        self.carry.draw_carried_highlight(surface, self.player_rect)

    def _draw_balloon_pop(self, surface):
        card_top = 148 if self.allow_mode_switch else 120
        card_r = pygame.Rect(240, card_top, 420, 140)
        draw_themed_panel(surface, self.theme, card_r, variant="card")

        l_lbl = "?" if self.left_val is None else str(self.left_val)
        r_lbl = "?" if self.right_val is None else str(self.right_val)
        self._draw_lambda_bond(
            surface,
            whole_center=(450, card_top + 38),
            whole_label=str(self.whole),
            left_label=l_lbl,
            right_label=r_lbl,
            drop_y=70,
            r_whole=28,
            r_part=25,
            highlight_left=(self.left_val is None and self.state == "PLAYING"),
            highlight_right=(self.right_val is None and self.state == "PLAYING"),
            left_filled=(self.left_val is not None),
            right_filled=(self.right_val is not None),
        )

        # Drifting numbered balloons
        for b in self.balloons:
            if b["popped"]:
                continue
            shake = int(math.sin(b["wobble"] * 1.4) * 5) if b["wobble"] > 0 else 0
            cx = int(b["x"]) + shake
            cy = int(b["y"])
            r = b["radius"]

            # Curvy string
            string_pts = [
                (cx, cy + r + 5),
                (cx - 5, cy + r + 20),
                (cx + 4, cy + r + 35),
                (cx - 2, cy + r + 48),
            ]
            pygame.draw.lines(surface, (230, 236, 248), False, string_pts, 2)

            # Knot
            pygame.draw.polygon(surface, b["fill"], [(cx, cy + r - 1), (cx - 6, cy + r + 7), (cx + 6, cy + r + 7)])

            # Balloon body + specular highlight
            pygame.draw.circle(surface, b["fill"], (cx, cy), r)
            pygame.draw.circle(surface, (255, 255, 255), (cx, cy), r, width=2)
            pygame.draw.ellipse(surface, b["hi"], pygame.Rect(cx - r + 10, cy - r + 9, 13, 18))

            n_surf = FONT_BIG.render(str(b["value"]), True, (255, 255, 255))
            surface.blit(n_surf, n_surf.get_rect(center=(cx, cy + 2)))

        self._draw_player_sprite(surface)


# -------------------------------------------------------------
# ISOLATED SCENE TEST HARNESS
# Run: python3 scene_number_bond.py [classic|art_deco|blueprint|karateka|retro_crt|paris_nuit|observatory] [en|fr] [progressive|gem_splitter|bond_builder|make_ten|balloon_pop]
# -------------------------------------------------------------
if __name__ == "__main__":
    from pippa_educational_retrogame import GameDirector, draw_persistent_hud

    THEME_ORDER = ["classic", "art_deco", "blueprint", "karateka", "retro_crt", "paris_nuit", "observatory"]
    VALID_MODES = {"progressive", *ALL_STAGES}

    test_theme = "art_deco"
    test_lang = "fr"
    test_mode = "progressive"

    for arg in sys.argv[1:]:
        low = arg.lower()
        if low in ("en", "fr"):
            test_lang = low
        elif low in VALID_MODES:
            test_mode = low
        else:
            test_theme = low

    pygame.init()
    screen = pygame.display.set_mode((900, 650))
    clock = pygame.time.Clock()

    director = GameDirector("pippa")
    director.language = test_lang
    director.practice_mode = True
    scene = NumberBondScene(
        director,
        total_challenges=999,
        language=test_lang,
        mode=test_mode,
        allow_mode_switch=True,
        theme_name=test_theme,
    )
    director.active_scene = scene
    director.exit_school = lambda: print("Exited Number Bond School!")

    def _refresh_caption():
        pygame.display.set_caption(
            f"Number Bonds [{test_theme} | {test_lang.upper()}]  —  [T] Theme  [L] EN/FR  [1-4] Mode  [ESC] Quit"
        )

    _refresh_caption()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                director.speech.stop()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_t:
                cur_style = scene.theme.get("style", "classic")
                idx = (THEME_ORDER.index(cur_style) + 1) % len(THEME_ORDER) if cur_style in THEME_ORDER else 0
                test_theme = THEME_ORDER[idx]
                scene.theme = get_classroom_theme(director, theme_name=test_theme)
                scene.backdrop = build_classroom_backdrop(scene.theme, 900, 650, 50)
                _refresh_caption()
                continue
            if event.type == pygame.KEYDOWN and event.key == pygame.K_l:
                test_lang = "en" if test_lang == "fr" else "fr"
                scene.language = test_lang
                director.language = test_lang
                scene.spawn_new_problem()
                _refresh_caption()
                continue
            director.handle_global_event(event)
            scene.handle_event(event)

        scene.update()
        scene.draw(screen)
        draw_persistent_hud(screen, director)
        pygame.display.flip()
        clock.tick(60)
