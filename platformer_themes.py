import math
import pygame

# -------------------------------------------------------------
# PROCEDURAL THEME REGISTRY
# -------------------------------------------------------------
THEMES = {
    "sunny": {
        "style": "classic",
        "sky_top": (86, 178, 255),
        "sky_bot": (175, 226, 255),
        "hill_far": (104, 194, 128),
        "hill_near": (72, 168, 98),
        "ground": (158, 96, 52),
        "grass": (58, 190, 88),
        "stars": False,
    },
    "sunset": {
        "style": "classic",
        "sky_top": (122, 68, 148),
        "sky_bot": (255, 168, 108),
        "hill_far": (146, 88, 118),
        "hill_near": (108, 62, 92),
        "ground": (132, 78, 56),
        "grass": (218, 148, 52),
        "stars": False,
    },
    "starlight": {
        "style": "classic",
        "sky_top": (18, 24, 58),
        "sky_bot": (48, 58, 118),
        "hill_far": (38, 46, 92),
        "hill_near": (28, 36, 74),
        "ground": (72, 82, 116),
        "grass": (56, 189, 248),
        "stars": True,
    },
    "art_deco": {
        "style": "art_deco",
        "sky_top": (16, 26, 58),
        "sky_mid": (46, 62, 98),
        "sky_bot": (216, 154, 92),
        "sunburst_tint": (248, 214, 134, 24),
        "sunburst_ring": (244, 206, 128, 30),
        "cloud_outer": (236, 218, 178),
        "cloud_inner": (250, 238, 208),
        "cloud_trim": (196, 158, 88),
        "hill_far": (32, 76, 86),
        "hill_far_inner": (42, 94, 102),
        "hill_far_ring": (204, 176, 120),
        "hill_near": (52, 98, 90),
        "hill_near_inner": (66, 118, 106),
        "hill_near_ring": (222, 192, 132),
        "ground_body": (50, 44, 52),
        "ground_trim_hi": (238, 202, 118),
        "ground_trim_mid": (196, 148, 66),
        "ground_trim_dark": (92, 66, 32),
        "ground_line": (126, 100, 62),
        "ground_diamond": (176, 138, 72),
        "stars": False,
    },
    "blueprint": {
        "style": "blueprint",
        "sky_top": (18, 62, 116),       # Deep Prussian cyanotype (~#164882 center)
        "sky_bot": (26, 82, 144),
        "grid_minor": (32, 90, 152),
        "grid_major": (48, 116, 182),
        "draft_faint": (86, 152, 214),
        "line_cyan": (164, 224, 255),
        "line_white": (236, 248, 255),
        "tile_fill": (16, 54, 100),
        "hatch_primary": (84, 154, 218),
        "hatch_secondary": (52, 114, 176),
        "hill_far_outer": (106, 170, 226),
        "hill_far_inner": (72, 134, 194),
        "hill_near_outer": (146, 208, 252),
        "hill_near_inner": (94, 158, 216),
        "gold_hi": (255, 224, 86),
        "gold_mid": (244, 190, 38),
        "gold_dark": (162, 104, 12),
        "stars": False,
    },
}


# -------------------------------------------------------------
# INTERNAL GEOMETRY HELPERS (100% PROCEDURAL, ZERO ALLOCS)
# -------------------------------------------------------------
def _lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _semicircle_points(cx, base_y, rx, ry, segments=18):
    """Returns polygon points for an upper semicircular arch flat along base_y."""
    pts = []
    for i in range(segments + 1):
        ang = math.pi - (math.pi * i / segments)
        px = int(cx + math.cos(ang) * rx)
        py = int(base_y - math.sin(ang) * ry)
        pts.append((px, py))
    return pts


def _arc_points(cx, cy, rx, ry, start_deg, end_deg, segments=20):
    """Returns polyline points along an ellipse arc (standard screen coords: +y down)."""
    pts = []
    for i in range(segments + 1):
        deg = start_deg + (end_deg - start_deg) * (i / max(1, segments))
        rad = math.radians(deg)
        pts.append((int(cx + math.cos(rad) * rx), int(cy + math.sin(rad) * ry)))
    return pts


def _draw_dashed_polyline(surface, color, pts, width=1, step=2):
    """Draws alternating segments of a dense polyline to produce crisp dashed curves."""
    n = len(pts)
    for i in range(0, n - 1, step):
        pygame.draw.line(surface, color, pts[i], pts[i + 1], width)


def _draw_dashed_line(surface, color, p1, p2, dash_len=7, gap_len=5, width=1):
    """Draws a straight dashed drafting line between p1 and p2 with zero allocations."""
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
        sx = int(x1 + ux * pos)
        sy = int(y1 + uy * pos)
        ex = int(x1 + ux * end)
        ey = int(y1 + uy * end)
        pygame.draw.line(surface, color, (sx, sy), (ex, ey), width)
        pos += stride


def _octagon_points(cx, cy, half_w, half_h, cut_x, cut_y):
    """Returns 8 vertices of a chamfered Art Deco octagon centered at (cx, cy)."""
    hw = max(2, int(half_w))
    hh = max(4, int(half_h))
    cx_cut = max(1, min(hw - 1, int(cut_x)))
    cy_cut = max(1, min(hh - 1, int(cut_y)))
    return [
        (cx - hw + cx_cut, cy - hh),
        (cx + hw - cx_cut, cy - hh),
        (cx + hw, cy - hh + cy_cut),
        (cx + hw, cy + hh - cy_cut),
        (cx + hw - cx_cut, cy + hh),
        (cx - hw + cx_cut, cy + hh),
        (cx - hw, cy + hh - cy_cut),
        (cx - hw, cy - hh + cy_cut),
    ]


def _draw_clipped_hatch(surface, rect, color, step=10, forward=True, width=1):
    """Draws 45-degree diagonal hatching lines clipped strictly inside rect."""
    x0, y0, w, h = rect.x, rect.y, rect.w, rect.h
    if w <= 2 or h <= 2:
        return
    if forward:
        # Lines of form (x - x0) + (y - y0) = s  (up-right / down-left '/')
        for s in range(step, w + h, step):
            lx1 = max(0, s - h)
            ly1 = s - lx1
            lx2 = min(w, s)
            ly2 = s - lx2
            pygame.draw.line(surface, color, (x0 + lx1, y0 + ly1), (x0 + lx2, y0 + ly2), width)
    else:
        # Lines of form (x - x0) - (y - y0) = d  (down-right '\')
        for d in range(-h + step, w, step):
            lx1 = max(0, d)
            ly1 = lx1 - d
            lx2 = min(w, h + d)
            ly2 = lx2 - d
            pygame.draw.line(surface, color, (x0 + lx1, y0 + ly1), (x0 + lx2, y0 + ly2), width)


