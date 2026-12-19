import copy
import math
import os
import shutil
import sys
import pygame

# -------------------------------------------------------------
# WINDOW & LAYOUT CONSTANTS
# -------------------------------------------------------------
GAME_W, GAME_H = 900, 650
TOP_BAR_H = 54
SIDEBAR_W = 280
BOTTOM_BAR_H = 96

WIN_W = GAME_W + SIDEBAR_W
WIN_H = TOP_BAR_H + GAME_H + BOTTOM_BAR_H
FPS = 60
DEFAULT_ROWS = 12
MIN_COLS = 18
MAX_COLS = 180

# UI Colors
UI_BG = (20, 22, 30)
UI_PANEL = (28, 32, 44)
UI_CARD = (38, 44, 60)
UI_CARD_HI = (54, 64, 88)
UI_BORDER = (68, 78, 104)
UI_ACCENT = (255, 204, 0)
UI_TEXT = (242, 246, 255)
UI_MUTED = (156, 168, 194)
UI_OK = (34, 197, 94)
UI_WARN = (245, 158, 11)
UI_ERR = (239, 68, 68)
UI_PLAY = (16, 185, 129)

# Tile Palette Definition (char, short label, key shortcut, swatch color, singleton)
PALETTE = [
    (".", "Air",      "1", (90, 105, 130),  False),
    ("#", "Ground",   "2", (110, 168, 74),  False),
    ("=", "Platform", "3", (196, 140, 72),  False),
    ("B", "Brick",    "4", (184, 92, 58),   False),
    ("?", "? Block",  "5", (245, 192, 42),  False),
    ("o", "Coin",     "6", (255, 224, 72),  False),
    ("^", "Spring",   "7", (236, 72, 92),   False),
    ("M", "Critter",  "8", (168, 85, 247),  False),
    ("P", "Start",    "9", (56, 189, 248),  True),
    ("F", "FR Ecole", "0", (37, 99, 235),   True),
    ("E", "EN School","-", (225, 29, 72),   True),
    ("G", "Flagpole", "=", (34, 197, 94),   True),
]

PALETTE_BY_CHAR = {item[0]: item for item in PALETTE}
SINGLETON_CHARS = {item[0] for item in PALETTE if item[4]}
SOLID_SUPPORT_CHARS = {"#", "=", "B", "?"}

SHORTCUT_KEYS = {
    pygame.K_1: ".",
    pygame.K_2: "#",
    pygame.K_3: "=",
    pygame.K_4: "B",
    pygame.K_5: "?",
    pygame.K_6: "o",
    pygame.K_7: "^",
    pygame.K_8: "M",
    pygame.K_9: "P",
    pygame.K_0: "F",
    pygame.K_MINUS: "E",
    pygame.K_EQUALS: "G",
}


# -------------------------------------------------------------
# WORLDS.TXT LOADER & SAVER (RAW, WITHOUT RUNTIME OVERRIDES)
# -------------------------------------------------------------
def get_worlds_path():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, "worlds.txt")


def normalize_grid(lines, target_rows=DEFAULT_ROWS):
    """Ensures every world is a rectangular 2D list of single-char strings."""
    if not lines:
        return make_blank_grid(cols=36, rows=target_rows)

    rows = [list(line) for line in lines]
    max_cols = max(MIN_COLS, max(len(r) for r in rows))

    # Pad or trim rows vertically to target_rows
    while len(rows) < target_rows:
        rows.insert(0, ["."] * max_cols)
    if len(rows) > target_rows:
        rows = rows[-target_rows:]

    # Pad rows horizontally so every row has equal length
    for r in rows:
        if len(r) < max_cols:
            r.extend(["."] * (max_cols - len(r)))
    return rows


def make_blank_grid(cols=40, rows=DEFAULT_ROWS):
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    for c in range(cols):
        grid[rows - 1][c] = "#"
        grid[rows - 2][c] = "#"
    grid[rows - 3][2] = "P"
    grid[rows - 3][min(12, cols - 6)] = "F"
    grid[rows - 3][min(24, cols - 4)] = "E"
    grid[rows - 3][cols - 3] = "G"
    return grid


