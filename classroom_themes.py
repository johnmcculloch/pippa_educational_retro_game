import math
import sys
import pygame

# -------------------------------------------------------------
# CLASSROOM THEME REGISTRY
# Mirrors platformer_themes.py palettes for seamless indoor/outdoor flow
# -------------------------------------------------------------
CLASSROOM_THEMES = {
    "classic": {
        "style": "classic",
        "bg_top": (32, 46, 68),
        "bg_bot": (24, 34, 52),
        "wall_trim": (78, 98, 128),
        "floor_fill": (46, 58, 78),
        "floor_line": (96, 116, 148),
        "panel_bg": (22, 30, 48),
        "panel_border": (118, 148, 196),
        "panel_accent": (255, 214, 70),
        "text_primary": (248, 250, 255),
        "text_muted": (176, 194, 222),
        "block_bg": (58, 114, 212),
        "block_border": (226, 238, 255),
        "block_hi": (108, 158, 245),
        "block_text": (255, 255, 255),
        "active_bg": (235, 172, 36),
        "active_border": (255, 242, 168),
        "active_text": (38, 24, 6),
        "ok_bg": (34, 164, 96),
        "ok_border": (168, 248, 202),
        "ok_text": (255, 255, 255),
        "err_bg": (204, 54, 68),
        "err_border": (255, 178, 186),
        "err_text": (255, 255, 255),
        "slot_bg": (18, 26, 42),
        "slot_border": (124, 152, 196),
        "slot_hi_border": (255, 214, 70),
    },
    "art_deco": {
        "style": "art_deco",
        "bg_top": (16, 26, 54),
        "bg_mid": (26, 40, 70),
        "bg_bot": (44, 38, 52),
        "sunburst_tint": (248, 214, 134, 18),
        "sunburst_ring": (244, 206, 128, 26),
        "gold_hi": (246, 214, 126),
        "gold_mid": (200, 152, 64),
        "gold_dark": (92, 64, 28),
        "bronze": (38, 28, 20),
        "floor_fill": (46, 40, 48),
        "floor_line": (146, 114, 62),
        "panel_bg": (18, 28, 52),
        "panel_border": (246, 214, 126),
        "panel_accent": (200, 152, 64),
        "text_primary": (252, 240, 204),
        "text_muted": (198, 182, 146),
        "block_bg": (34, 78, 92),
        "block_border": (246, 214, 126),
        "block_hi": (66, 118, 124),
        "block_text": (252, 240, 204),
        "active_bg": (228, 176, 56),
        "active_border": (255, 244, 184),
        "active_text": (38, 24, 10),
        "ok_bg": (34, 138, 96),
        "ok_border": (246, 224, 148),
        "ok_text": (252, 246, 220),
        "err_bg": (148, 38, 54),
        "err_border": (246, 198, 138),
        "err_text": (255, 238, 224),
        "slot_bg": (14, 20, 38),
        "slot_border": (176, 138, 72),
        "slot_hi_border": (255, 224, 102),
    },
    "blueprint": {
        "style": "blueprint",
        "bg_top": (18, 62, 116),
        "bg_bot": (24, 78, 138),
        "grid_minor": (30, 86, 146),
        "grid_major": (46, 112, 178),
        "draft_faint": (86, 152, 214),
        "line_cyan": (164, 224, 255),
        "line_white": (236, 248, 255),
        "tile_fill": (16, 54, 100),
        "hatch_primary": (76, 144, 208),
        "gold_hi": (255, 224, 86),
        "gold_dark": (162, 104, 12),
        "panel_bg": (14, 48, 92),
        "panel_border": (236, 248, 255),
        "panel_accent": (164, 224, 255),
        "text_primary": (238, 248, 255),
        "text_muted": (152, 208, 246),
        "block_bg": (18, 58, 108),
        "block_border": (236, 248, 255),
        "block_hi": (164, 224, 255),
        "block_text": (238, 248, 255),
        "active_bg": (34, 78, 126),
        "active_border": (255, 224, 86),
        "active_text": (255, 236, 138),
        "ok_bg": (20, 96, 108),
        "ok_border": (106, 246, 188),
        "ok_text": (224, 255, 242),
        "err_bg": (96, 36, 68),
        "err_border": (255, 148, 162),
        "err_text": (255, 224, 230),
        "slot_bg": (14, 46, 88),
        "slot_border": (128, 192, 240),
        "slot_hi_border": (255, 224, 86),
    },
    "karateka": {
        "style": "karateka",
        "bg_top": (26, 22, 42),         # Apple II twilight indigo
        "bg_bot": (44, 30, 48),
        "shoji_paper": (56, 46, 58),
        "shoji_wood": (24, 16, 20),
        "timber_dark": (34, 22, 18),
        "timber_mid": (74, 46, 32),
        "vermilion": (196, 52, 44),
        "vermilion_hi": (236, 94, 74),
        "tatami_fill": (62, 58, 42),
        "tatami_line": (96, 88, 60),
        "gold_hi": (244, 212, 126),
        "panel_bg": (30, 22, 26),
        "panel_border": (212, 64, 52),
        "panel_accent": (244, 212, 126),
        "text_primary": (250, 240, 220),
        "text_muted": (198, 178, 152),
        "block_bg": (64, 42, 34),
        "block_border": (236, 196, 124),
        "block_hi": (196, 52, 44),
        "block_text": (252, 244, 224),
        "active_bg": (196, 52, 44),
        "active_border": (255, 228, 148),
        "active_text": (255, 248, 228),
        "ok_bg": (46, 124, 84),
        "ok_border": (188, 242, 196),
        "ok_text": (248, 255, 244),
        "err_bg": (132, 28, 34),
        "err_border": (255, 164, 152),
        "err_text": (255, 236, 230),
        "slot_bg": (22, 16, 22),
        "slot_border": (164, 118, 76),
        "slot_hi_border": (244, 212, 126),
    },
    "retro_crt": {
        "style": "retro_crt",
        "bg_top": (10, 14, 18),         # Deep obsidian CRT glass
        "bg_bot": (14, 20, 24),
        "scanline": (6, 10, 12),
        "grid_faint": (18, 36, 42),
        "phosphor_hi": (64, 236, 196),  # Crisp phosphor teal
        "phosphor_mid": (32, 148, 128),
        "phosphor_dim": (20, 74, 68),
        "amber_hi": (255, 196, 68),     # Vintage amber accent
        "amber_dim": (138, 92, 24),
        "gold_hi": (255, 196, 68),
        "floor_fill": (12, 18, 22),
        "panel_bg": (10, 18, 22),
        "panel_border": (64, 236, 196),
        "panel_accent": (255, 196, 68),
        "text_primary": (218, 255, 244),
        "text_muted": (110, 188, 174),
        "block_bg": (16, 34, 40),
        "block_border": (64, 236, 196),
        "block_hi": (32, 118, 104),
        "block_text": (224, 255, 246),
        "active_bg": (58, 42, 14),
        "active_border": (255, 196, 68),
        "active_text": (255, 230, 148),
        "ok_bg": (14, 68, 52),
        "ok_border": (82, 255, 168),
        "ok_text": (218, 255, 232),
        "err_bg": (68, 18, 28),
        "err_border": (255, 96, 118),
        "err_text": (255, 214, 222),
        "slot_bg": (8, 14, 18),
        "slot_border": (36, 134, 118),
        "slot_hi_border": (255, 196, 68),
    },
}

