import os

# Optional per-world visual theme overrides (takes precedence over '// Theme:' in worlds.txt).
# WORLD_1 stays classic ("sunny"), WORLD_2 uses "art_deco", and WORLD_3 uses "blueprint".
# You can swap any of these to "karateka" or "retro_crt" whenever you like!
WORLD_THEME_OVERRIDES = {
    "WORLD_2": "art_deco",
    "WORLD_3": "blueprint",
}

LEVELS = {
    1: {
        "title": "Level 1 - Sunny Meadow: Addition & La Fabrique des Mots",
        "overworld_type": "platformer",   # Switch to "maze" anytime to use MazeScene!
        "world_id": "WORLD_1",
        "maze_id": "MAZE_A",
        "challenges_per_school": 3,
        "scene_type": "addition",
        "french_scene_type": "french_spelling",
        "tiers": ["TIER_1", "TIER_2"],
        "num1_range": (10, 19),
        "num2_range": (4, 19),
    },
    2: {
        "title": "Level 2 - Art Deco Skyline: Comparisons & Le Train des Phrases",
        "overworld_type": "platformer",
        "world_id": "WORLD_2",
        "maze_id": "MAZE_B",
        "challenges_per_school": 3,
        "scene_type": "compare",
        "compare_mode": "operator",
        "french_scene_type": "french_sentence",
        "tiers": ["TIER_1", "TIER_2"],
    },
    3: {
        "title": "Level 3 - Blueprint Studio: Levers & French Sight Words",
        "overworld_type": "platformer",
        "world_id": "WORLD_3",
        "maze_id": "MAZE_C",
        "challenges_per_school": 3,
        "scene_type": "compare",
        "compare_mode": "adjust_number",
        "french_scene_type": "french_words",
        "tiers": ["TIER_1", "TIER_2", "TIER_3"],
    },
    4: {
        "title": "Level 4 - Grand Finale & Le Train des Phrases",
        "overworld_type": "platformer",
        "world_id": "WORLD_1",
        "maze_id": "MAZE_A",
        "challenges_per_school": 4,
        "scene_type": "addition",
        "french_scene_type": "french_sentence",
        "tiers": ["TIER_1", "TIER_2", "TIER_3", "TIER_4"],
        "num1_range": (15, 39),
        "num2_range": (10, 29),
    },
}


def load_mazes(filepath="mazes.txt"):
    mazes = {}
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = filepath if os.path.isabs(filepath) else os.path.join(base_dir, filepath)

    if not os.path.exists(full_path):
        return mazes

    current_id = None
    current_grid = []
    try:
        with open(full_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.rstrip("\r\n")
                stripped = line.strip()
                if not stripped or stripped.startswith("//"):
                    continue
                if stripped.startswith("[") and stripped.endswith("]"):
                    if current_id and current_grid:
                        mazes[current_id] = current_grid
                    current_id = stripped[1:-1].strip()
                    current_grid = []
                else:
                    current_grid.append(line)
        if current_id and current_grid:
            mazes[current_id] = current_grid
    except Exception as e:
        print(f"Warning: Could not parse {filepath}: {e}")

    return mazes


def load_worlds(filepath="worlds.txt"):
    """Parses [WORLD_ID] side-scroller stages + optional '// Theme: <name>' header."""
    worlds = {}
    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = filepath if os.path.isabs(filepath) else os.path.join(base_dir, filepath)

    if not os.path.exists(full_path):
        return worlds

    current_id = None
    current_grid = []
    current_theme = "sunny"
    try:
        with open(full_path, "r", encoding="utf-8") as f:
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
                    if current_id and current_grid:
                        worlds[current_id] = {"layout": current_grid, "theme": current_theme}
                    current_id = stripped[1:-1].strip()
                    current_grid = []
                    current_theme = "sunny"
                else:
                    current_grid.append(line)
        if current_id and current_grid:
            worlds[current_id] = {"layout": current_grid, "theme": current_theme}
    except Exception as e:
        print(f"Warning: Could not parse {filepath}: {e}")

    for wid, override_theme in WORLD_THEME_OVERRIDES.items():
        if wid in worlds and override_theme:
            worlds[wid]["theme"] = override_theme

    return worlds