# Developer & Technical Guide

Everything technical lives here so the main [README.md](../README.md) stays welcoming for parents and kids.

---

## Campaign Progression (10 Levels)

Configured in [gameplay_parameters.py](../gameplay_parameters.py):

| Level | World ID | Title | French School (`ÉCOLE FR`) | English School (`SCHOOL EN`) | Tiers |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | `WORLD_1` | Paris Balconies | *Club des 100* (`observatory`) | Friends-of-10 Balloons (`art_deco`) | `TIER_1`, `TIER_2` |
| **2** | `WORLD_2` | Blueprint Bridges | *Le Train des Phrases* (`paris_nuit`) | Number Compare `< = >` (`retro_crt`) | `TIER_2` |
| **3** | `WORLD_3` | Observatory Domes | *La Fabrique des Mots* Dictée (`karateka`) | Gem Splitter (`blueprint`) | `TIER_2` |
| **4** | `WORLD_4` | Art Deco Skyway | *Club des 100* (`retro_crt`) | Column Addition Intro (`observatory`) | `TIER_2`, `TIER_3` |
| **5** | `WORLD_5` | Dojo Courtyards | *Liens Numériques* (`blueprint`) | Balance Levers (`paris_nuit`) | `TIER_2`, `TIER_3` |
| **6** | `WORLD_6` | Spring Bounce Park | *Le Train des Phrases* (`art_deco`) | Bond Builder (`karateka`) | `TIER_2`, `TIER_3` |
| **7** | `WORLD_7` | Cyber Circuit | *La Fabrique des Mots* Dictée (`paris_nuit`) | Carrying Addition (`blueprint`) | `TIER_2`, `TIER_3` |
| **8** | `WORLD_8` | Seine Rooftop Run | *Club des 100* (`karateka`) | Make-a-Ten Bridge (`retro_crt`) | `TIER_3` |
| **9** | `WORLD_9` | Star Chart Canyons | *Le Train des Phrases* (`observatory`) | Master Levers (`karateka`) | `TIER_3`, `TIER_4` |
| **10** | `WORLD_10` | Celestial Finale | Master Dictée (`retro_crt`) | Grand Addition (`art_deco`) | `TIER_3`, `TIER_4` |

*(Classic top-down maze mode `MAZE_A`–`MAZE_F` in `mazes.txt` remains supported per level by setting `"overworld_type": "maze"`.)*

---

## Running from Source

```bash
git clone https://github.com/johnmcculloch/pippa_educational_retro_game.git
cd pippa_educational_retro_game
python3 -m pip install pygame-ce gTTS pyttsx3
python3 pippa_educational_retrogame.py
```

Or run the async entry point (`main.py`), which powers both desktop and `pygbag` WebAssembly exports:

```bash
python3 main.py
```

**Built-in `F12` Screenshot Key (Desktop):** Press `F12` during live play to save a clean borderless `900×650` PNG into `docs/screenshots/`. Disabled automatically on Web/Emscripten.

---

## Visual Platform World Editor (`world_editor.py`)

```bash
python3 world_editor.py
```

| Action | Control |
| :--- | :--- |
| **Paint / Erase Tile** | `Left-Click` (drag) / `Right-Click` (drag) |
| **Eyedropper (Pick Tile)** | `Alt + Click` |
| **Select Tile Brush** | `1`–`0`, `-`, `=` (12 tiles: `.`, `#`, `=`, `B`, `?`, `o`, `^`, `M`, `P`, `F`, `E`, `G`) or click bottom palette |
| **Pan Camera** | `A` / `D` or `Left` / `Right` (`Shift` for fast pan), Mouse Wheel, Middle-Drag, or Scrollbar |
| **Toggle Grid / Jump Guide** | `G` (grid overlay) / `J` (1× jump, 2× jump, and spring reach arcs) |
| **Undo / Redo** | `Ctrl/Cmd + Z` / `Ctrl/Cmd + Shift + Z` or `Ctrl/Cmd + Y` |
| **Live Playtest / Stop** | `F5` to playtest current stage / `Esc` to return to editor |
| **Save `worlds.txt`** | `Ctrl/Cmd + S` (creates `worlds.txt.bak` on first save) |