# Maps platformer theme names to classroom theme keys
_THEME_ALIAS = {
    "sunny": "classic",
    "sunset": "classic",
    "starlight": "classic",
    "classic": "classic",
    "art_deco": "art_deco",
    "blueprint": "blueprint",
    "karateka": "karateka",
    "retro_crt": "retro_crt",
    "retro_dark": "retro_crt",
    "amber_terminal": "retro_crt",
}


def resolve_theme_name(director=None, theme_name=None):
    """Resolves active theme name from explicit override, director, or overworld."""
    raw = theme_name
    if not raw and director is not None:
        raw = getattr(director, "current_theme", None)
        if not raw:
            ow = getattr(director, "overworld_scene", None)
            raw = getattr(ow, "theme_name", None)
    return _THEME_ALIAS.get(raw, "classic")


def get_classroom_theme(director=None, theme_name=None):
    """Returns the classroom theme dict for the current world or explicit theme."""
    key = resolve_theme_name(director=director, theme_name=theme_name)
    return CLASSROOM_THEMES[key]


# -------------------------------------------------------------
# INTERNAL GEOMETRY HELPERS (ZERO PER-FRAME ALLOCATIONS)
# -------------------------------------------------------------
def _lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _arc_points(cx, cy, rx, ry, start_deg, end_deg, segments=20):
    pts = []
    for i in range(segments + 1):
        deg = start_deg + (end_deg - start_deg) * (i / max(1, segments))
        rad = math.radians(deg)
        pts.append((int(cx + math.cos(rad) * rx), int(cy + math.sin(rad) * ry)))
    return pts


