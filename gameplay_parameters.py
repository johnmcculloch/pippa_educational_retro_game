import os

# Optional per-world visual theme overrides (takes precedence over '// Theme:' in worlds.txt).
# Available custom themes: "paris_nuit", "blueprint", "observatory", "art_deco", "karateka", "retro_crt".
# Left empty so worlds.txt directly controls each world's theme without editor override warnings.
WORLD_THEME_OVERRIDES = {}

LEVELS = {
    1: {
        "title": "Level 1 - Paris Balconies: Sight Words & Friends-of-10 Balloons",
        "overworld_type": "platformer",
        "world_id": "WORLD_1",
        "maze_id": "MAZE_A",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 4,
        "french_theme": "observatory",
        "english_theme": "art_deco",
        "scene_type": "number_bond",
        "bond_mode": "balloon_pop",
        "bond_whole_range": (6, 10),
        "french_scene_type": "french_words",
        "tiers": ["TIER_1", "TIER_2"],
    },
    2: {
        "title": "Level 2 - Blueprint Bridges: Sentence Train & Number Compare",
        "overworld_type": "platformer",
        "world_id": "WORLD_2",
        "maze_id": "MAZE_B",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 3,
        "french_theme": "paris_nuit",
        "english_theme": "retro_crt",
        "scene_type": "compare",
        "compare_mode": "operator",
        "compare_range": (10, 39),
        "french_scene_type": "french_sentence",
        "tiers": ["TIER_2"],
    },
    3: {
        "title": "Level 3 - Observatory Domes: Dictée & Gem Splitter",
        "overworld_type": "platformer",
        "world_id": "WORLD_3",
        "maze_id": "MAZE_C",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 3,
        "french_theme": "karateka",
        "english_theme": "blueprint",
        "scene_type": "number_bond",
        "bond_mode": "gem_splitter",
        "bond_whole_range": (5, 8),
        "french_scene_type": "french_spelling",
        "tiers": ["TIER_2"],
    },
    4: {
        "title": "Level 4 - Art Deco Skyway: Sight Words & Addition Intro",
        "overworld_type": "platformer",
        "world_id": "WORLD_4",
        "maze_id": "MAZE_A",
        "challenges_per_school": 3,
        "french_challenges": 4,
        "english_challenges": 3,
        "french_theme": "retro_crt",
        "english_theme": "observatory",
        "scene_type": "addition",
        "num1_range": (10, 18),
        "num2_range": (3, 14),
        "french_scene_type": "french_words",
        "tiers": ["TIER_2", "TIER_3"],
    },
    5: {
        "title": "Level 5 - Dojo Courtyards: Liens Numériques (FR) & Balance Levers",
        "overworld_type": "platformer",
        "world_id": "WORLD_5",
        "maze_id": "MAZE_B",
        "challenges_per_school": 4,
        "french_challenges": 4,
        "english_challenges": 4,
        "french_theme": "blueprint",
        "english_theme": "paris_nuit",
        "scene_type": "compare",
        "compare_mode": "adjust_number",
        "compare_range": (15, 60),
        "french_scene_type": "number_bond",
        "bond_mode": "progressive",
        "bond_stages": ["gem_splitter", "balloon_pop"],
        "bond_whole_range": (6, 10),
        "tiers": ["TIER_2", "TIER_3"],
    },
    6: {
        "title": "Level 6 - Spring Bounce Park: Sentence Train & Bond Builder",
        "overworld_type": "platformer",
        "world_id": "WORLD_6",
        "maze_id": "MAZE_C",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 4,
        "french_theme": "art_deco",
        "english_theme": "karateka",
        "scene_type": "number_bond",
        "bond_mode": "bond_builder",
        "bond_whole_range": (6, 10),
        "french_scene_type": "french_sentence",
        "tiers": ["TIER_2", "TIER_3"],
    },
    7: {
        "title": "Level 7 - Cyber Circuit: Dictée & Carrying Addition",
        "overworld_type": "platformer",
        "world_id": "WORLD_7",
        "maze_id": "MAZE_A",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 3,
        "french_theme": "paris_nuit",
        "english_theme": "blueprint",
        "scene_type": "addition",
        "num1_range": (15, 29),
        "num2_range": (8, 24),
        "french_scene_type": "french_spelling",
        "tiers": ["TIER_2", "TIER_3"],
    },
    8: {
        "title": "Level 8 - Seine Rooftop Run: Sight Words & Make-a-Ten Bridge",
        "overworld_type": "platformer",
        "world_id": "WORLD_8",
        "maze_id": "MAZE_B",
        "challenges_per_school": 4,
        "french_challenges": 4,
        "english_challenges": 3,
        "french_theme": "karateka",
        "english_theme": "retro_crt",
        "scene_type": "number_bond",
        "bond_mode": "make_ten",
        "bond_whole_range": (7, 10),
        "french_scene_type": "french_words",
        "tiers": ["TIER_3"],
    },
    9: {
        "title": "Level 9 - Star Chart Canyons: Sentence Train & Master Levers",
        "overworld_type": "platformer",
        "world_id": "WORLD_9",
        "maze_id": "MAZE_C",
        "challenges_per_school": 3,
        "french_challenges": 3,
        "english_challenges": 4,
        "french_theme": "observatory",
        "english_theme": "karateka",
        "scene_type": "compare",
        "compare_mode": "adjust_number",
        "compare_range": (25, 95),
        "french_scene_type": "french_sentence",
        "tiers": ["TIER_3", "TIER_4"],
    },
    10: {
        "title": "Level 10 - Celestial Finale: Master Dictée & Grand Addition",
        "overworld_type": "platformer",
        "world_id": "WORLD_10",
        "maze_id": "MAZE_A",
        "challenges_per_school": 4,
        "french_challenges": 4,
        "english_challenges": 4,
        "french_theme": "retro_crt",
        "english_theme": "art_deco",
        "scene_type": "addition",
        "num1_range": (24, 56),
        "num2_range": (17, 39),
        "french_scene_type": "french_spelling",
        "tiers": ["TIER_3", "TIER_4"],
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
    current_theme = "paris_nuit"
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
                    current_theme = "paris_nuit"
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