---

## Offline Voice Cache (`pregenerate_voices.py`)

`voice_cache/` is gitignored so the repository stays lightweight. Natural-sounding French speech is critical for immersion learners, so `pregenerate_voices.py` pre-fetches `gTTS` audio (`slow=True` for French) and converts it via `ffmpeg` into stereo `.ogg` files for desktop, Raspberry Pi, and WebAssembly playback:

```bash
python3 pregenerate_voices.py
```

---

## Web & Android Tablet (`pygbag`)

```bash
python3 -m pip install pygbag
```

`main.py` wraps the game loop asynchronously with `asyncio.sleep(0)`, enables multitouch Left/Right + Jump pads in `PlatformerScene`, and stores Top-10 high scores in `window.localStorage` (or `ANDROID_PRIVATE/high_scores.txt` on Android, `~/.pippa_retrogame_highscores.txt` on desktop).

---

## Visual Themes

All themes are 100% procedural (`pygame.draw` primitives) with pre-baked static backdrops (`.convert()`) for locked 60 FPS on desktop and WebAssembly:

- **9 Platformer Themes (`platformer_themes.py`):** `sunny`, `sunset`, `starlight`, `art_deco`, `blueprint`, `karateka`, `retro_crt`, `paris_nuit`, `observatory`
- **7 Classroom Interior Themes (`classroom_themes.py`):** `classic`, `art_deco`, `blueprint`, `karateka`, `retro_crt`, `paris_nuit`, `observatory`

---

## Project Structure

```text
pippa_educational_retro_game/
├── main.py                        # Async entry point for pygbag (WebAssembly) & desktop
├── pippa_educational_retrogame.py # GameDirector, audio/TTS engine, menus, HUD, MazeScene, F12 capture
├── install_mac.sh                 # macOS one-step installer & Desktop .app builder
├── install_linux.sh               # Linux/Pi one-step installer & .desktop launcher builder
├── install_windows.ps1            # Experimental Windows PowerShell installer & shortcut builder
├── Play_game.command              # Legacy macOS Finder double-click launcher
├── gameplay_parameters.py         # 10-level progression, theme overrides, world/maze loaders
├── characters.py                  # Hero registry (Pippa, Marryo, Capivara, Danny) & sprite loader
├── carry_mechanics.py             # Shared CarryManager (overhead carry & touch drag-and-drop)
├── scene_platformer.py            # 2D side-scrolling platformer overworld with multitouch
├── scene_addition_carryover.py    # Bilingual column addition with carryover mini-game
├── scene_compare.py               # Bilingual comparison (<, =, >) & lever adjustment mini-game
├── scene_number_bond.py           # Bilingual number bonds (Gems, Builder, Make-10, Balloons)
├── scene_french_words.py          # Club des 100 (French sight words in context)
├── scene_french_spelling.py       # La Fabrique des Mots (French Dictée letter-tile spelling)
├── scene_french_sentence.py       # Le Train des Phrases (French syntactic sentence builder)
├── platformer_themes.py           # Procedural platformer themes & pre-baked sky backdrops
├── classroom_themes.py            # Procedural classroom interior themes & UI widgets
├── world_editor.py                # WYSIWYG platformer level editor & playtester
├── pregenerate_voices.py          # Offline gTTS + ffmpeg .ogg generator for voice_cache/
├── worlds.txt                     # ASCII stage layouts for platformer worlds
├── mazes.txt                      # ASCII stage layouts for optional top-down maze mode
├── mots_100.txt                   # 100 high-frequency French sight words (TIER_1–TIER_4)
├── french_contexts.txt            # 500 contextual French sentences (TIER_1–TIER_4)
├── assets/                        # Character PNGs, title_screen.png, and custom fart.ogg
├── docs/                          # Parent install guide, developer docs, and README screenshots
└── voice_cache/                   # Pre-generated/cached TTS audio (.ogg / .mp3, gitignored)
```

---

[← Back to Main Page](../README.md) · [Parent Install Guide](INSTALL.md)