def _draw_dashed_line(surface, color, p1, p2, dash_len=8, gap_len=5, width=1):
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    ux = dx / dist
    uy = dy / dist
    pos = 0.0
    stride = dash_len + gap_len
    while pos < dist:
        end = min(dist, pos + dash_len)
        pygame.draw.line(
            surface,
            color,
            (int(x1 + ux * pos), int(y1 + uy * pos)),
            (int(x1 + ux * end), int(y1 + uy * end)),
            width,
        )
        pos += stride


def _draw_dashed_rect(surface, color, rect, dash_len=8, gap_len=5, width=2):
    _draw_dashed_line(surface, color, rect.topleft, rect.topright, dash_len, gap_len, width)
    _draw_dashed_line(surface, color, rect.topright, rect.bottomright, dash_len, gap_len, width)
    _draw_dashed_line(surface, color, rect.bottomright, rect.bottomleft, dash_len, gap_len, width)
    _draw_dashed_line(surface, color, rect.bottomleft, rect.topleft, dash_len, gap_len, width)


def _draw_clipped_hatch(surface, rect, color, step=10, forward=True, width=1):
    x0, y0, w, h = rect.x, rect.y, rect.w, rect.h
    if w <= 2 or h <= 2:
        return
    if forward:
        for s in range(step, w + h, step):
            lx1 = max(0, s - h)
            ly1 = s - lx1
            lx2 = min(w, s)
            ly2 = s - lx2
            pygame.draw.line(surface, color, (x0 + lx1, y0 + ly1), (x0 + lx2, y0 + ly2), width)
    else:
        for d in range(-h + step, w, step):
            lx1 = max(0, d)
            ly1 = lx1 - d
            lx2 = min(w, h + d)
            ly2 = lx2 - d
            pygame.draw.line(surface, color, (x0 + lx1, y0 + ly1), (x0 + lx2, y0 + ly2), width)


def _draw_diamond(surface, color, cx, cy, r, width=0):
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    pygame.draw.polygon(surface, color, pts, width=width)