# -------------------------------------------------------------
# 1. CACHED STATIC BACKDROP (BUILT ONCE IN __init__)
# -------------------------------------------------------------
def build_backdrop_surface(theme, width, height, hud_height):
    """
    Pre-renders static full-screen sky elements ONCE onto an opaque Surface
    (using .convert() when display is active) for fast Emscripten/Web blits.
    """
    play_h = max(1, height - hud_height)
    backdrop = pygame.Surface((width, play_h))
    style = theme.get("style", "classic")

    if style == "art_deco":
        top_c = theme["sky_top"]
        mid_c = theme["sky_mid"]
        bot_c = theme["sky_bot"]
        bands = 32
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            if t < 0.56:
                col = _lerp_color(top_c, mid_c, t / 0.56)
            else:
                col = _lerp_color(mid_c, bot_c, (t - 0.56) / 0.44)
            pygame.draw.rect(backdrop, col, (0, i * band_h, width, band_h))

        # One-time SRCALPHA layer for subtle low-contrast sunburst rays & halo rings
        ray_layer = pygame.Surface((width, play_h), pygame.SRCALPHA)
        origin_x = width // 2
        origin_y = play_h - 32
        radius = int(math.hypot(width, play_h)) + 40
        ray_count = 16
        ray_col = theme["sunburst_tint"]

        for i in range(ray_count):
            ang_center = math.pi + (i + 0.5) * (math.pi / ray_count)
            half_spread = (math.pi / ray_count) * (0.28 if i % 2 == 0 else 0.16)
            a1 = ang_center - half_spread
            a2 = ang_center + half_spread
            pts = [
                (origin_x, origin_y),
                (int(origin_x + math.cos(a1) * radius), int(origin_y + math.sin(a1) * radius)),
                (int(origin_x + math.cos(a2) * radius), int(origin_y + math.sin(a2) * radius)),
            ]
            pygame.draw.polygon(ray_layer, ray_col, pts)

        ring_col = theme["sunburst_ring"]
        for r_rad in (110, 175, 250, 340):
            arc_pts = _semicircle_points(origin_x, origin_y, r_rad, int(r_rad * 0.78), segments=32)
            pygame.draw.lines(ray_layer, ring_col, False, arc_pts, 2)

        pygame.draw.line(ray_layer, (232, 192, 108, 42), (0, 3), (width, 3), 1)
        backdrop.blit(ray_layer, (0, 0))

    elif style == "blueprint":
        # Subtle cyanotype Prussian blue paper wash (~#164882)
        top_c = theme["sky_top"]
        bot_c = theme["sky_bot"]
        bands = 16
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            col = _lerp_color(top_c, bot_c, t)
            pygame.draw.rect(backdrop, col, (0, i * band_h, width, band_h))

        minor_c = theme["grid_minor"]
        major_c = theme["grid_major"]
        draft_c = theme["draft_faint"]

        # Fine 25px minor drafting grid
        for gx in range(0, width, 25):
            pygame.draw.line(backdrop, minor_c, (gx, 0), (gx, play_h), 1)
        for gy in range(0, play_h, 25):
            pygame.draw.line(backdrop, minor_c, (0, gy), (width, gy), 1)

        # Slightly brighter 100px major drafting grid + subtle intersection ticks
        for gx in range(0, width, 100):
            pygame.draw.line(backdrop, major_c, (gx, 0), (gx, play_h), 1)
        for gy in range(0, play_h, 100):
            pygame.draw.line(backdrop, major_c, (0, gy), (width, gy), 1)

        for gx in range(100, width, 100):
            for gy in range(100, play_h, 100):
                pygame.draw.line(backdrop, draft_c, (gx - 4, gy), (gx + 4, gy), 1)
                pygame.draw.line(backdrop, draft_c, (gx, gy - 4), (gx, gy + 4), 1)

        # Subtle top-left corner protractor / technical drafting arc motif
        px, py = 18, 18
        pygame.draw.circle(backdrop, draft_c, (px, py), 5, width=1)
        pygame.draw.line(backdrop, draft_c, (px - 8, py), (px + 158, py), 1)
        pygame.draw.line(backdrop, draft_c, (px, py - 8), (px, py + 158), 1)

        for rad_r, dashed in ((64, True), (104, False), (144, False)):
            arc_pts = _arc_points(px, py, rad_r, rad_r, 0, 90, segments=28)
            if dashed:
                _draw_dashed_polyline(backdrop, major_c, arc_pts, width=1, step=2)
            else:
                pygame.draw.lines(backdrop, draft_c if rad_r == 144 else major_c, False, arc_pts, 1)

        # Radial protractor angle ticks (every 15 degrees, emphasized at 30/45/60)
        for deg in range(15, 90, 15):
            rad = math.radians(deg)
            is_key = (deg in (30, 45, 60))
            r_in = 104 if is_key else 128
            r_out = 148 if is_key else 144
            x1 = int(px + math.cos(rad) * r_in)
            y1 = int(py + math.sin(rad) * r_in)
            x2 = int(px + math.cos(rad) * r_out)
            y2 = int(py + math.sin(rad) * r_out)
            pygame.draw.line(backdrop, draft_c if is_key else major_c, (x1, y1), (x2, y2), 1)

        # Subtle drafting sheet hairline border & top-right registration crosshair
        pygame.draw.rect(backdrop, major_c, (8, 8, width - 16, play_h - 16), width=1)
        rx, ry = width - 34, 34
        pygame.draw.circle(backdrop, draft_c, (rx, ry), 12, width=1)
        pygame.draw.line(backdrop, draft_c, (rx - 18, ry), (rx + 18, ry), 1)
        pygame.draw.line(backdrop, draft_c, (rx, ry - 18), (rx, ry + 18), 1)

    else:
        # Exact classic 16-band sky gradient
        top_c = theme["sky_top"]
        bot_c = theme["sky_bot"]
        bands = 16
        band_h = play_h // bands + 1
        for i in range(bands):
            t = i / max(1, bands - 1)
            col = _lerp_color(top_c, bot_c, t)
            pygame.draw.rect(backdrop, col, (0, i * band_h, width, band_h))

    if pygame.display.get_surface() is not None:
        backdrop = backdrop.convert()
    return backdrop