def load_raw_worlds(filepath):
    """Reads worlds.txt preserving exact order and '// Theme:' headers."""
    worlds = []
    if not os.path.exists(filepath):
        return [{"id": "WORLD_1", "theme": "paris_nuit", "grid": make_blank_grid(48)}]

    current_id = None
    current_theme = "paris_nuit"
    current_lines = []

    with open(filepath, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.rstrip("\r\n")
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("//"):
                if current_id and "theme:" in stripped.lower():
                    current_theme = stripped.split(":", 1)[1].strip().lower()
                continue
            if stripped.startswith("[") and stripped.endswith("]"):
                if current_id is not None:
                    worlds.append({
                        "id": current_id,
                        "theme": current_theme,
                        "grid": normalize_grid(current_lines),
                    })
                current_id = stripped[1:-1].strip()
                current_theme = "paris_nuit"
                current_lines = []
            elif current_id is not None:
                current_lines.append(line)

    if current_id is not None:
        worlds.append({
            "id": current_id,
            "theme": current_theme,
            "grid": normalize_grid(current_lines),
        })

    if not worlds:
        worlds.append({"id": "WORLD_1", "theme": "paris_nuit", "grid": make_blank_grid(48)})
    return worlds


def save_raw_worlds(filepath, worlds, make_backup=True):
    """Writes all worlds cleanly back to worlds.txt."""
    if make_backup and os.path.exists(filepath):
        bak_path = filepath + ".bak"
        if not os.path.exists(bak_path):
            try:
                shutil.copy2(filepath, bak_path)
            except Exception:
                pass

    header = [
        "// Pippa's School Quest — Platformer Worlds",
        "// Legend: . Air | # Ground | = One-Way Platform | B Brick | ? Coin Block",
        "//         o Coin | ^ Spring | M Critter | P Start | F FR Ecole | E EN School | G Flagpole",
        "",
    ]

    lines = list(header)
    for w in worlds:
        lines.append(f"[{w['id']}]")
        lines.append(f"// Theme: {w['theme']}")
        for row in w["grid"]:
            lines.append("".join(row))
        lines.append("")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")


# -------------------------------------------------------------
# SANITY CHECK VALIDATOR
# -------------------------------------------------------------
def validate_world(grid):
    """Returns list of (level, message) where level is 'ok', 'warn', or 'err'."""
    results = []
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    positions = {ch: [] for ch in ("P", "F", "E", "G")}
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch in positions:
                positions[ch].append((r, c))

    required = [
        ("P", "Player Start (P)"),
        ("F", "FR Ecole (F)"),
        ("E", "EN School (E)"),
        ("G", "Goal Flagpole (G)"),
    ]

    for ch, label in required:
        pts = positions[ch]
        if len(pts) == 0:
            results.append(("err", f"Missing {label}"))
        elif len(pts) > 1:
            results.append(("warn", f"{len(pts)}x {label} found"))
        else:
            r, c = pts[0]
            if ch in ("F", "E", "G"):
                if r + 1 >= rows or grid[r + 1][c] not in SOLID_SUPPORT_CHARS:
                    results.append(("warn", f"{label} floating (no ground below)"))
                else:
                    results.append(("ok", f"{label} grounded"))
            else:
                results.append(("ok", f"{label} placed"))

    if cols < 20:
        results.append(("warn", f"Short stage ({cols} cols)"))

    return results


# -------------------------------------------------------------
# SIMPLE BUTTON HELPER
# -------------------------------------------------------------
class UIButton:
    def __init__(self, rect, label, action=None, bg=UI_CARD, border=UI_BORDER, text_col=UI_TEXT):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.bg = bg
        self.border = border
        self.text_col = text_col

    def draw(self, surf, font, hovered=False, active=False):
        bg = UI_CARD_HI if (hovered or active) else self.bg
        bd = UI_ACCENT if active else (UI_TEXT if hovered else self.border)
        pygame.draw.rect(surf, bg, self.rect, border_radius=6)
        pygame.draw.rect(surf, bd, self.rect, width=2 if active else 1, border_radius=6)
        txt = font.render(self.label, True, self.text_col)
        surf.blit(txt, txt.get_rect(center=self.rect.center))


# -------------------------------------------------------------
# WORLD EDITOR APPLICATION
# -------------------------------------------------------------
class WorldEditorApp:
    def __init__(self, screen, director, PlatformerSceneCls, themes_dict, theme_overrides):
        self.screen = screen
        self.director = director
        self.PlatformerScene = PlatformerSceneCls
        self.themes_dict = themes_dict
        self.theme_names = list(themes_dict.keys()) or ["sunny"]
        self.theme_overrides = theme_overrides or {}

        self.font_lg = pygame.font.Font(None, 30)
        self.font_md = pygame.font.Font(None, 24)
        self.font_sm = pygame.font.Font(None, 20)
        self.font_xs = pygame.font.Font(None, 17)

        self.worlds_path = get_worlds_path()
        self.worlds = load_raw_worlds(self.worlds_path)
        self.world_idx = 0
        self.dirty = False
        self.backup_done = False

        # Editor state
        self.selected_char = "#"
        self.cam_x = 0.0
        self.show_grid = True
        self.show_jump_guide = False
        self.painting = False
        self.erasing = False
        self.panning = False
        self.pan_last_x = 0
        self.dragging_scrollbar = False
        self.delete_confirm_timer = 0

        # Toast banner
        self.toast_msg = ""
        self.toast_col = UI_OK
        self.toast_timer = 0

        # Undo / Redo per world ID
        self.undo_stacks = {}
        self.redo_stacks = {}

        # Offscreen game surface (exact 900x650 viewport)
        self.game_surf = pygame.Surface((GAME_W, GAME_H)).convert()

        # Detect exact PlatformerScene metrics (tile size, y-offset, camera attr)
        self.tile_size = 50
        self.origin_y = 50
        self.cam_attr = "cam_x"
        self._probe_platformer_metrics()

        # Preview & Playtest scenes
        self.preview_scene = None
        self.playtest_scene = None
        self.mode = "edit"  # "edit" or "playtest"
        self.playtest_clear_msg = ""

        self._rebuild_preview_scene()
        self._build_ui_buttons()

    @property
    def current_world(self):
        return self.worlds[self.world_idx]

    @property
    def current_grid(self):
        return self.current_world["grid"]

    @property
    def num_rows(self):
        return len(self.current_grid)

    @property
    def num_cols(self):
        return len(self.current_grid[0]) if self.current_grid else 0

    @property
    def max_cam_x(self):
        return max(0, self.num_cols * self.tile_size - GAME_W)

    def _probe_platformer_metrics(self):
        """Auto-detects TILE_SIZE, top Y-offset, and camera attribute from PlatformerScene."""
        probe_layout = ["." * 20 for _ in range(DEFAULT_ROWS)]
        probe_layout[0] = "#.P" + "." * 17
        probe_layout[1] = ".#" + "." * 18
        try:
            probe = self.PlatformerScene(self.director, probe_layout, theme_name=self.theme_names[0])
            for attr in ("tile_size", "TILE_SIZE", "TILE"):
                if hasattr(probe, attr):
                    val = getattr(probe, attr)
                    if isinstance(val, int) and 16 <= val <= 100:
                        self.tile_size = val
                        break

            # Detect origin_y from the top-most solid tile placed at row 0
            for attr in ("solids", "solid_rects", "tiles", "blocks"):
                items = getattr(probe, attr, None)
                if items:
                    first = items[0]
                    rect = first if isinstance(first, pygame.Rect) else (
                        first.get("rect") if isinstance(first, dict) else getattr(first, "rect", None)
                    )
                    if isinstance(rect, pygame.Rect):
                        self.origin_y = rect.y
                        self.tile_size = rect.width
                        break

            for attr in ("cam_x", "camera_x", "scroll_x"):
                if hasattr(probe, attr):
                    self.cam_attr = attr
                    break
        except Exception as e:
            print(f"Editor probe notice (using defaults 50px, y=50): {e}")

    def _layout_strings(self):
        return ["".join(r) for r in self.current_grid]

    def _rebuild_preview_scene(self):
        """Rebuilds the live PlatformerScene used for exact WYSIWYG rendering."""
        self.director.school_fr_done = False
        self.director.school_en_done = False
        try:
            self.preview_scene = self.PlatformerScene(
                self.director,
                self._layout_strings(),
                theme_name=self.current_world["theme"],
            )
            self._sync_preview_camera()
        except Exception as e:
            self.preview_scene = None
            print(f"Preview rebuild fallback: {e}")

    def _sync_preview_camera(self):
        if self.preview_scene is not None:
            setattr(self.preview_scene, self.cam_attr, self.cam_x)

    def _set_toast(self, msg, col=UI_OK, frames=150):
        self.toast_msg = msg
        self.toast_col = col
        self.toast_timer = frames

    # ---------------------------------------------------------
    # UNDO / REDO
    # ---------------------------------------------------------
    def _push_undo(self):
        wid = self.current_world["id"]
        stack = self.undo_stacks.setdefault(wid, [])
        stack.append((copy.deepcopy(self.current_grid), self.current_world["theme"]))
        if len(stack) > 60:
            stack.pop(0)
        self.redo_stacks[wid] = []

    def undo(self):
        wid = self.current_world["id"]
        stack = self.undo_stacks.get(wid, [])
        if not stack:
            self._set_toast("Nothing to undo", UI_MUTED, 80)
            return
        self.redo_stacks.setdefault(wid, []).append(
            (copy.deepcopy(self.current_grid), self.current_world["theme"])
        )
        grid, theme = stack.pop()
        self.current_world["grid"] = grid
        self.current_world["theme"] = theme
        self.cam_x = min(self.cam_x, self.max_cam_x)
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast("Undid last change", UI_ACCENT, 80)

    def redo(self):
        wid = self.current_world["id"]
        stack = self.redo_stacks.get(wid, [])
        if not stack:
            self._set_toast("Nothing to redo", UI_MUTED, 80)
            return
        self.undo_stacks.setdefault(wid, []).append(
            (copy.deepcopy(self.current_grid), self.current_world["theme"])
        )
        grid, theme = stack.pop()
        self.current_world["grid"] = grid
        self.current_world["theme"] = theme
        self.cam_x = min(self.cam_x, self.max_cam_x)
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast("Redid change", UI_ACCENT, 80)

    # ---------------------------------------------------------
    # WORLD OPERATIONS
    # ---------------------------------------------------------
    def switch_world(self, delta):
        self.world_idx = (self.world_idx + delta) % len(self.worlds)
        self.cam_x = 0.0
        self.delete_confirm_timer = 0
        self._rebuild_preview_scene()

    def _next_world_id(self):
        existing = {w["id"] for w in self.worlds}
        n = 1
        while f"WORLD_{n}" in existing:
            n += 1
        return f"WORLD_{n}"

    def new_world(self):
        new_id = self._next_world_id()
        self.worlds.append({
            "id": new_id,
            "theme": self.current_world["theme"],
            "grid": make_blank_grid(cols=44),
        })
        self.world_idx = len(self.worlds) - 1
        self.cam_x = 0.0
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast(f"Created {new_id}", UI_OK)

    def duplicate_world(self):
        new_id = self._next_world_id()
        self.worlds.append({
            "id": new_id,
            "theme": self.current_world["theme"],
            "grid": copy.deepcopy(self.current_grid),
        })
        self.world_idx = len(self.worlds) - 1
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast(f"Duplicated as {new_id}", UI_OK)

    def delete_world(self):
        if len(self.worlds) <= 1:
            self._set_toast("Cannot delete the only world", UI_WARN)
            return
        if self.delete_confirm_timer <= 0:
            self.delete_confirm_timer = 180
            self._set_toast("Click DELETE again to confirm", UI_ERR, 180)
            return
        removed_id = self.current_world["id"]
        self.worlds.pop(self.world_idx)
        self.world_idx = max(0, self.world_idx - 1)
        self.cam_x = 0.0
        self.delete_confirm_timer = 0
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast(f"Deleted {removed_id}", UI_WARN)

    def cycle_theme(self, delta):
        self._push_undo()
        cur = self.current_world["theme"]
        idx = self.theme_names.index(cur) if cur in self.theme_names else 0
        self.current_world["theme"] = self.theme_names[(idx + delta) % len(self.theme_names)]
        self.dirty = True
        self._rebuild_preview_scene()

    def resize_cols(self, delta):
        new_cols = max(MIN_COLS, min(MAX_COLS, self.num_cols + delta))
        if new_cols == self.num_cols:
            return
        self._push_undo()
        grid = self.current_grid
        if new_cols > self.num_cols:
            add = new_cols - self.num_cols
            for r_idx, row in enumerate(grid):
                # Extend ground on bottom rows if the right edge is already ground
                fill = "#" if (r_idx >= len(grid) - 2 and row[-1] == "#") else "."
                row.extend([fill] * add)
        else:
            for r_idx in range(len(grid)):
                grid[r_idx] = grid[r_idx][:new_cols]
        self.cam_x = min(self.cam_x, self.max_cam_x)
        self.dirty = True
        self._rebuild_preview_scene()
        self._set_toast(f"Stage width: {new_cols} cols", UI_ACCENT, 90)

    def save_worlds(self):
        checks = validate_world(self.current_grid)
        errs = [m for lvl, m in checks if lvl == "err"]
        warns = [m for lvl, m in checks if lvl == "warn"]
        try:
            save_raw_worlds(self.worlds_path, self.worlds, make_backup=(not self.backup_done))
            self.backup_done = True
            self.dirty = False
            if errs:
                self._set_toast(f"Saved (with {len(errs)} error(s) — check sidebar)", UI_WARN, 200)
            elif warns:
                self._set_toast(f"Saved worlds.txt ({len(warns)} warning(s))", UI_ACCENT, 160)
            else:
                self._set_toast("Saved worlds.txt cleanly!", UI_OK, 150)
        except Exception as e:
            self._set_toast(f"Save failed: {e}", UI_ERR, 220)

    # ---------------------------------------------------------
    # PLAYTEST MODE
    # ---------------------------------------------------------
    def start_playtest(self):
        self.director.speech.stop()
        self.director.school_fr_done = False
        self.director.school_en_done = False
        self.playtest_clear_msg = ""

        try:
            scene = self.PlatformerScene(
                self.director,
                self._layout_strings(),
                theme_name=self.current_world["theme"],
            )
        except Exception as e:
            self._set_toast(f"Playtest error: {e}", UI_ERR, 220)
            return

        self.playtest_scene = scene
        self.director.overworld_scene = scene
        self.director.active_scene = scene

        def _mock_enter(lang="en"):
            if lang == "fr":
                self.director.school_fr_done = True
            else:
                self.director.school_en_done = True
            if hasattr(scene, "reset_after_school"):
                scene.reset_after_school(lang)
            self._set_toast(f"Playtest: {lang.upper()} School completed!", UI_OK, 120)

        def _mock_advance():
            self.playtest_clear_msg = "STAGE CLEAR! Press ESC to return to Editor"
            self._set_toast("Stage Clear!", UI_OK, 180)

        self.director.enter_school = _mock_enter
        self.director.advance_level = _mock_advance
        self.mode = "playtest"

    def stop_playtest(self):
        self.director.speech.stop()
        self.playtest_scene = None
        self.mode = "edit"
        self.playtest_clear_msg = ""
        self._rebuild_preview_scene()

    # ---------------------------------------------------------
    # TILE PAINTING
    # ---------------------------------------------------------
    def screen_to_cell(self, mx, my):
        if not (0 <= mx < GAME_W and TOP_BAR_H <= my < TOP_BAR_H + GAME_H):
            return None
        gx = mx + self.cam_x
        gy = (my - TOP_BAR_H) - self.origin_y
        col = int(gx // self.tile_size)
        row = int(gy // self.tile_size)
        if 0 <= row < self.num_rows and 0 <= col < self.num_cols:
            return (row, col)
        return None

    def paint_cell(self, row, col, ch):
        grid = self.current_grid
        if grid[row][col] == ch:
            return
        if ch in SINGLETON_CHARS:
            for r in range(self.num_rows):
                for c in range(self.num_cols):
                    if grid[r][c] == ch:
                        grid[r][c] = "."
        grid[row][col] = ch
        self.dirty = True
        self._rebuild_preview_scene()

    # ---------------------------------------------------------
    # UI BUTTON LAYOUT
    # ---------------------------------------------------------
    def _build_ui_buttons(self):
        # Top toolbar buttons
        self.btn_save = UIButton((16, 10, 100, 34), "SAVE", self.save_worlds, bg=(36, 68, 128))
        self.btn_undo = UIButton((126, 10, 74, 34), "UNDO", self.undo)
        self.btn_redo = UIButton((208, 10, 74, 34), "REDO", self.redo)
        self.btn_grid = UIButton((298, 10, 86, 34), "GRID [G]", self._toggle_grid)
        self.btn_jump = UIButton((392, 10, 114, 34), "JUMPS [J]", self._toggle_jump)
        self.btn_play = UIButton((GAME_W - 156, 10, 142, 34), "PLAYTEST [F5]", self.start_playtest, bg=UI_PLAY, text_col=(10, 22, 16))
        self.btn_stop = UIButton((GAME_W - 170, 10, 156, 34), "STOP [ESC]", self.stop_playtest, bg=UI_ERR)

        # Sidebar buttons (x = GAME_W + 14 .. WIN_W - 14)
        sx = GAME_W + 14
        sw = SIDEBAR_W - 28
        self.btn_w_prev = UIButton((sx, 96, 40, 32), "<", lambda: self.switch_world(-1))
        self.btn_w_next = UIButton((sx + sw - 40, 96, 40, 32), ">", lambda: self.switch_world(1))
        self.btn_w_new  = UIButton((sx, 136, 78, 30), "+ NEW", self.new_world)
        self.btn_w_dup  = UIButton((sx + 86, 136, 82, 30), "DUP", self.duplicate_world)
        self.btn_w_del  = UIButton((sx + 176, 136, 76, 30), "DEL", self.delete_world, bg=(88, 32, 42))

        self.btn_t_prev = UIButton((sx, 208, 40, 32), "<", lambda: self.cycle_theme(-1))
        self.btn_t_next = UIButton((sx + sw - 40, 208, 40, 32), ">", lambda: self.cycle_theme(1))

        self.btn_c_sub  = UIButton((sx, 294, 72, 32), "-10", lambda: self.resize_cols(-10))
        self.btn_c_add  = UIButton((sx + sw - 72, 294, 72, 32), "+10", lambda: self.resize_cols(10))

        self.edit_buttons = [
            self.btn_save, self.btn_undo, self.btn_redo, self.btn_grid, self.btn_jump, self.btn_play,
            self.btn_w_prev, self.btn_w_next, self.btn_w_new, self.btn_w_dup, self.btn_w_del,
            self.btn_t_prev, self.btn_t_next, self.btn_c_sub, self.btn_c_add,
        ]

        # Bottom palette buttons
        self.palette_rects = []
        pad = 8
        btn_w = (WIN_W - pad * (len(PALETTE) + 1)) // len(PALETTE)
        py = TOP_BAR_H + GAME_H + 30
        for i, item in enumerate(PALETTE):
            px = pad + i * (btn_w + pad)
            self.palette_rects.append((item[0], pygame.Rect(px, py, btn_w, 56)))

        # Scrollbar track
        self.scroll_track = pygame.Rect(16, TOP_BAR_H + GAME_H + 8, GAME_W - 32, 14)

    def _toggle_grid(self):
        self.show_grid = not self.show_grid

    def _toggle_jump(self):
        self.show_jump_guide = not self.show_jump_guide

    def _scrollbar_thumb(self):
        if self.max_cam_x <= 0:
            return pygame.Rect(self.scroll_track)
        total_w = self.num_cols * self.tile_size
        ratio = min(1.0, GAME_W / max(1, total_w))
        thumb_w = max(44, int(self.scroll_track.w * ratio))
        travel = self.scroll_track.w - thumb_w
        tx = self.scroll_track.x + int((self.cam_x / self.max_cam_x) * travel)
        return pygame.Rect(tx, self.scroll_track.y, thumb_w, self.scroll_track.h)

    def _set_cam_from_scrollbar(self, mx):
        if self.max_cam_x <= 0:
            self.cam_x = 0.0
            return
        thumb = self._scrollbar_thumb()
        travel = max(1, self.scroll_track.w - thumb.w)
        rel = (mx - self.scroll_track.x - thumb.w / 2) / travel
        self.cam_x = max(0.0, min(float(self.max_cam_x), rel * self.max_cam_x))
        self._sync_preview_camera()

    # ---------------------------------------------------------
    # EVENT HANDLING
    # ---------------------------------------------------------
    def handle_event(self, event):
        if self.mode == "playtest":
            self._handle_playtest_event(event)
            return

        mods = pygame.key.get_mods()
        ctrl = bool(mods & (pygame.KMOD_CTRL | pygame.KMOD_META))
        alt = bool(mods & pygame.KMOD_ALT)

        if event.type == pygame.KEYDOWN:
            if ctrl and event.key == pygame.K_s:
                self.save_worlds()
                return
            if ctrl and event.key == pygame.K_z:
                if mods & pygame.KMOD_SHIFT:
                    self.redo()
                else:
                    self.undo()
                return
            if ctrl and event.key == pygame.K_y:
                self.redo()
                return
            if event.key == pygame.K_F5:
                self.start_playtest()
                return
            if event.key == pygame.K_g:
                self.show_grid = not self.show_grid
                return
            if event.key == pygame.K_j:
                self.show_jump_guide = not self.show_jump_guide
                return
            if event.key in SHORTCUT_KEYS:
                self.selected_char = SHORTCUT_KEYS[event.key]
                return

        elif event.type == pygame.MOUSEWHEEL:
            step = -event.y * self.tile_size * 2
            self.cam_x = max(0.0, min(float(self.max_cam_x), self.cam_x + step))
            self._sync_preview_camera()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if event.button == 1:
                # Check UI buttons
                for btn in self.edit_buttons:
                    if btn.rect.collidepoint(mx, my):
                        if btn.action:
                            btn.action()
                        return
                # Check palette
                for ch, rect in self.palette_rects:
                    if rect.collidepoint(mx, my):
                        self.selected_char = ch
                        return
                # Check scrollbar
                if self.scroll_track.inflate(0, 10).collidepoint(mx, my):
                    self.dragging_scrollbar = True
                    self._set_cam_from_scrollbar(mx)
                    return
                # Check canvas
                cell = self.screen_to_cell(mx, my)
                if cell:
                    r, c = cell
                    if alt:
                        self.selected_char = self.current_grid[r][c]
                        lbl = PALETTE_BY_CHAR.get(self.selected_char, ("?", "Tile"))[1]
                        self._set_toast(f"Picked: {lbl} ({self.selected_char})", UI_ACCENT, 70)
                    else:
                        self._push_undo()
                        self.painting = True
                        self.paint_cell(r, c, self.selected_char)

            elif event.button == 3:
                cell = self.screen_to_cell(mx, my)
                if cell:
                    self._push_undo()
                    self.erasing = True
                    self.paint_cell(cell[0], cell[1], ".")

            elif event.button == 2:
                self.panning = True
                self.pan_last_x = mx

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.painting = False
                self.dragging_scrollbar = False
            elif event.button == 3:
                self.erasing = False
            elif event.button == 2:
                self.panning = False

        elif event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            if self.dragging_scrollbar:
                self._set_cam_from_scrollbar(mx)
            elif self.panning:
                dx = self.pan_last_x - mx
                self.pan_last_x = mx
                self.cam_x = max(0.0, min(float(self.max_cam_x), self.cam_x + dx))
                self._sync_preview_camera()
            elif self.painting:
                cell = self.screen_to_cell(mx, my)
                if cell:
                    self.paint_cell(cell[0], cell[1], self.selected_char)
            elif self.erasing:
                cell = self.screen_to_cell(mx, my)
                if cell:
                    self.paint_cell(cell[0], cell[1], ".")

    def _handle_playtest_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.stop_playtest()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_stop.rect.collidepoint(event.pos):
                self.stop_playtest()
                return

        # Translate mouse coordinates into the 900x650 game viewport
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            mx, my = event.pos
            if 0 <= mx < GAME_W and TOP_BAR_H <= my < TOP_BAR_H + GAME_H:
                attrs = dict(event.dict)
                attrs["pos"] = (mx, my - TOP_BAR_H)
                translated = pygame.event.Event(event.type, attrs)
                self.playtest_scene.handle_event(translated)
            return

        self.playtest_scene.handle_event(event)

    # ---------------------------------------------------------
    # UPDATE
    # ---------------------------------------------------------
    def update(self):
        if self.toast_timer > 0:
            self.toast_timer -= 1
        if self.delete_confirm_timer > 0:
            self.delete_confirm_timer -= 1

        if self.mode == "playtest" and self.playtest_scene:
            self.playtest_scene.update()
            return

        # Keyboard smooth horizontal panning
        keys = pygame.key.get_pressed()
        pan_speed = 14 if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) else 8
        moved = False
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.cam_x = max(0.0, self.cam_x - pan_speed)
            moved = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.cam_x = min(float(self.max_cam_x), self.cam_x + pan_speed)
            moved = True
        if moved:
            self._sync_preview_camera()

    # ---------------------------------------------------------
    # DRAWING
    # ---------------------------------------------------------
    def _draw_fallback_schematic(self, surf):
        surf.fill((28, 36, 52))
        grid = self.current_grid
        ts = self.tile_size
        start_c = max(0, int(self.cam_x // ts))
        end_c = min(self.num_cols, start_c + (GAME_W // ts) + 2)
        for r in range(self.num_rows):
            sy = self.origin_y + r * ts
            for c in range(start_c, end_c):
                ch = grid[r][c]
                if ch == ".":
                    continue
                sx = int(c * ts - self.cam_x)
                col = PALETTE_BY_CHAR.get(ch, (ch, ch, "", (140, 140, 140), False))[3]
                rect = pygame.Rect(sx + 2, sy + 2, ts - 4, ts - 4)
                pygame.draw.rect(surf, col, rect, border_radius=6)
                lbl = self.font_md.render(ch, True, (255, 255, 255))
                surf.blit(lbl, lbl.get_rect(center=rect.center))

    def _draw_grid_overlay(self, surf):
        ts = self.tile_size
        start_c = max(0, int(self.cam_x // ts))
        end_c = min(self.num_cols, start_c + (GAME_W // ts) + 2)

        overlay = pygame.Surface((GAME_W, GAME_H), pygame.SRCALPHA)
        for c in range(start_c, end_c + 1):
            sx = int(c * ts - self.cam_x)
            alpha = 72 if c % 5 == 0 else 32
            pygame.draw.line(overlay, (255, 255, 255, alpha), (sx, self.origin_y), (sx, self.origin_y + self.num_rows * ts), 1)
            if c % 5 == 0 and c < self.num_cols:
                lbl = self.font_xs.render(str(c), True, (255, 255, 255))
                overlay.blit(lbl, (sx + 3, self.origin_y + 2))

        for r in range(self.num_rows + 1):
            sy = self.origin_y + r * ts
            pygame.draw.line(overlay, (255, 255, 255, 36), (0, sy), (GAME_W, sy), 1)

        surf.blit(overlay, (0, 0))

    def _draw_jump_guide(self, surf, hover_cell):
        """Draws single-jump (~3.5t), double-jump (~6t), and spring (~6.5t) guides."""
        ts = self.tile_size
        overlay = pygame.Surface((GAME_W, GAME_H), pygame.SRCALPHA)

        # Draw spring boost markers above every placed spring '^'
        grid = self.current_grid
        for r in range(self.num_rows):
            for c in range(self.num_cols):
                if grid[r][c] == "^":
                    cx = int(c * ts + ts // 2 - self.cam_x)
                    if -ts <= cx <= GAME_W + ts:
                        base_y = self.origin_y + r * ts
                        top_y = base_y - int(6.5 * ts)
                        pygame.draw.line(overlay, (255, 90, 120, 150), (cx, base_y), (cx, top_y), 2)
                        pygame.draw.line(overlay, (255, 90, 120, 190), (cx - 18, top_y), (cx + 18, top_y), 2)

        # Draw jump reach arcs from hovered cell
        if hover_cell:
            hr, hc = hover_cell
            cx = int(hc * ts + ts // 2 - self.cam_x)
            base_y = self.origin_y + hr * ts

            # Single jump (~3.5 tiles high, ~4.5 tiles wide each side)
            r1 = pygame.Rect(cx - int(4.5 * ts), base_y - int(3.5 * ts), int(9.0 * ts), int(7.0 * ts))
            pygame.draw.arc(overlay, (80, 230, 160, 175), r1, 0, math.pi, 2)

            # Double jump (~6.0 tiles high, ~7.0 tiles wide each side)
            r2 = pygame.Rect(cx - int(7.0 * ts), base_y - int(6.0 * ts), int(14.0 * ts), int(12.0 * ts))
            pygame.draw.arc(overlay, (255, 214, 70, 150), r2, 0, math.pi, 2)

            # Legend tag near cursor
            tag = self.font_xs.render("Green: 1x Jump (~3.5t) | Gold: 2x Jump (~6t) | Pink: Spring (~6.5t)", True, (255, 255, 255))
            pill = pygame.Rect(12, GAME_H - 28, tag.get_width() + 16, 22)
            pygame.draw.rect(overlay, (16, 20, 30, 210), pill, border_radius=5)
            overlay.blit(tag, (pill.x + 8, pill.y + 4))

        surf.blit(overlay, (0, 0))

    def _draw_top_bar(self, mouse_pos):
        pygame.draw.rect(self.screen, UI_PANEL, (0, 0, WIN_W, TOP_BAR_H))
        pygame.draw.line(self.screen, UI_BORDER, (0, TOP_BAR_H - 1), (WIN_W, TOP_BAR_H - 1), 1)

        if self.mode == "playtest":
            banner = f"PLAYTESTING: {self.current_world['id']}  ({self.current_world['theme']})  —  Arrow/WASD + Space  |  ESC to return"
            txt = self.font_md.render(banner, True, UI_ACCENT)
            self.screen.blit(txt, (18, 16))
            self.btn_stop.draw(self.screen, self.font_sm, hovered=self.btn_stop.rect.collidepoint(mouse_pos))
        else:
            for btn in (self.btn_save, self.btn_undo, self.btn_redo, self.btn_grid, self.btn_jump, self.btn_play):
                active = (btn is self.btn_grid and self.show_grid) or (btn is self.btn_jump and self.show_jump_guide)
                btn.draw(self.screen, self.font_sm, hovered=btn.rect.collidepoint(mouse_pos), active=active)

            # Dirty indicator + title in top-right area
            dirty_tag = " *" if self.dirty else ""
            title = self.font_md.render(f"WORLD EDITOR{dirty_tag}", True, UI_ACCENT if self.dirty else UI_TEXT)
            self.screen.blit(title, (GAME_W + 16, 16))

        # Toast message
        if self.toast_timer > 0 and self.toast_msg:
            t_surf = self.font_sm.render(self.toast_msg, True, self.toast_col)
            pill = pygame.Rect(0, 0, t_surf.get_width() + 22, 28)
            pill.center = (GAME_W // 2, TOP_BAR_H + 20)
            pygame.draw.rect(self.screen, (16, 18, 26), pill, border_radius=8)
            pygame.draw.rect(self.screen, self.toast_col, pill, width=2, border_radius=8)
            self.screen.blit(t_surf, t_surf.get_rect(center=pill.center))

    def _draw_sidebar(self, mouse_pos, hover_cell):
        sb_rect = pygame.Rect(GAME_W, TOP_BAR_H, SIDEBAR_W, GAME_H)
        pygame.draw.rect(self.screen, UI_PANEL, sb_rect)
        pygame.draw.line(self.screen, UI_BORDER, (GAME_W, TOP_BAR_H), (GAME_W, TOP_BAR_H + GAME_H), 1)

        sx = GAME_W + 14
        sw = SIDEBAR_W - 28

        # Section 1: World Selector
        self.screen.blit(self.font_xs.render(f"WORLD ({self.world_idx + 1}/{len(self.worlds)})", True, UI_MUTED), (sx, 74))
        w_box = pygame.Rect(sx + 46, 96, sw - 92, 32)
        pygame.draw.rect(self.screen, UI_BG, w_box, border_radius=5)
        w_txt = self.font_md.render(self.current_world["id"], True, UI_ACCENT)
        self.screen.blit(w_txt, w_txt.get_rect(center=w_box.center))

        # Section 2: Theme Switcher
        self.screen.blit(self.font_xs.render("THEME (LIVE PREVIEW)", True, UI_MUTED), (sx, 186))
        t_box = pygame.Rect(sx + 46, 208, sw - 92, 32)
        pygame.draw.rect(self.screen, UI_BG, t_box, border_radius=5)
        t_txt = self.font_sm.render(self.current_world["theme"], True, UI_TEXT)
        self.screen.blit(t_txt, t_txt.get_rect(center=t_box.center))

        # Warn if gameplay_parameters.WORLD_THEME_OVERRIDES overrides this world
        override = self.theme_overrides.get(self.current_world["id"])
        if override and override != self.current_world["theme"]:
            warn_lbl = self.font_xs.render(f"Note: overridden to '{override}' in params", True, UI_WARN)
            self.screen.blit(warn_lbl, (sx, 246))

        # Section 3: Stage Width
        self.screen.blit(self.font_xs.render("STAGE WIDTH (COLUMNS)", True, UI_MUTED), (sx, 272))
        c_box = pygame.Rect(sx + 78, 294, sw - 156, 32)
        pygame.draw.rect(self.screen, UI_BG, c_box, border_radius=5)
        c_txt = self.font_md.render(f"{self.num_cols}", True, UI_TEXT)
        self.screen.blit(c_txt, c_txt.get_rect(center=c_box.center))

        # Draw sidebar buttons
        if self.mode == "edit":
            for btn in (
                self.btn_w_prev, self.btn_w_next, self.btn_w_new, self.btn_w_dup, self.btn_w_del,
                self.btn_t_prev, self.btn_t_next, self.btn_c_sub, self.btn_c_add,
            ):
                btn.draw(self.screen, self.font_sm, hovered=btn.rect.collidepoint(mouse_pos))

        # Divider
        pygame.draw.line(self.screen, UI_BORDER, (sx, 344), (sx + sw, 344), 1)

        # Section 4: Live Sanity Checks
        self.screen.blit(self.font_xs.render("SANITY CHECKS", True, UI_MUTED), (sx, 356))
        checks = validate_world(self.current_grid)
        y = 380
        for lvl, msg in checks[:7]:
            col = UI_OK if lvl == "ok" else (UI_WARN if lvl == "warn" else UI_ERR)
            dot = "[OK]" if lvl == "ok" else ("[!]" if lvl == "warn" else "[X]")
            line = self.font_xs.render(f"{dot} {msg}", True, col)
            self.screen.blit(line, (sx, y))
            y += 22

        # Divider
        pygame.draw.line(self.screen, UI_BORDER, (sx, 550), (sx + sw, 550), 1)

        # Section 5: Cursor & Quick Tips
        if hover_cell:
            r, c = hover_cell
            ch = self.current_grid[r][c]
            lbl = PALETTE_BY_CHAR.get(ch, (ch, "Unknown"))[1]
            info = f"Cursor: row {r}, col {c}  [{ch}: {lbl}]"
        else:
            info = "Cursor: outside canvas"
        self.screen.blit(self.font_xs.render(info, True, UI_TEXT), (sx, 562))

        tips = [
            "L-Click: Paint  |  R-Click: Erase",
            "Alt+Click: Eyedropper",
            "A/D, Wheel, Mid-Drag: Pan",
            "Ctrl/Cmd+S: Save worlds.txt",
        ]
        ty = 592
        for tip in tips:
            self.screen.blit(self.font_xs.render(tip, True, UI_MUTED), (sx, ty))
            ty += 20

    def _draw_bottom_bar(self, mouse_pos):
        by = TOP_BAR_H + GAME_H
        pygame.draw.rect(self.screen, UI_PANEL, (0, by, WIN_W, BOTTOM_BAR_H))
        pygame.draw.line(self.screen, UI_BORDER, (0, by), (WIN_W, by), 1)

        # Scrollbar
        pygame.draw.rect(self.screen, UI_BG, self.scroll_track, border_radius=7)
        thumb = self._scrollbar_thumb()
        thumb_col = UI_ACCENT if self.dragging_scrollbar else UI_CARD_HI
        pygame.draw.rect(self.screen, thumb_col, thumb, border_radius=7)

        # Tile Palette
        for ch, rect in self.palette_rects:
            _, label, key_lbl, swatch, _ = PALETTE_BY_CHAR[ch]
            is_sel = (ch == self.selected_char)
            is_hov = rect.collidepoint(mouse_pos)
            bg = UI_CARD_HI if (is_sel or is_hov) else UI_CARD
            bd = UI_ACCENT if is_sel else (UI_TEXT if is_hov else UI_BORDER)

            pygame.draw.rect(self.screen, bg, rect, border_radius=7)
            pygame.draw.rect(self.screen, bd, rect, width=2 if is_sel else 1, border_radius=7)

            # Swatch square with ASCII char
            sw_rect = pygame.Rect(rect.x + 8, rect.y + 8, 24, 24)
            pygame.draw.rect(self.screen, swatch, sw_rect, border_radius=4)
            ch_txt = self.font_sm.render(ch, True, (255, 255, 255))
            self.screen.blit(ch_txt, ch_txt.get_rect(center=sw_rect.center))

            # Key badge
            k_txt = self.font_xs.render(f"[{key_lbl}]", True, UI_ACCENT if is_sel else UI_MUTED)
            self.screen.blit(k_txt, (rect.right - k_txt.get_width() - 6, rect.y + 8))

            # Label
            l_txt = self.font_xs.render(label, True, UI_TEXT)
            self.screen.blit(l_txt, (rect.x + 8, rect.bottom - 18))

    def draw(self):
        self.screen.fill(UI_BG)
        mouse_pos = pygame.mouse.get_pos()
        hover_cell = None if self.mode == "playtest" else self.screen_to_cell(*mouse_pos)

        # 1. Draw 900x650 game viewport
        if self.mode == "playtest" and self.playtest_scene:
            self.playtest_scene.draw(self.game_surf)
            if self.playtest_clear_msg:
                bar = pygame.Rect(150, GAME_H // 2 - 36, GAME_W - 300, 72)
                pygame.draw.rect(self.game_surf, (16, 22, 34), bar, border_radius=12)
                pygame.draw.rect(self.game_surf, UI_OK, bar, width=3, border_radius=12)
                txt = self.font_lg.render(self.playtest_clear_msg, True, UI_OK)
                self.game_surf.blit(txt, txt.get_rect(center=bar.center))
        else:
            if self.preview_scene is not None:
                self._sync_preview_camera()
                self.preview_scene.draw(self.game_surf)
            else:
                self._draw_fallback_schematic(self.game_surf)

            if self.show_grid:
                self._draw_grid_overlay(self.game_surf)
            if self.show_jump_guide:
                self._draw_jump_guide(self.game_surf, hover_cell)

            # Hover tile cursor
            if hover_cell:
                hr, hc = hover_cell
                sx = int(hc * self.tile_size - self.cam_x)
                sy = self.origin_y + hr * self.tile_size
                cur_rect = pygame.Rect(sx, sy, self.tile_size, self.tile_size)
                swatch = PALETTE_BY_CHAR[self.selected_char][3]
                pygame.draw.rect(self.game_surf, swatch, cur_rect, width=3)
                pygame.draw.rect(self.game_surf, (255, 255, 255), cur_rect.inflate(-4, -4), width=1)

        self.screen.blit(self.game_surf, (0, TOP_BAR_H))

        # 2. Draw Editor Chrome
        self._draw_sidebar(mouse_pos, hover_cell)
        self._draw_bottom_bar(mouse_pos)
        self._draw_top_bar(mouse_pos)


# -------------------------------------------------------------
# ENTRY POINT
# -------------------------------------------------------------
def main():
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H), pygame.SCALED)
    pygame.display.set_caption("Pippa's School Quest — Platform World Editor")
    clock = pygame.time.Clock()

    # Import game modules AFTER display is initialized (for .convert() backdrops)
    import gameplay_parameters
    import platformer_themes
    from pippa_educational_retrogame import GameDirector
    from scene_platformer import PlatformerScene

    director = GameDirector()
    director.speech.stop()

    themes_dict = getattr(platformer_themes, "THEMES", {"sunny": {}})
    theme_overrides = getattr(gameplay_parameters, "WORLD_THEME_OVERRIDES", {})

    app = WorldEditorApp(screen, director, PlatformerScene, themes_dict, theme_overrides)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                director.speech.stop()
                pygame.quit()
                sys.exit()
            app.handle_event(event)

        app.update()
        app.draw()
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()