# -------------------------------------------------------------
# 1. CACHED CLASSROOM BACKDROP (PRE-BAKED ONCE IN __init__)
# -------------------------------------------------------------
def build_classroom_backdrop(theme, width=900, height=650, hud_height=50):
    """
    Pre-renders the full-screen classroom interior ONCE onto an opaque Surface
    (using .convert() when display is active) for fast Emscripten/Web blits.
    """
    play_h = max(1, height - hud_height)
    backdrop = pygame.Surface((width, play_h))
    style = theme.get("style", "classic")

    if style == "art_deco":
        top_c, mid_c, bot_c = theme["bg_top"], theme["bg_mid"], theme["bg_bot"]
        bands = 24
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            col = _lerp_color(top_c, mid_c, t / 0.6) if t < 0.6 else _lerp_color(mid_c, bot_c, (t - 0.6) / 0.4)
            pygame.draw.rect(backdrop, col, (0, i * band_h, width, band_h))

        ray_layer = pygame.Surface((width, play_h), pygame.SRCALPHA)
        ox, oy = width // 2, 120
        radius = int(math.hypot(width, play_h))
        ray_count = 16
        for i in range(ray_count):
            ang = (i + 0.5) * (math.pi / ray_count)
            half_w = (math.pi / ray_count) * (0.26 if i % 2 == 0 else 0.14)
            pts = [
                (ox, oy),
                (int(ox + math.cos(ang - half_w) * radius), int(oy + math.sin(ang - half_w) * radius)),
                (int(ox + math.cos(ang + half_w) * radius), int(oy + math.sin(ang + half_w) * radius)),
            ]
            pygame.draw.polygon(ray_layer, theme["sunburst_tint"], pts)
        for rad in (140, 230, 330):
            pygame.draw.circle(ray_layer, theme["sunburst_ring"], (ox, oy), rad, width=2)
        backdrop.blit(ray_layer, (0, 0))

        pil_w = 22
        for px in (0, width - pil_w):
            pygame.draw.rect(backdrop, (24, 30, 50), (px, 0, pil_w, play_h))
            pygame.draw.line(backdrop, theme["gold_mid"], (px + 6, 12), (px + 6, play_h - 12), 1)
            pygame.draw.line(backdrop, theme["gold_mid"], (px + 15, 12), (px + 15, play_h - 12), 1)
        pygame.draw.line(backdrop, theme["gold_hi"], (pil_w, 0), (pil_w, play_h), 2)
        pygame.draw.line(backdrop, theme["gold_hi"], (width - pil_w, 0), (width - pil_w, play_h), 2)

        floor_y = play_h - 110
        pygame.draw.rect(backdrop, theme["floor_fill"], (pil_w, floor_y, width - pil_w * 2, 110))
        pygame.draw.rect(backdrop, theme["gold_hi"], (pil_w, floor_y, width - pil_w * 2, 3))
        pygame.draw.rect(backdrop, theme["gold_mid"], (pil_w, floor_y + 3, width - pil_w * 2, 4))
        pygame.draw.rect(backdrop, theme["gold_dark"], (pil_w, floor_y + 7, width - pil_w * 2, 2))
        for dx in range(pil_w + 48, width - pil_w - 20, 96):
            _draw_diamond(backdrop, theme["floor_line"], dx, floor_y + 58, 22, width=1)
            _draw_diamond(backdrop, theme["gold_dark"], dx, floor_y + 58, 10, width=1)
        pygame.draw.rect(backdrop, theme["gold_dark"], (pil_w + 6, 8, width - (pil_w + 6) * 2, play_h - 16), width=1)

    elif style == "blueprint":
        top_c, bot_c = theme["bg_top"], theme["bg_bot"]
        bands = 16
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            pygame.draw.rect(backdrop, _lerp_color(top_c, bot_c, t), (0, i * band_h, width, band_h))

        minor_c, major_c, draft_c = theme["grid_minor"], theme["grid_major"], theme["draft_faint"]
        for gx in range(0, width, 25):
            pygame.draw.line(backdrop, minor_c, (gx, 0), (gx, play_h), 1)
        for gy in range(0, play_h, 25):
            pygame.draw.line(backdrop, minor_c, (0, gy), (width, gy), 1)
        for gx in range(0, width, 100):
            pygame.draw.line(backdrop, major_c, (gx, 0), (gx, play_h), 1)
        for gy in range(0, play_h, 100):
            pygame.draw.line(backdrop, major_c, (0, gy), (width, gy), 1)

        for gx in range(100, width, 100):
            for gy in range(100, play_h, 100):
                pygame.draw.line(backdrop, draft_c, (gx - 4, gy), (gx + 4, gy), 1)
                pygame.draw.line(backdrop, draft_c, (gx, gy - 4), (gx, gy + 4), 1)

        pygame.draw.rect(backdrop, draft_c, (10, 10, width - 20, play_h - 20), width=1)
        pygame.draw.rect(backdrop, major_c, (16, 16, width - 32, play_h - 32), width=1)

        px, py = 20, play_h - 20
        for rad in (68, 108):
            pts = _arc_points(px, py, rad, rad, -90, 0, segments=22)
            pygame.draw.lines(backdrop, draft_c if rad == 108 else major_c, False, pts, 1)
        for deg in (-75, -60, -45, -30, -15):
            rad = math.radians(deg)
            pygame.draw.line(
                backdrop, draft_c,
                (int(px + math.cos(rad) * 86), int(py + math.sin(rad) * 86)),
                (int(px + math.cos(rad) * 112), int(py + math.sin(rad) * 112)), 1
            )

        tb = pygame.Rect(width - 178, play_h - 52, 160, 34)
        pygame.draw.rect(backdrop, theme["tile_fill"], tb)
        pygame.draw.rect(backdrop, draft_c, tb, width=1)
        pygame.draw.line(backdrop, major_c, (tb.left, tb.centery), (tb.right, tb.centery), 1)
        pygame.draw.line(backdrop, major_c, (tb.left + 64, tb.top), (tb.left + 64, tb.bottom), 1)

    elif style == "karateka":
        # Twilight dojo wall with subtle Apple II horizontal scanline banding
        top_c, bot_c = theme["bg_top"], theme["bg_bot"]
        bands = 20
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            pygame.draw.rect(backdrop, _lerp_color(top_c, bot_c, t), (0, i * band_h, width, band_h))

        # Recessed shoji-screen lattice panels along the back wall
        floor_y = play_h - 112
        shoji_top = 18
        shoji_h = floor_y - shoji_top - 10
        for sx in (36, 250, 464, 678):
            sr = pygame.Rect(sx, shoji_top, 186, shoji_h)
            pygame.draw.rect(backdrop, theme["shoji_paper"], sr)
            pygame.draw.rect(backdrop, theme["shoji_wood"], sr, width=4)
            # Kumiko wooden lattice grid
            for gx in range(sr.left + 31, sr.right, 31):
                pygame.draw.line(backdrop, theme["shoji_wood"], (gx, sr.top), (gx, sr.bottom), 2)
            for gy in range(sr.top + 38, sr.bottom, 38):
                pygame.draw.line(backdrop, theme["shoji_wood"], (sr.left, gy), (sr.right, gy), 2)

        # Subtle Apple II scanlines across the wall
        for sy in range(0, floor_y, 4):
            pygame.draw.line(backdrop, (20, 14, 24), (0, sy), (width, sy), 1)

        # Heavy timber side pillars with vermilion trim
        for px in (0, width - 26):
            pygame.draw.rect(backdrop, theme["timber_dark"], (px, 0, 26, play_h))
            pygame.draw.line(backdrop, theme["vermilion"], (px + 4 if px == 0 else px + 21, 0),
                             (px + 4 if px == 0 else px + 21, play_h), 2)

        # Tatami mat floor apron with dark timber sill
        pygame.draw.rect(backdrop, theme["tatami_fill"], (26, floor_y, width - 52, play_h - floor_y))
        pygame.draw.rect(backdrop, theme["timber_dark"], (26, floor_y, width - 52, 8))
        pygame.draw.rect(backdrop, theme["vermilion"], (26, floor_y + 8, width - 52, 3))
        for tx in range(26 + 140, width - 26, 140):
            pygame.draw.line(backdrop, theme["timber_dark"], (tx, floor_y + 11), (tx, play_h), 3)
        for ty in range(floor_y + 24, play_h, 16):
            pygame.draw.line(backdrop, theme["tatami_line"], (26, ty), (width - 26, ty), 1)

    elif style == "retro_crt":
        # Deep obsidian CRT glass gradient
        top_c, bot_c = theme["bg_top"], theme["bg_bot"]
        bands = 16
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            pygame.draw.rect(backdrop, _lerp_color(top_c, bot_c, t), (0, i * band_h, width, band_h))

        # Faint oscilloscope coordinate grid
        gf = theme["grid_faint"]
        for gx in range(0, width, 45):
            pygame.draw.line(backdrop, gf, (gx, 0), (gx, play_h), 1)
        for gy in range(0, play_h, 45):
            pygame.draw.line(backdrop, gf, (0, gy), (width, gy), 1)

        # Fine CRT scanlines baked once
        sc = theme["scanline"]
        for sy in range(0, play_h, 3):
            pygame.draw.line(backdrop, sc, (0, sy), (width, sy), 1)

        # Sleek console deck at bottom with glowing amber/teal bus line
        floor_y = play_h - 108
        pygame.draw.rect(backdrop, theme["floor_fill"], (0, floor_y, width, 108))
        pygame.draw.line(backdrop, theme["phosphor_hi"], (14, floor_y), (width - 14, floor_y), 2)
        pygame.draw.line(backdrop, theme["phosphor_dim"], (14, floor_y + 5), (width - 14, floor_y + 5), 1)
        for dx in range(50, width - 30, 100):
            pygame.draw.line(backdrop, theme["phosphor_dim"], (dx, floor_y + 5), (dx - 24, play_h), 1)

        # Outer CRT bezel frame + corner brackets
        pygame.draw.rect(backdrop, theme["phosphor_dim"], (10, 10, width - 20, play_h - 20), width=1)
        b = 18
        for (cx, cy, dx, dy) in (
            (10, 10, 1, 1), (width - 10, 10, -1, 1),
            (10, play_h - 10, 1, -1), (width - 10, play_h - 10, -1, -1),
        ):
            pygame.draw.line(backdrop, theme["amber_hi"], (cx, cy), (cx + dx * b, cy), 2)
            pygame.draw.line(backdrop, theme["amber_hi"], (cx, cy), (cx, cy + dy * b), 2)

    else:
        top_c, bot_c = theme["bg_top"], theme["bg_bot"]
        bands = 16
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            pygame.draw.rect(backdrop, _lerp_color(top_c, bot_c, t), (0, i * band_h, width, band_h))
        floor_y = play_h - 108
        pygame.draw.rect(backdrop, theme["floor_fill"], (0, floor_y, width, 108))
        pygame.draw.line(backdrop, theme["floor_line"], (0, floor_y), (width, floor_y), 3)
        pygame.draw.rect(backdrop, theme["wall_trim"], (12, 12, width - 24, play_h - 24), width=1, border_radius=8)

    if pygame.display.get_surface() is not None:
        backdrop = backdrop.convert()
    return backdrop