# -------------------------------------------------------------
# 2. BACKGROUND + PARALLAX LAYERS (PER-FRAME, NO ALLOCS)
# -------------------------------------------------------------
def draw_background(
    surface,
    theme,
    backdrop,
    camera_x,
    world_width,
    clouds,
    stars,
    tick,
    width,
    height,
    hud_height,
):
    surface.blit(backdrop, (0, hud_height))
    style = theme.get("style", "classic")

    if style == "art_deco":
        _draw_bg_art_deco(surface, theme, camera_x, world_width, clouds, width, height)
        return
    if style == "blueprint":
        _draw_bg_blueprint(surface, theme, camera_x, world_width, clouds, width, height)
        return

    # Classic background (twinkling stars, puffy clouds, soft ellipse hills)
    if theme.get("stars"):
        for idx, (sx, sy, rad) in enumerate(stars):
            if (tick // 20 + idx) % 5 != 0:
                pygame.draw.circle(surface, (245, 248, 255), (sx, sy), rad)

    for cx, cy, cw in clouds:
        sx = int(cx - camera_x * 0.2)
        if -120 < sx < width + 120:
            cloud_col = (240, 248, 255) if not theme.get("stars") else (86, 98, 152)
            pygame.draw.ellipse(surface, cloud_col, (sx, cy, cw, 28))
            pygame.draw.ellipse(surface, cloud_col, (sx + cw * 0.22, cy - 14, cw * 0.62, 30))

    for i in range(-1, world_width // 240 + 3):
        hx = int(i * 260 - camera_x * 0.35)
        if -280 < hx < width + 280:
            pygame.draw.ellipse(surface, theme["hill_far"], (hx, height - 205, 310, 230))
            pygame.draw.ellipse(surface, theme["hill_near"], (hx + 120, height - 150, 250, 180))


def _draw_bg_art_deco(surface, theme, camera_x, world_width, clouds, width, height):
    c_out = theme["cloud_outer"]
    c_in = theme["cloud_inner"]
    c_trim = theme["cloud_trim"]

    for idx, (cx, cy, cw) in enumerate(clouds):
        sx = int(cx - camera_x * 0.2)
        if -160 < sx < width + 160:
            base_y = int(cy + 22)
            mid_x = sx + cw // 2
            main_rx = int(cw * 0.42)
            main_ry = int(cw * 0.30)

            for side_dx, side_rx, side_ry in (
                (-int(main_rx * 0.68), int(main_rx * 0.56), int(main_ry * 0.62)),
                (int(main_rx * 0.68), int(main_rx * 0.52), int(main_ry * 0.58)),
            ):
                spts = _semicircle_points(mid_x + side_dx, base_y, side_rx, side_ry, segments=12)
                pygame.draw.polygon(surface, c_out, spts)
                pygame.draw.lines(surface, c_trim, False, spts, 1)

            outer_pts = _semicircle_points(mid_x, base_y, main_rx, main_ry, segments=14)
            inner_pts = _semicircle_points(mid_x, base_y, int(main_rx * 0.72), int(main_ry * 0.72), segments=12)
            core_pts = _semicircle_points(mid_x, base_y, int(main_rx * 0.44), int(main_ry * 0.44), segments=10)

            pygame.draw.polygon(surface, c_out, outer_pts)
            pygame.draw.lines(surface, c_trim, False, outer_pts, 2)
            pygame.draw.polygon(surface, c_in, inner_pts)
            pygame.draw.lines(surface, c_trim, False, inner_pts, 1)
            pygame.draw.polygon(surface, c_out, core_pts)

            left_x = mid_x - int(main_rx * 1.18)
            right_x = mid_x + int(main_rx * 1.16)
            pygame.draw.line(surface, c_trim, (left_x, base_y), (right_x, base_y), 2)

            trail_dir = -1 if idx % 2 == 0 else 1
            if trail_dir < 0:
                pygame.draw.line(surface, c_out, (left_x - 26, base_y - 2), (left_x - 4, base_y - 2), 2)
                pygame.draw.line(surface, c_trim, (left_x - 16, base_y + 3), (left_x + 12, base_y + 3), 1)
                pygame.draw.line(surface, c_trim, (right_x + 4, base_y - 2), (right_x + 16, base_y - 2), 1)
            else:
                pygame.draw.line(surface, c_out, (right_x + 4, base_y - 2), (right_x + 26, base_y - 2), 2)
                pygame.draw.line(surface, c_trim, (right_x - 12, base_y + 3), (right_x + 16, base_y + 3), 1)
                pygame.draw.line(surface, c_trim, (left_x - 16, base_y - 2), (left_x - 4, base_y - 2), 1)

    base_y = height
    far_col = theme["hill_far"]
    far_in = theme["hill_far_inner"]
    far_ring = theme["hill_far_ring"]
    near_col = theme["hill_near"]
    near_in = theme["hill_near_inner"]
    near_ring = theme["hill_near_ring"]

    for i in range(-1, world_width // 240 + 4):
        cx = int(i * 270 + 110 - camera_x * 0.28)
        if -260 < cx < width + 260:
            rx = 165
            ry = 158 if i % 2 == 0 else 132
            outer = _semicircle_points(cx, base_y, rx, ry, segments=20)
            mid = _semicircle_points(cx, base_y, int(rx * 0.78), int(ry * 0.78), segments=18)
            inner = _semicircle_points(cx, base_y, int(rx * 0.56), int(ry * 0.56), segments=14)
            pygame.draw.polygon(surface, far_col, outer)
            pygame.draw.lines(surface, far_ring, False, outer, 2)
            pygame.draw.polygon(surface, far_in, mid)
            pygame.draw.lines(surface, far_ring, False, mid, 1)
            pygame.draw.polygon(surface, far_col, inner)

            if i % 2 == 0:
                cy_band = base_y - int(ry * 0.42)
                chev_pts = []
                for step in range(-4, 5):
                    px = cx + step * 24
                    py = cy_band + (10 if step % 2 == 0 else 0)
                    chev_pts.append((px, py))
                pygame.draw.lines(surface, far_ring, False, chev_pts, 1)

    for i in range(-1, world_width // 220 + 4):
        cx = int(i * 250 + 210 - camera_x * 0.40)
        if -240 < cx < width + 240:
            rx = 142
            ry = 108 if i % 2 == 0 else 92
            outer = _semicircle_points(cx, base_y, rx, ry, segments=18)
            mid = _semicircle_points(cx, base_y, int(rx * 0.74), int(ry * 0.74), segments=16)
            pygame.draw.polygon(surface, near_col, outer)
            pygame.draw.lines(surface, near_ring, False, outer, 2)
            pygame.draw.polygon(surface, near_in, mid)
            pygame.draw.lines(surface, near_ring, False, mid, 1)

            if i % 2 == 1:
                cy_band = base_y - int(ry * 0.44)
                chev_pts = []
                for step in range(-3, 4):
                    px = cx + step * 22
                    py = cy_band + (8 if step % 2 == 0 else 0)
                    chev_pts.append((px, py))
                pygame.draw.lines(surface, near_ring, False, chev_pts, 1)


def _draw_bg_blueprint(surface, theme, camera_x, world_width, clouds, width, height):
    c_line = theme["line_cyan"]
    c_faint = theme["draft_faint"]

    # A. Dashed Wireframe Clouds (0.2x parallax) with light center crosshairs
    for cx, cy, cw in clouds:
        sx = int(cx - camera_x * 0.2)
        if -150 < sx < width + 150:
            base_y = int(cy + 22)
            mid_x = sx + cw // 2
            main_rx = int(cw * 0.36)
            main_ry = int(cw * 0.27)
            side_rx = int(main_rx * 0.62)
            side_ry = int(main_ry * 0.66)

            # Main dashed upper dome + flanking dashed lobes
            main_pts = _semicircle_points(mid_x, base_y, main_rx, main_ry, segments=22)
            left_pts = _semicircle_points(mid_x - int(main_rx * 0.78), base_y, side_rx, side_ry, segments=14)
            right_pts = _semicircle_points(mid_x + int(main_rx * 0.78), base_y, side_rx, side_ry, segments=14)

            _draw_dashed_polyline(surface, c_line, main_pts, width=1, step=2)
            _draw_dashed_polyline(surface, c_line, left_pts, width=1, step=2)
            _draw_dashed_polyline(surface, c_line, right_pts, width=1, step=2)

            # Dashed baseline
            left_x = mid_x - int(main_rx * 0.78) - side_rx
            right_x = mid_x + int(main_rx * 0.78) + side_rx
            _draw_dashed_line(surface, c_faint, (left_x, base_y), (right_x, base_y), dash_len=6, gap_len=5, width=1)

            # Light center drafting crosshair & center pin circle
            ch_y = base_y - int(main_ry * 0.42)
            pygame.draw.line(surface, c_faint, (mid_x - 8, ch_y), (mid_x + 8, ch_y), 1)
            pygame.draw.line(surface, c_faint, (mid_x, ch_y - 8), (mid_x, ch_y + 8), 1)
            pygame.draw.circle(surface, c_faint, (mid_x, ch_y), 3, width=1)

    # B. Transparent Wireframe Contour Hills (grid shows straight through!)
    base_y = height
    far_out = theme["hill_far_outer"]
    far_in = theme["hill_far_inner"]
    near_out = theme["hill_near_outer"]
    near_in = theme["hill_near_inner"]

    # Far nested contour arcs (0.28x parallax)
    for i in range(-1, world_width // 240 + 4):
        cx = int(i * 270 + 110 - camera_x * 0.28)
        if -260 < cx < width + 260:
            rx = 165
            ry = 162 if i % 2 == 0 else 132
            outer = _semicircle_points(cx, base_y, rx, ry, segments=26)
            mid = _semicircle_points(cx, base_y, int(rx * 0.78), int(ry * 0.78), segments=24)
            inner = _semicircle_points(cx, base_y, int(rx * 0.54), int(ry * 0.54), segments=20)
            pygame.draw.lines(surface, far_out, False, outer, 2)
            _draw_dashed_polyline(surface, far_in, mid, width=1, step=2)
            _draw_dashed_polyline(surface, far_in, inner, width=1, step=2)
            # Subtle peak centerline elevation tick
            peak_y = base_y - ry
            pygame.draw.line(surface, far_in, (cx, peak_y - 8), (cx, peak_y + 8), 1)
            pygame.draw.line(surface, far_in, (cx - 5, peak_y), (cx + 5, peak_y), 1)

    # Near nested contour arcs (0.40x parallax)
    for i in range(-1, world_width // 220 + 4):
        cx = int(i * 250 + 210 - camera_x * 0.40)
        if -240 < cx < width + 240:
            rx = 144
            ry = 112 if i % 2 == 0 else 92
            outer = _semicircle_points(cx, base_y, rx, ry, segments=24)
            inner = _semicircle_points(cx, base_y, int(rx * 0.74), int(ry * 0.74), segments=22)
            pygame.draw.lines(surface, near_out, False, outer, 2)
            _draw_dashed_polyline(surface, near_in, inner, width=1, step=2)


# -------------------------------------------------------------
# 3. SCHOOLS (ÉCOLE FR / SCHOOL EN)
# -------------------------------------------------------------
def draw_school(surface, theme, sr, lang, done, hovered_school, tick, font_tiny):
    style = theme.get("style", "classic")
    if style == "art_deco":
        _draw_school_art_deco(surface, sr, lang, done, hovered_school, tick, font_tiny)
        return
    if style == "blueprint":
        _draw_school_blueprint(surface, theme, sr, lang, done, hovered_school, tick, font_tiny)
        return

    # Classic schoolhouse
    body_col = (95, 108, 130) if done else ((37, 99, 235) if lang == "fr" else (220, 38, 72))
    roof_col = (68, 78, 98) if done else ((30, 64, 175) if lang == "fr" else (159, 18, 57))

    pygame.draw.rect(surface, body_col, sr, border_radius=8)
    pygame.draw.rect(surface, (255, 255, 255), sr, width=2, border_radius=8)

    roof_pts = [
        (sr.left - 10, sr.top + 8),
        (sr.centerx, sr.top - 26),
        (sr.right + 10, sr.top + 8),
    ]
    pygame.draw.polygon(surface, roof_col, roof_pts)
    pygame.draw.polygon(surface, (255, 255, 255), roof_pts, width=2)

    door = pygame.Rect(sr.centerx - 18, sr.bottom - 46, 36, 46)
    door_col = (40, 48, 64) if done else (255, 214, 70)
    pygame.draw.rect(surface, door_col, door, border_top_left_radius=12, border_top_right_radius=12)
    pygame.draw.rect(surface, (45, 30, 15), door, width=2, border_top_left_radius=12, border_top_right_radius=12)

    lbl = ("ÉCOLE OK" if done else "ÉCOLE FR") if lang == "fr" else ("SCHOOL OK" if done else "SCHOOL EN")
    txt = font_tiny.render(lbl, True, (255, 255, 255))
    surface.blit(txt, txt.get_rect(center=(sr.centerx, sr.top + 26)))

    if not done and hovered_school == lang:
        _draw_school_prompt(surface, sr.centerx, sr.top - 42, lang, tick, font_tiny, style="classic")


def _draw_school_art_deco(surface, sr, lang, done, hovered_school, tick, font_tiny):
    if done:
        body_col = (72, 78, 90)
        pilaster_col = (56, 62, 74)
        crown_col = (60, 66, 78)
        gold_hi = (140, 142, 150)
        gold_mid = (112, 114, 124)
        bronze = (38, 42, 50)
        plaque_bg = (46, 50, 60)
        door_col = (42, 46, 56)
        fan_col = (94, 98, 108)
        clock_face = (118, 122, 132)
        text_col = (195, 200, 210)
    else:
        body_col = (28, 76, 134) if lang == "fr" else (142, 34, 58)
        pilaster_col = (20, 56, 102) if lang == "fr" else (108, 22, 42)
        crown_col = (24, 64, 116) if lang == "fr" else (124, 28, 48)
        gold_hi = (246, 214, 126)
        gold_mid = (204, 156, 66)
        bronze = (42, 28, 18)
        plaque_bg = (18, 26, 46)
        door_col = (255, 214, 74)
        fan_col = (138, 88, 18)
        clock_face = (248, 236, 198)
        text_col = (252, 236, 182)

    step1 = pygame.Rect(sr.left + 8, sr.top - 10, sr.w - 16, 14)
    step2 = pygame.Rect(sr.left + 22, sr.top - 22, sr.w - 44, 14)
    step3 = pygame.Rect(sr.left + 36, sr.top - 32, sr.w - 72, 12)
    for st in (step1, step2, step3):
        pygame.draw.rect(surface, crown_col, st)
        pygame.draw.rect(surface, gold_hi, st, width=2)

    spire_pts = [(sr.centerx - 5, step3.top), (sr.centerx, step3.top - 11), (sr.centerx + 5, step3.top)]
    pygame.draw.polygon(surface, gold_mid, spire_pts)
    pygame.draw.polygon(surface, gold_hi, spire_pts, width=1)

    pygame.draw.rect(surface, body_col, sr)
    pygame.draw.rect(surface, bronze, sr, width=2)
    pygame.draw.rect(surface, gold_hi, sr.inflate(-4, -4), width=2)

    pil_w = 16
    left_pil = pygame.Rect(sr.left - 3, sr.top - 2, pil_w, sr.h + 2)
    right_pil = pygame.Rect(sr.right - pil_w + 3, sr.top - 2, pil_w, sr.h + 2)
    for pil in (left_pil, right_pil):
        pygame.draw.rect(surface, pilaster_col, pil)
        pygame.draw.rect(surface, gold_hi, pil, width=2)
        pygame.draw.rect(surface, gold_mid, (pil.x - 1, pil.y, pil.w + 2, 5))
        pygame.draw.rect(surface, gold_mid, (pil.x - 1, pil.bottom - 6, pil.w + 2, 6))
        pygame.draw.line(surface, gold_mid, (pil.x + 5, pil.y + 7), (pil.x + 5, pil.bottom - 8), 1)
        pygame.draw.line(surface, gold_mid, (pil.x + 10, pil.y + 7), (pil.x + 10, pil.bottom - 8), 1)

    med_cx = sr.centerx
    med_cy = sr.top - 12
    for deg in range(-150, -29, 30):
        rad = math.radians(deg)
        x1 = int(med_cx + math.cos(rad) * 11)
        y1 = int(med_cy + math.sin(rad) * 11)
        x2 = int(med_cx + math.cos(rad) * 17)
        y2 = int(med_cy + math.sin(rad) * 17)
        pygame.draw.line(surface, gold_hi, (x1, y1), (x2, y2), 2)
    pygame.draw.circle(surface, bronze, (med_cx, med_cy), 12)
    pygame.draw.circle(surface, gold_hi, (med_cx, med_cy), 11, width=2)
    pygame.draw.circle(surface, clock_face, (med_cx, med_cy), 9)
    pygame.draw.line(surface, bronze, (med_cx, med_cy), (med_cx, med_cy - 6), 2)
    pygame.draw.line(surface, bronze, (med_cx, med_cy), (med_cx + 5, med_cy - 2), 2)
    pygame.draw.circle(surface, gold_mid, (med_cx, med_cy), 2)

    plaque = pygame.Rect(sr.left + 15, sr.top + 10, sr.w - 30, 22)
    pygame.draw.rect(surface, plaque_bg, plaque)
    pygame.draw.rect(surface, gold_hi, plaque, width=2)
    lbl = ("ÉCOLE OK" if done else "ÉCOLE FR") if lang == "fr" else ("SCHOOL OK" if done else "SCHOOL EN")
    txt = font_tiny.render(lbl, True, text_col)
    surface.blit(txt, txt.get_rect(center=plaque.center))

    door_w = 40
    door_h = 50
    door_rect = pygame.Rect(sr.centerx - door_w // 2, sr.bottom - door_h, door_w, door_h)
    arch_base_y = door_rect.top + 18
    arch_rx = door_w // 2

    pygame.draw.rect(surface, bronze, (door_rect.left - 3, arch_base_y, door_w + 6, door_rect.bottom - arch_base_y))
    outer_arch = _semicircle_points(sr.centerx, arch_base_y, arch_rx + 3, arch_rx + 2, segments=14)
    pygame.draw.polygon(surface, bronze, outer_arch)

    pygame.draw.rect(surface, door_col, (door_rect.left, arch_base_y, door_w, door_rect.bottom - arch_base_y))
    inner_arch = _semicircle_points(sr.centerx, arch_base_y, arch_rx, arch_rx - 1, segments=14)
    pygame.draw.polygon(surface, door_col, inner_arch)
    pygame.draw.lines(surface, gold_hi, False, inner_arch, 2)

    pygame.draw.line(surface, fan_col, (door_rect.left + 2, arch_base_y), (door_rect.right - 2, arch_base_y), 2)
    for deg in (-150, -120, -90, -60, -30):
        rad = math.radians(deg)
        fx = int(sr.centerx + math.cos(rad) * (arch_rx - 2))
        fy = int(arch_base_y + math.sin(rad) * (arch_rx - 3))
        pygame.draw.line(surface, fan_col, (sr.centerx, arch_base_y), (fx, fy), 2)

    pygame.draw.line(surface, fan_col, (sr.centerx, arch_base_y), (sr.centerx, door_rect.bottom), 2)
    pygame.draw.line(surface, bronze, (sr.centerx - 5, arch_base_y + 12), (sr.centerx - 5, arch_base_y + 20), 2)
    pygame.draw.line(surface, bronze, (sr.centerx + 5, arch_base_y + 12), (sr.centerx + 5, arch_base_y + 20), 2)

    if not done and hovered_school == lang:
        _draw_school_prompt(surface, sr.centerx, sr.top - 56, lang, tick, font_tiny, style="art_deco")


def _draw_school_blueprint(surface, theme, sr, lang, done, hovered_school, tick, font_tiny):
    if done:
        fill_col = (18, 52, 92)
        roof_fill = (16, 48, 86)
        primary = (118, 174, 224)
        secondary = (74, 132, 188)
        door_line = (108, 162, 212)
        door_fill = (16, 46, 82)
        text_col = (158, 206, 242)
    else:
        fill_col = (18, 60, 112)
        roof_fill = (16, 54, 102)
        primary = theme["line_white"]
        secondary = theme["line_cyan"]
        door_line = theme["gold_hi"]
        door_fill = (32, 74, 118)
        text_col = theme["line_white"]

    # Subtle architectural elevation dimension extensions flanking the building
    dim_col = theme["draft_faint"]
    pygame.draw.line(surface, dim_col, (sr.left - 12, sr.top + 8), (sr.left - 12, sr.bottom), 1)
    pygame.draw.line(surface, dim_col, (sr.left - 15, sr.top + 8), (sr.left - 9, sr.top + 8), 1)
    pygame.draw.line(surface, dim_col, (sr.left - 15, sr.bottom), (sr.left - 9, sr.bottom), 1)

    # 1. Main Building Elevation Wireframe
    pygame.draw.rect(surface, fill_col, sr)
    pygame.draw.rect(surface, primary, sr, width=2)
    # Subtle cornice & foundation grade line
    pygame.draw.line(surface, secondary, (sr.left, sr.top + 36), (sr.right, sr.top + 36), 1)
    pygame.draw.line(surface, primary, (sr.left - 4, sr.bottom - 1), (sr.right + 4, sr.bottom - 1), 2)

    # 2. Pitched Gable Roof with Double-Line Eaves & Circular Gable Window
    roof_pts = [
        (sr.left - 12, sr.top + 8),
        (sr.centerx, sr.top - 30),
        (sr.right + 12, sr.top + 8),
    ]
    inner_roof = [
        (sr.left - 3, sr.top + 4),
        (sr.centerx, sr.top - 24),
        (sr.right + 3, sr.top + 4),
    ]
    pygame.draw.polygon(surface, roof_fill, roof_pts)
    pygame.draw.polygon(surface, primary, roof_pts, width=2)
    pygame.draw.polygon(surface, secondary, inner_roof, width=1)

    # Circular gable window with crisp cross mullions
    gw_cx = sr.centerx
    gw_cy = sr.top - 8
    pygame.draw.circle(surface, fill_col, (gw_cx, gw_cy), 9)
    pygame.draw.circle(surface, primary, (gw_cx, gw_cy), 9, width=2)
    pygame.draw.line(surface, secondary, (gw_cx - 8, gw_cy), (gw_cx + 8, gw_cy), 1)
    pygame.draw.line(surface, secondary, (gw_cx, gw_cy - 8), (gw_cx, gw_cy + 8), 1)

    # 3. Clean Architectural Label Plaque ("ÉCOLE FR" / "SCHOOL EN")
    plaque = pygame.Rect(sr.left + 8, sr.top + 11, sr.w - 16, 21)
    pygame.draw.rect(surface, roof_fill, plaque)
    pygame.draw.rect(surface, secondary if done else door_line, plaque, width=1)
    lbl = ("ÉCOLE OK" if done else "ÉCOLE FR") if lang == "fr" else ("SCHOOL OK" if done else "SCHOOL EN")
    txt = font_tiny.render(lbl, True, text_col)
    surface.blit(txt, txt.get_rect(center=plaque.center))

    # 4. Mullioned Side Windows (left and right of doorway)
    win_y = sr.top + 46
    win_w, win_h = 20, 28
    left_win = pygame.Rect(sr.left + 8, win_y, win_w, win_h)
    right_win = pygame.Rect(sr.right - 8 - win_w, win_y, win_w, win_h)
    for wr in (left_win, right_win):
        pygame.draw.rect(surface, roof_fill, wr)
        pygame.draw.rect(surface, primary, wr, width=2)
        # Cross mullions (4 panes)
        pygame.draw.line(surface, secondary, (wr.centerx, wr.top), (wr.centerx, wr.bottom), 1)
        pygame.draw.line(surface, secondary, (wr.left, wr.centery), (wr.right, wr.centery), 1)
        # Extended drafting window sill
        pygame.draw.line(surface, primary, (wr.left - 3, wr.bottom + 2), (wr.right + 3, wr.bottom + 2), 1)

    # 5. Arched Doorway Outline (warm gold highlight when active, dimmed wireframe when done)
    door_w = 34
    door_h = 46
    door_rect = pygame.Rect(sr.centerx - door_w // 2, sr.bottom - door_h, door_w, door_h)
    arch_rx = door_w // 2
    arch_base_y = door_rect.top + arch_rx

    pygame.draw.rect(surface, door_fill, (door_rect.left, arch_base_y, door_w, door_rect.bottom - arch_base_y))
    arch_pts = _semicircle_points(sr.centerx, arch_base_y, arch_rx, arch_rx, segments=16)
    pygame.draw.polygon(surface, door_fill, arch_pts)

    # Crisp arch & jamb outline
    pygame.draw.lines(surface, door_line, False, arch_pts, 2)
    pygame.draw.line(surface, door_line, (door_rect.left, arch_base_y), (door_rect.left, door_rect.bottom), 2)
    pygame.draw.line(surface, door_line, (door_rect.right, arch_base_y), (door_rect.right, door_rect.bottom), 2)
    # Transom line & double-door center stile
    pygame.draw.line(surface, secondary if done else door_line, (door_rect.left + 2, arch_base_y), (door_rect.right - 2, arch_base_y), 1)
    pygame.draw.line(surface, secondary if done else door_line, (sr.centerx, arch_base_y), (sr.centerx, door_rect.bottom), 1)
    # Subtle fanlight center spoke
    pygame.draw.line(surface, secondary if done else door_line, (sr.centerx, arch_base_y), (sr.centerx, door_rect.top + 2), 1)

    if not done and hovered_school == lang:
        _draw_school_prompt(surface, sr.centerx, sr.top - 48, lang, tick, font_tiny, style="blueprint")


def _draw_school_prompt(surface, cx, cy, lang, tick, font_tiny, style="classic"):
    bob = int(math.sin(tick * 0.14) * 4)
    prompt = "ENTRÉE / TAP !" if lang == "fr" else "ENTER / TAP!"
    pill = pygame.Rect(0, 0, 152, 30)
    pill.center = (cx, cy + bob)
    if style == "art_deco":
        pygame.draw.rect(surface, (16, 22, 42), pill)
        pygame.draw.rect(surface, (242, 206, 114), pill, width=2)
        pygame.draw.rect(surface, (150, 114, 48), pill.inflate(-6, -6), width=1)
        pt = font_tiny.render(prompt, True, (252, 232, 148))
    elif style == "blueprint":
        pygame.draw.rect(surface, (14, 44, 86), pill)
        pygame.draw.rect(surface, (255, 224, 86), pill, width=2)
        # Technical corner registration ticks
        for bx, by in ((pill.left - 3, pill.top), (pill.right + 3, pill.top), (pill.left - 3, pill.bottom), (pill.right + 3, pill.bottom)):
            pygame.draw.line(surface, (164, 224, 255), (bx - 2, by), (bx + 2, by), 1)
        pt = font_tiny.render(prompt, True, (255, 232, 118))
    else:
        pygame.draw.rect(surface, (20, 24, 38), pill, border_radius=10)
        pygame.draw.rect(surface, (255, 204, 0), pill, width=2, border_radius=10)
        pt = font_tiny.render(prompt, True, (255, 224, 80))
    surface.blit(pt, pt.get_rect(center=pill.center))


# -------------------------------------------------------------
# 4. GOAL FLAGPOLE
# -------------------------------------------------------------
def draw_flagpole(surface, theme, fr, flag_y, all_done):
    style = theme.get("style", "classic")
    fy = int(flag_y)

    if style == "art_deco":
        cx = fr.centerx
        pygame.draw.rect(surface, (62, 48, 34), (cx - 18, fr.bottom - 12, 36, 12))
        pygame.draw.rect(surface, (218, 178, 92), (cx - 18, fr.bottom - 12, 36, 12), width=2)
        pygame.draw.rect(surface, (86, 66, 40), (cx - 12, fr.bottom - 22, 24, 10))
        pygame.draw.rect(surface, (240, 204, 116), (cx - 12, fr.bottom - 22, 24, 10), width=2)

        pygame.draw.rect(surface, (176, 134, 58), (cx - 5, fr.top, 10, fr.height - 20))
        pygame.draw.rect(surface, (246, 222, 152), (cx - 2, fr.top, 4, fr.height - 20))
        pygame.draw.line(surface, (74, 50, 22), (cx - 5, fr.top), (cx - 5, fr.bottom - 20), 1)
        pygame.draw.line(surface, (74, 50, 22), (cx + 5, fr.top), (cx + 5, fr.bottom - 20), 1)

        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            x2 = int(cx + math.cos(rad) * 17)
            y2 = int(fr.top + math.sin(rad) * 17)
            pygame.draw.line(surface, (246, 214, 118), (cx, fr.top), (x2, y2), 2)
        finial = [(cx, fr.top - 14), (cx + 12, fr.top), (cx, fr.top + 14), (cx - 12, fr.top)]
        pygame.draw.polygon(surface, (255, 216, 64), finial)
        pygame.draw.polygon(surface, (108, 72, 20), finial, width=2)

        flag_col = (34, 176, 112) if all_done else (228, 152, 42)
        pts = [
            (cx + 5, fy),
            (cx + 46, fy + 6),
            (cx + 62, fy + 17),
            (cx + 46, fy + 28),
            (cx + 5, fy + 34),
        ]
        pygame.draw.polygon(surface, flag_col, pts)
        pygame.draw.polygon(surface, (248, 224, 148), pts, width=2)
        chev = [(cx + 16, fy + 8), (cx + 34, fy + 17), (cx + 16, fy + 26)]
        pygame.draw.lines(surface, (252, 236, 172), False, chev, 2)
        return

    if style == "blueprint":
        cx = fr.centerx
        white = theme["line_white"]
        cyan = theme["line_cyan"]
        faint = theme["draft_faint"]

        # Cross-hatched foundation footing
        foot = pygame.Rect(cx - 16, fr.bottom - 14, 32, 14)
        pygame.draw.rect(surface, theme["tile_fill"], foot)
        _draw_clipped_hatch(surface, foot, theme["hatch_primary"], step=8, forward=True, width=1)
        pygame.draw.rect(surface, white, foot, width=2)

        # Double-line wireframe elevation mast
        pygame.draw.rect(surface, theme["tile_fill"], (cx - 4, fr.top, 8, fr.height - 14))
        pygame.draw.rect(surface, white, (cx - 4, fr.top, 8, fr.height - 14), width=2)

        # Elevation height scale ticks along the left side of the mast
        pygame.draw.line(surface, faint, (cx - 13, fr.top), (cx - 13, fr.bottom - 14), 1)
        for ty in range(fr.top, fr.bottom - 12, 28):
            pygame.draw.line(surface, faint, (cx - 17, ty), (cx - 9, ty), 1)

        # Target-crosshair finial ring
        pygame.draw.circle(surface, theme["tile_fill"], (cx, fr.top), 11)
        pygame.draw.circle(surface, white, (cx, fr.top), 11, width=2)
        pygame.draw.circle(surface, theme["gold_hi"], (cx, fr.top), 5)
        pygame.draw.line(surface, cyan, (cx - 16, fr.top), (cx + 16, fr.top), 1)
        pygame.draw.line(surface, cyan, (cx, fr.top - 16), (cx, fr.top + 16), 1)

        # Technical elevation pennant (emerald when unlocked, gold highlight while pending)
        flag_border = (86, 240, 176) if all_done else theme["gold_hi"]
        flag_fill = (22, 92, 108) if all_done else (42, 74, 114)
        pts = [(cx + 4, fy), (cx + 58, fy + 16), (cx + 4, fy + 34)]
        pygame.draw.polygon(surface, flag_fill, pts)
        pygame.draw.polygon(surface, flag_border, pts, width=2)
        # Interior architectural drafting lines
        pygame.draw.line(surface, flag_border, (cx + 16, fy + 4), (cx + 16, fy + 30), 1)
        pygame.draw.line(surface, flag_border, (cx + 28, fy + 8), (cx + 28, fy + 26), 1)
        return

    # Classic flagpole
    pygame.draw.rect(surface, (230, 235, 245), (fr.centerx - 4, fr.top, 8, fr.height))
    pygame.draw.circle(surface, (255, 210, 40), (fr.centerx, fr.top), 11)
    flag_col = (34, 197, 94) if all_done else (255, 165, 30)
    pts = [(fr.centerx + 4, fy), (fr.centerx + 56, fy + 16), (fr.centerx + 4, fy + 34)]
    pygame.draw.polygon(surface, flag_col, pts)
    pygame.draw.polygon(surface, (255, 255, 255), pts, width=2)


# -------------------------------------------------------------
# 5. SOLID TILES (GROUND, STONE, BRICK, QUESTION)
# -------------------------------------------------------------
def draw_solid_tile(surface, theme, r, kind, used, tick, font_med):
    style = theme.get("style", "classic")
    if style == "art_deco":
        _draw_solid_art_deco(surface, theme, r, kind, used, tick, font_med)
        return
    if style == "blueprint":
        _draw_solid_blueprint(surface, theme, r, kind, used, tick, font_med)
        return

    # Classic solid tiles
    if kind == "ground":
        pygame.draw.rect(surface, theme["ground"], r)
        pygame.draw.rect(surface, theme["grass"], (r.x, r.y, r.w, 12))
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
        if used:
            pygame.draw.rect(surface, (132, 108, 86), r, border_radius=5)
            pygame.draw.rect(surface, (82, 66, 52), r, width=2, border_radius=5)
        else:
            glow = 200 + int(math.sin(tick * 0.12) * 35)
            pygame.draw.rect(surface, (255, glow, 30), r, border_radius=5)
            pygame.draw.rect(surface, (180, 110, 10), r, width=3, border_radius=5)
            q = font_med.render("?", True, (110, 55, 0))
            surface.blit(q, q.get_rect(center=r.center))


def _draw_solid_art_deco(surface, theme, r, kind, used, tick, font_med):
    if kind == "ground":
        pygame.draw.rect(surface, theme["ground_body"], r)
        pygame.draw.rect(surface, theme["ground_trim_hi"], (r.x, r.y, r.w, 4))
        pygame.draw.rect(surface, theme["ground_trim_mid"], (r.x, r.y + 4, r.w, 6))
        pygame.draw.rect(surface, theme["ground_trim_dark"], (r.x, r.y + 10, r.w, 3))

        body_top = r.y + 14
        body_cy = (body_top + r.bottom) // 2
        line_c = theme["ground_line"]
        dia_c = theme["ground_diamond"]

        d_outer = [
            (r.centerx, body_top + 3),
            (r.right - 6, body_cy),
            (r.centerx, r.bottom - 4),
            (r.left + 6, body_cy),
        ]
        pygame.draw.polygon(surface, line_c, d_outer, width=1)

        d_inner = [
            (r.centerx, body_cy - 6),
            (r.centerx + 8, body_cy),
            (r.centerx, body_cy + 6),
            (r.centerx - 8, body_cy),
        ]
        pygame.draw.polygon(surface, dia_c, d_inner, width=1)

        pygame.draw.lines(surface, line_c, False, [(r.left + 1, body_top + 6), (r.left + 8, body_cy), (r.left + 1, r.bottom - 6)], 1)
        pygame.draw.lines(surface, line_c, False, [(r.right - 2, body_top + 6), (r.right - 9, body_cy), (r.right - 2, r.bottom - 6)], 1)

        pygame.draw.rect(surface, (28, 22, 26), r, width=1)

    elif kind == "stone":
        pygame.draw.rect(surface, (66, 66, 78), r)
        pygame.draw.rect(surface, (34, 30, 38), r, width=2)
        pygame.draw.rect(surface, (206, 168, 92), r.inflate(-4, -4), width=2)
        pygame.draw.rect(surface, (132, 106, 58), r.inflate(-12, -12), width=1)
        pygame.draw.line(surface, (164, 132, 72), (r.centerx, r.top + 8), (r.centerx, r.bottom - 8), 2)

    elif kind == "brick":
        pygame.draw.rect(surface, (128, 66, 52), r)
        pygame.draw.rect(surface, (58, 28, 22), r, width=2)
        pygame.draw.rect(surface, (212, 168, 86), r.inflate(-4, -4), width=2)
        pygame.draw.rect(surface, (160, 114, 54), r.inflate(-10, -10), width=1)
        pygame.draw.line(surface, (198, 152, 74), (r.left + 6, r.centery), (r.right - 6, r.centery), 2)
        clasp = [
            (r.centerx, r.centery - 7),
            (r.centerx + 7, r.centery),
            (r.centerx, r.centery + 7),
            (r.centerx - 7, r.centery),
        ]
        pygame.draw.polygon(surface, (238, 198, 108), clasp)
        pygame.draw.polygon(surface, (76, 44, 20), clasp, width=1)

    elif kind == "question":
        if used:
            pygame.draw.rect(surface, (86, 74, 62), r)
            pygame.draw.rect(surface, (42, 34, 28), r, width=2)
            pygame.draw.rect(surface, (132, 112, 86), r.inflate(-6, -6), width=1)
            pygame.draw.rect(surface, (110, 92, 70), r.inflate(-12, -12), width=1)
        else:
            glow = 198 + int(math.sin(tick * 0.12) * 30)
            pygame.draw.rect(surface, (238, glow, 52), r)
            pygame.draw.rect(surface, (78, 48, 14), r, width=2)
            pygame.draw.rect(surface, (255, 242, 178), r.inflate(-4, -4), width=2)
            pygame.draw.rect(surface, (162, 104, 22), r.inflate(-10, -10), width=2)
            for sx, sy in (
                (r.left + 7, r.top + 7),
                (r.right - 8, r.top + 7),
                (r.left + 7, r.bottom - 8),
                (r.right - 8, r.bottom - 8),
            ):
                pygame.draw.rect(surface, (112, 66, 14), (sx, sy, 2, 2))
            q = font_med.render("?", True, (76, 40, 8))
            surface.blit(q, q.get_rect(center=r.center))


def _draw_solid_blueprint(surface, theme, r, kind, used, tick, font_med):
    fill = theme["tile_fill"]
    white = theme["line_white"]
    cyan = theme["line_cyan"]
    faint = theme["draft_faint"]

    if kind == "ground":
        # Crisp white-outlined foundation block filled with 45° diagonal cross-hatching
        pygame.draw.rect(surface, fill, r)
        hatch_area = pygame.Rect(r.x + 1, r.y + 8, r.w - 2, r.h - 9)
        _draw_clipped_hatch(surface, hatch_area, theme["hatch_secondary"], step=10, forward=False, width=1)
        _draw_clipped_hatch(surface, hatch_area, theme["hatch_primary"], step=10, forward=True, width=1)

        # Double-line grade top edge
        pygame.draw.rect(surface, (22, 68, 122), (r.x, r.y, r.w, 8))
        pygame.draw.line(surface, white, (r.left, r.top), (r.right - 1, r.top), 2)
        pygame.draw.line(surface, white, (r.left, r.top + 7), (r.right - 1, r.top + 7), 2)
        for tx in range(r.left + 8, r.right, 12):
            pygame.draw.line(surface, cyan, (tx, r.top + 2), (tx - 3, r.top + 6), 1)

        # Crisp outer foundation outline
        pygame.draw.rect(surface, white, r, width=1)

    elif kind == "stone":
        # Structural concrete/steel section block with diagonal X-bracing
        pygame.draw.rect(surface, fill, r)
        inner = r.inflate(-10, -10)
        pygame.draw.line(surface, faint, inner.topleft, inner.bottomright, 1)
        pygame.draw.line(surface, faint, inner.topright, inner.bottomleft, 1)
        pygame.draw.rect(surface, cyan, inner, width=1)
        pygame.draw.rect(surface, white, r, width=2)

    elif kind == "brick":
        # Clean architectural masonry course elevation wireframe
        pygame.draw.rect(surface, fill, r)
        pygame.draw.line(surface, cyan, (r.left, r.centery), (r.right - 1, r.centery), 1)
        pygame.draw.line(surface, cyan, (r.centerx, r.top), (r.centerx, r.centery), 1)
        pygame.draw.line(surface, cyan, (r.left + 12, r.centery), (r.left + 12, r.bottom - 1), 1)
        pygame.draw.line(surface, cyan, (r.right - 12, r.centery), (r.right - 12, r.bottom - 1), 1)
        # Subtle drafting section ticks in upper-left & lower-right bricks
        pygame.draw.line(surface, faint, (r.left + 6, r.top + 14), (r.left + 12, r.top + 8), 1)
        pygame.draw.line(surface, faint, (r.centerx + 8, r.centery + 14), (r.centerx + 14, r.centery + 8), 1)
        pygame.draw.rect(surface, white, r, width=2)

    elif kind == "question":
        if used:
            pygame.draw.rect(surface, (16, 48, 88), r)
            pygame.draw.line(surface, faint, (r.left + 6, r.top + 6), (r.right - 6, r.bottom - 6), 1)
            pygame.draw.line(surface, faint, (r.right - 6, r.top + 6), (r.left + 6, r.bottom - 6), 1)
            pygame.draw.rect(surface, faint, r, width=2)
        else:
            # Warm gold reserved for interactive highlight!
            glow = 202 + int(math.sin(tick * 0.12) * 32)
            gold_border = (255, glow, 68)
            pygame.draw.rect(surface, (28, 72, 118), r)
            pygame.draw.rect(surface, gold_border, r, width=3)
            pygame.draw.rect(surface, (255, 240, 152), r.inflate(-8, -8), width=1)
            # Corner drafting pin rivets
            for sx, sy in (
                (r.left + 5, r.top + 5),
                (r.right - 6, r.top + 5),
                (r.left + 5, r.bottom - 6),
                (r.right - 6, r.bottom - 6),
            ):
                pygame.draw.rect(surface, gold_border, (sx, sy, 2, 2))
            q = font_med.render("?", True, gold_border)
            surface.blit(q, q.get_rect(center=r.center))


# -------------------------------------------------------------
# 6. ONE-WAY FLOATING PLATFORMS (WITH EDGE-ROLE END-CAPS)
# -------------------------------------------------------------
def draw_oneway_platform(surface, theme, pr, edge_role="single"):
    style = theme.get("style", "classic")
    if style == "art_deco":
        _draw_oneway_art_deco(surface, pr, edge_role)
        return
    if style == "blueprint":
        _draw_oneway_blueprint(surface, theme, pr, edge_role)
        return

    # Classic floating platform
    pygame.draw.rect(surface, (218, 152, 68), pr, border_radius=6)
    pygame.draw.rect(surface, (255, 224, 140), (pr.x + 2, pr.y + 2, pr.w - 4, 4), border_radius=3)
    pygame.draw.rect(surface, (120, 74, 28), pr, width=2, border_radius=6)


def _draw_oneway_art_deco(surface, pr, edge_role):
    gold_hi = (248, 218, 134)
    brass = (196, 146, 58)
    bronze = (68, 46, 22)
    dark = (34, 24, 16)

    pygame.draw.rect(surface, brass, pr)
    pygame.draw.rect(surface, gold_hi, (pr.x, pr.y, pr.w, 4))
    pygame.draw.rect(surface, bronze, (pr.x, pr.bottom - 4, pr.w, 4))
    pygame.draw.line(surface, dark, (pr.left, pr.top), (pr.right - 1, pr.top), 1)
    pygame.draw.line(surface, dark, (pr.left, pr.bottom - 1), (pr.right - 1, pr.bottom - 1), 1)

    pygame.draw.line(surface, (242, 204, 112), (pr.left + 4, pr.y + 6), (pr.right - 5, pr.y + 6), 1)
    if edge_role == "mid":
        cx = pr.centerx
        cy = pr.y + 7
        pygame.draw.polygon(surface, bronze, [(cx, cy - 3), (cx + 4, cy), (cx, cy + 3), (cx - 4, cy)])

    if edge_role in ("left", "single"):
        pygame.draw.line(surface, dark, (pr.left, pr.top), (pr.left, pr.bottom - 1), 2)
        pygame.draw.line(surface, gold_hi, (pr.left + 2, pr.top + 2), (pr.left + 2, pr.bottom - 3), 2)
        s1 = pygame.Rect(pr.left + 2, pr.bottom, 18, 5)
        s2 = pygame.Rect(pr.left + 6, pr.bottom + 5, 10, 5)
        pygame.draw.rect(surface, bronze, s1)
        pygame.draw.rect(surface, gold_hi, s1, width=1)
        pygame.draw.rect(surface, dark, s2)
        pygame.draw.rect(surface, brass, s2, width=1)

    if edge_role in ("right", "single"):
        pygame.draw.line(surface, dark, (pr.right - 1, pr.top), (pr.right - 1, pr.bottom - 1), 2)
        pygame.draw.line(surface, gold_hi, (pr.right - 3, pr.top + 2), (pr.right - 3, pr.bottom - 3), 2)
        s1 = pygame.Rect(pr.right - 20, pr.bottom, 18, 5)
        s2 = pygame.Rect(pr.right - 16, pr.bottom + 5, 10, 5)
        pygame.draw.rect(surface, bronze, s1)
        pygame.draw.rect(surface, gold_hi, s1, width=1)
        pygame.draw.rect(surface, dark, s2)
        pygame.draw.rect(surface, brass, s2, width=1)


def _draw_oneway_blueprint(surface, theme, pr, edge_role):
    # Wireframe diagonal Warren truss inside parallel white rails + technical dimension ticks below
    white = theme["line_white"]
    cyan = theme["line_cyan"]
    faint = theme["draft_faint"]

    # Subtle recessed interior so truss reads sharply over parallax contour arcs
    pygame.draw.rect(surface, theme["tile_fill"], pr)

    # Parallel top & bottom truss rails
    pygame.draw.line(surface, white, (pr.left, pr.top), (pr.right - 1, pr.top), 2)
    pygame.draw.line(surface, white, (pr.left, pr.bottom - 1), (pr.right - 1, pr.bottom - 1), 2)

    # Diagonal zig-zag bracing (4 bays per 50px tile)
    bays = 4
    pts = []
    for i in range(bays + 1):
        bx = pr.left + int(pr.w * i / bays)
        by = (pr.bottom - 2) if (i % 2 == 0) else (pr.top + 1)
        pts.append((bx, by))
    pygame.draw.lines(surface, cyan, False, pts, 1)

    # Vertical bay stiffener at midpoint
    pygame.draw.line(surface, faint, (pr.centerx, pr.top + 1), (pr.centerx, pr.bottom - 2), 1)

    # End-cap vertical struts & faint architectural dimension line underneath
    dim_y = pr.bottom + 7
    pygame.draw.line(surface, faint, (pr.left, dim_y), (pr.right - 1, dim_y), 1)

    if edge_role in ("left", "single"):
        pygame.draw.line(surface, white, (pr.left, pr.top), (pr.left, pr.bottom - 1), 2)
        # Left extension witness line & 45-degree architectural dimension tick
        pygame.draw.line(surface, faint, (pr.left + 1, pr.bottom + 1), (pr.left + 1, dim_y + 4), 1)
        pygame.draw.line(surface, cyan, (pr.left - 2, dim_y + 3), (pr.left + 4, dim_y - 3), 1)

    if edge_role in ("right", "single"):
        pygame.draw.line(surface, white, (pr.right - 1, pr.top), (pr.right - 1, pr.bottom - 1), 2)
        # Right extension witness line & 45-degree architectural dimension tick
        pygame.draw.line(surface, faint, (pr.right - 2, pr.bottom + 1), (pr.right - 2, dim_y + 4), 1)
        pygame.draw.line(surface, cyan, (pr.right - 5, dim_y + 3), (pr.right + 1, dim_y - 3), 1)

    if edge_role == "mid":
        # Subtle intermediate bay tick along dimension line
        pygame.draw.line(surface, faint, (pr.centerx, dim_y - 2), (pr.centerx, dim_y + 2), 1)


# -------------------------------------------------------------
# 7. SPINNING GOLD COINS
# -------------------------------------------------------------
def draw_coin(surface, theme, cr, phase, tick):
    bob = int(math.sin(tick * 0.1 + phase) * 3)
    w_scale = max(6, int(abs(math.cos(tick * 0.08 + phase)) * 20))
    cx = cr.centerx
    cy = cr.centery + bob
    style = theme.get("style", "classic")

    if style == "art_deco":
        half_w = max(3, w_scale // 2)
        half_h = 11
        cut_x = max(1, int(half_w * 0.35))
        cut_y = 4

        outer = _octagon_points(cx, cy, half_w, half_h, cut_x, cut_y)
        pygame.draw.polygon(surface, (255, 218, 44), outer)
        pygame.draw.polygon(surface, (148, 92, 10), outer, width=2)

        if half_w >= 5:
            inner = _octagon_points(cx, cy, half_w - 2, half_h - 3, max(1, cut_x - 1), 3)
            pygame.draw.polygon(surface, (255, 246, 174), inner, width=1)
        if half_w >= 7:
            pygame.draw.line(surface, (255, 248, 196), (cx, cy - 5), (cx, cy + 5), 2)
        return

    if style == "blueprint":
        # Subtle drafting crosshair / target ring behind bright gold coin
        ring_c = theme["line_cyan"]
        pygame.draw.circle(surface, ring_c, (cx, cy), 13, width=1)
        pygame.draw.line(surface, ring_c, (cx - 16, cy), (cx - 11, cy), 1)
        pygame.draw.line(surface, ring_c, (cx + 11, cy), (cx + 16, cy), 1)
        pygame.draw.line(surface, ring_c, (cx, cy - 16), (cx, cy - 11), 1)
        pygame.draw.line(surface, ring_c, (cx, cy + 11), (cx, cy + 16), 1)

        # Bright spinning gold coin popping sharply against the Prussian blue grid
        draw_r = pygame.Rect(0, 0, w_scale, 20)
        draw_r.center = (cx, cy)
        pygame.draw.ellipse(surface, theme["gold_hi"], draw_r)
        pygame.draw.ellipse(surface, theme["gold_dark"], draw_r, width=2)
        if w_scale >= 12:
            pygame.draw.line(surface, (255, 250, 204), (cx, cy - 5), (cx, cy + 5), 2)
        return

    # Classic spinning oval coin
    draw_r = pygame.Rect(0, 0, w_scale, 22)
    draw_r.center = (cx, cy)
    pygame.draw.ellipse(surface, (255, 212, 36), draw_r)
    pygame.draw.ellipse(surface, (205, 138, 0), draw_r, width=2)