# -------------------------------------------------------------
# 2. SHARED THEMED WIDGETS (PANELS, BLOCKS, SLOTS, BUTTONS)
# -------------------------------------------------------------
def draw_themed_panel(surface, theme, rect, variant="header", border_override=None):
    """
    Draws a themed container panel.
    variant: 'header' (top prompt banner), 'card' (work area), 'pill' (feedback badge).
    """
    style = theme.get("style", "classic")
    bg = theme["panel_bg"]
    border = border_override or theme["panel_border"]
    accent = theme["panel_accent"]

    if style == "art_deco":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, theme["bronze"], rect.inflate(4, 4), width=2)
        pygame.draw.rect(surface, border, rect, width=2)
        if rect.w > 24 and rect.h > 20:
            pygame.draw.rect(surface, accent, rect.inflate(-8, -8), width=1)
        for cx, cy in (
            (rect.left + 6, rect.top + 6), (rect.right - 6, rect.top + 6),
            (rect.left + 6, rect.bottom - 6), (rect.right - 6, rect.bottom - 6),
        ):
            _draw_diamond(surface, border, cx, cy, 3)
        if variant == "header":
            ear_h = max(12, rect.h - 16)
            ear_y = rect.centery - ear_h // 2
            for ex in (rect.left - 8, rect.right):
                ear = pygame.Rect(ex, ear_y, 8, ear_h)
                pygame.draw.rect(surface, bg, ear)
                pygame.draw.rect(surface, border, ear, width=2)
        return

    if style == "blueprint":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, border, rect, width=2)
        if rect.w > 20 and rect.h > 18:
            pygame.draw.rect(surface, accent, rect.inflate(-8, -8), width=1)
        tick = 6
        for x, y in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            pygame.draw.line(surface, accent, (x - tick, y), (x + tick, y), 1)
            pygame.draw.line(surface, accent, (x, y - tick), (x, y + tick), 1)
        return

    if style == "karateka":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, theme["timber_dark"], rect.inflate(4, 4), width=2)
        pygame.draw.rect(surface, border, rect, width=2)
        if rect.w > 22 and rect.h > 18:
            pygame.draw.rect(surface, accent, rect.inflate(-8, -8), width=1)
        # Curved pagoda beam end-caps on header banners
        if variant == "header":
            cap_l = [(rect.left, rect.top), (rect.left - 12, rect.top - 4), (rect.left - 8, rect.bottom), (rect.left, rect.bottom)]
            cap_r = [(rect.right, rect.top), (rect.right + 12, rect.top - 4), (rect.right + 8, rect.bottom), (rect.right, rect.bottom)]
            pygame.draw.polygon(surface, border, cap_l)
            pygame.draw.polygon(surface, border, cap_r)
        return

    if style == "retro_crt":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, border, rect, width=2)
        if variant == "header":
            pygame.draw.line(surface, accent, (rect.left + 6, rect.top + 5), (rect.right - 6, rect.top + 5), 1)
        # Corner phosphor nodes
        for sx, sy in (
            (rect.left - 2, rect.top - 2), (rect.right - 2, rect.top - 2),
            (rect.left - 2, rect.bottom - 2), (rect.right - 2, rect.bottom - 2),
        ):
            pygame.draw.rect(surface, accent, (sx, sy, 4, 4))
        return

    radius = 16 if variant == "pill" else 10
    pygame.draw.rect(surface, bg, rect, border_radius=radius)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=radius)


def draw_themed_block(surface, theme, rect, label="", font=None, state="normal"):
    """
    Draws a pushable / selectable classroom block (numbers, operators, words, letters).
    state: 'normal', 'active' (held/selected), 'correct', 'wrong'.
    """
    style = theme.get("style", "classic")

    if state == "active":
        bg, border, txt_col = theme["active_bg"], theme["active_border"], theme["active_text"]
    elif state == "correct":
        bg, border, txt_col = theme["ok_bg"], theme["ok_border"], theme["ok_text"]
    elif state == "wrong":
        bg, border, txt_col = theme["err_bg"], theme["err_border"], theme["err_text"]
    else:
        bg, border, txt_col = theme["block_bg"], theme["block_border"], theme["block_text"]

    if style == "art_deco":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, theme["bronze"], rect, width=2)
        pygame.draw.rect(surface, border, rect.inflate(-4, -4), width=2)
        if rect.w >= 34 and rect.h >= 34:
            pygame.draw.rect(surface, theme["gold_mid"], rect.inflate(-10, -10), width=1)
            for sx, sy in (
                (rect.left + 7, rect.top + 7), (rect.right - 9, rect.top + 7),
                (rect.left + 7, rect.bottom - 9), (rect.right - 9, rect.bottom - 9),
            ):
                pygame.draw.rect(surface, border, (sx, sy, 2, 2))

    elif style == "blueprint":
        pygame.draw.rect(surface, bg, rect)
        strip_h = min(8, max(4, rect.h // 6))
        strip = pygame.Rect(rect.left + 2, rect.bottom - strip_h - 2, rect.w - 4, strip_h)
        _draw_clipped_hatch(surface, strip, theme["hatch_primary"], step=7, forward=True, width=1)
        pygame.draw.rect(surface, border, rect, width=2)
        inner_col = border if state == "active" else theme["line_cyan"]
        if rect.w >= 26 and rect.h >= 26:
            pygame.draw.rect(surface, inner_col, rect.inflate(-8, -8), width=1)
        for sx, sy in (
            (rect.left + 4, rect.top + 4), (rect.right - 6, rect.top + 4),
            (rect.left + 4, rect.bottom - 6), (rect.right - 6, rect.bottom - 6),
        ):
            pygame.draw.rect(surface, border, (sx, sy, 2, 2))

    elif style == "karateka":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, theme["timber_dark"], rect, width=2)
        # Top lacquer accent bar
        pygame.draw.rect(surface, theme["block_hi"] if state == "normal" else border,
                         (rect.left + 3, rect.top + 3, rect.w - 6, 4))
        pygame.draw.rect(surface, border, rect.inflate(-4, -4), width=2)

    elif style == "retro_crt":
        pygame.draw.rect(surface, bg, rect)
        # Crisp phosphor bezel + top data-bar highlight
        pygame.draw.rect(surface, border, rect, width=2)
        if rect.w >= 24 and rect.h >= 24:
            pygame.draw.line(surface, border, (rect.left + 6, rect.top + 5), (rect.right - 6, rect.top + 5), 1)
            pygame.draw.rect(surface, border, (rect.left + 4, rect.bottom - 7, 6, 3))

    else:
        pygame.draw.rect(surface, bg, rect, border_radius=8)
        if state == "normal":
            hi_rect = pygame.Rect(rect.x + 3, rect.y + 3, rect.w - 6, max(4, rect.h // 5))
            pygame.draw.rect(surface, theme["block_hi"], hi_rect, border_radius=5)
        pygame.draw.rect(surface, border, rect, width=2, border_radius=8)

    if label and font is not None:
        surf = font.render(str(label), True, txt_col)
        surface.blit(surf, surf.get_rect(center=rect.center))


def draw_themed_slot(surface, theme, rect, label="", font=None, filled=False, highlighted=False):
    """
    Draws a target drop zone (operator slot, carryover box, word blank, train car slot).
    """
    style = theme.get("style", "classic")
    bg = theme["slot_bg"]
    border = theme["slot_hi_border"] if highlighted else theme["slot_border"]

    if style == "art_deco":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, border, rect, width=2)
        b = min(10, rect.w // 4, rect.h // 4)
        for (cx, cy, dx, dy) in (
            (rect.left + 4, rect.top + 4, 1, 1), (rect.right - 4, rect.top + 4, -1, 1),
            (rect.left + 4, rect.bottom - 4, 1, -1), (rect.right - 4, rect.bottom - 4, -1, -1),
        ):
            pygame.draw.line(surface, border, (cx, cy), (cx + dx * b, cy), 2)
            pygame.draw.line(surface, border, (cx, cy), (cx, cy + dy * b), 2)
        if not filled and not label:
            _draw_diamond(surface, theme["gold_dark"], rect.centerx, rect.centery, 6, width=1)

    elif style == "blueprint":
        pygame.draw.rect(surface, bg, rect)
        _draw_dashed_rect(surface, border, rect, dash_len=8, gap_len=5, width=2)
        if not filled and not label:
            cx, cy = rect.center
            c_col = border if highlighted else theme["draft_faint"]
            pygame.draw.line(surface, c_col, (cx - 8, cy), (cx + 8, cy), 1)
            pygame.draw.line(surface, c_col, (cx, cy - 8), (cx, cy + 8), 1)
            pygame.draw.circle(surface, c_col, (cx, cy), 4, width=1)

    elif style == "karateka":
        pygame.draw.rect(surface, bg, rect)
        pygame.draw.rect(surface, border, rect, width=2)
        pygame.draw.rect(surface, theme["vermilion"], rect.inflate(-6, -6), width=1)
        if not filled and not label:
            _draw_diamond(surface, theme["vermilion"], rect.centerx, rect.centery, 7, width=1)

    elif style == "retro_crt":
        pygame.draw.rect(surface, bg, rect)
        _draw_dashed_rect(surface, border, rect, dash_len=7, gap_len=5, width=2)
        b = min(10, rect.w // 4, rect.h // 4)
        for (cx, cy, dx, dy) in (
            (rect.left, rect.top, 1, 1), (rect.right, rect.top, -1, 1),
            (rect.left, rect.bottom, 1, -1), (rect.right, rect.bottom, -1, -1),
        ):
            pygame.draw.line(surface, border, (cx, cy), (cx + dx * b, cy), 2)
            pygame.draw.line(surface, border, (cx, cy), (cx, cy + dy * b), 2)
        if not filled and not label:
            cx, cy = rect.center
            pygame.draw.circle(surface, border, (cx, cy), 6, width=1)
            pygame.draw.line(surface, border, (cx - 10, cy), (cx + 10, cy), 1)
            pygame.draw.line(surface, border, (cx, cy - 10), (cx, cy + 10), 1)

    else:
        pygame.draw.rect(surface, bg, rect, border_radius=8)
        pygame.draw.rect(surface, border, rect, width=3 if highlighted else 2, border_radius=8)

    if label and font is not None:
        surf = font.render(str(label), True, theme["text_muted"] if not filled else theme["text_primary"])
        surface.blit(surf, surf.get_rect(center=rect.center))


def draw_themed_button(surface, theme, rect, label, font, hovered=False):
    """Draws a compact themed button (e.g. Replay Audio, Hint, Theme Toggle)."""
    state = "active" if hovered else "normal"
    draw_themed_block(surface, theme, rect, label=label, font=font, state=state)


# -------------------------------------------------------------
# STANDALONE PREVIEW HARNESS
# Run: python3 classroom_themes.py [classic|art_deco|blueprint|karateka|retro_crt]
# -------------------------------------------------------------
if __name__ == "__main__":
    pygame.init()
    W, H, HUD_H = 900, 650, 50
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Classroom Themes — [1] Classic  [2] Art Deco  [3] Blueprint  [4] Karateka  [5] Retro CRT")
    clock = pygame.time.Clock()

    font_lg = pygame.font.SysFont("arial", 30, bold=True)
    font_md = pygame.font.SysFont("arial", 22, bold=True)
    font_sm = pygame.font.SysFont("arial", 16, bold=True)

    order = ["classic", "art_deco", "blueprint", "karateka", "retro_crt"]
    arg = sys.argv[1] if len(sys.argv) > 1 else "karateka"
    current_key = _THEME_ALIAS.get(arg, "karateka")

    theme = CLASSROOM_THEMES[current_key]
    backdrop = build_classroom_backdrop(theme, W, H, HUD_H)

    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif pygame.K_1 <= ev.key <= pygame.K_5:
                    current_key = order[ev.key - pygame.K_1]
                    theme = CLASSROOM_THEMES[current_key]
                    backdrop = build_classroom_backdrop(theme, W, H, HUD_H)

        screen.fill((16, 20, 32), (0, 0, W, HUD_H))
        hud_txt = font_sm.render(
            f"THEME: {current_key.upper()}  |  [1] Classic  [2] Art Deco  [3] Blueprint  [4] Karateka  [5] Retro CRT",
            True, (255, 224, 96),
        )
        screen.blit(hud_txt, hud_txt.get_rect(center=(W // 2, HUD_H // 2)))
        screen.blit(backdrop, (0, HUD_H))

        header_r = pygame.Rect(90, HUD_H + 28, W - 180, 64)
        draw_themed_panel(screen, theme, header_r, variant="header")
        ht = font_md.render("Compare the numbers! Push the right block into the slot.", True, theme["text_primary"])
        screen.blit(ht, ht.get_rect(center=header_r.center))

        card_r = pygame.Rect(150, HUD_H + 125, W - 300, 140)
        draw_themed_panel(screen, theme, card_r, variant="card")
        left_n = font_lg.render("42", True, theme["text_primary"])
        right_n = font_lg.render("27", True, theme["text_primary"])
        screen.blit(left_n, left_n.get_rect(center=(card_r.centerx - 130, card_r.centery)))
        screen.blit(right_n, right_n.get_rect(center=(card_r.centerx + 130, card_r.centery)))

        slot_r = pygame.Rect(0, 0, 84, 84)
        slot_r.center = card_r.center
        draw_themed_slot(screen, theme, slot_r, highlighted=True)

        labels = [("<", "normal"), (">", "active"), ("=", "correct"), ("?", "wrong")]
        for i, (lbl, st) in enumerate(labels):
            br = pygame.Rect(190 + i * 135, HUD_H + 320, 100, 76)
            draw_themed_block(screen, theme, br, label=lbl, font=font_lg, state=st)

        pill_r = pygame.Rect(270, HUD_H + 440, 360, 44)
        draw_themed_panel(screen, theme, pill_r, variant="pill")
        pt = font_sm.render("Bravo ! 42 est plus grand que 27.", True, theme["text_primary"])
        screen.blit(pt, pt.get_rect(center=pill_r.center))

        btn_r = pygame.Rect(W - 190, HUD_H + 515, 140, 42)
        draw_themed_button(screen, theme, btn_r, "Replay", font_sm, hovered=btn_r.collidepoint(pygame.mouse.get_pos()))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()