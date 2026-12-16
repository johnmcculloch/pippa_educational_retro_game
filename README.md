# Pippa's School Quest

A modular, retro-style bilingual (**English & French**) educational arcade game designed for early-elementary learners in the **MCPS (Montgomery County Public Schools) French Immersion Programme**. Players choose a hero, run and jump through forgiving 2D side-scrolling platformer worlds (or optional classic mazes), visit **French École** and **English School** classrooms to practice math and French literacy, earn combo streak multipliers, and slide down the goal flagpole to clear each stage.

---

## Features

* **Campaign & Practice Arena Modes:**
  * **Campaign Mode:** Title Screen → Main Menu with persistent **Top-10 High Score Leaderboard** → Arcade Name Entry (physical keyboard, on-screen A–Z tablet keyboard, and `PIPPA` / `MARRYO` / `GUEST` quick presets) → Hero Selection → 4 progressive levels → Victory celebration.
  * **Hero Roster (`characters.py`):** Play as **Pippa**, **Marryo**, **Capivara**, or **Danny**, with custom sprites (`assets/`) and a procedural 16×16 pixel-art fallback.
  * **Practice Arena (`PRACTICE A SCENE` / Atelier):** Infinite practice (`999` rounds) for any of the 5 classroom mini-games with an **EN / FR** language toggle and quick exit (`ESC` or `Q`) back to the main menu.
* **Forgiving 2D Platformer Overworld (`scene_platformer.py`) & Optional Maze Mode (`MazeScene`):**
  * **Mario-Style Platforming for Ages 6–7:** Tuned with coyote time, jump buffering, double jump, variable jump height, spring pads, spinning gold coins (`+10 pts`), `?` coin blocks (`+25 pts`), bumpable bricks, one-way floating platforms, stompable mushroom critters (`+50 pts`; side contact only bounces harmlessly), and a celebratory flagpole slide (`+200 pts`).
  * **No Punishing Game Overs:** Falling into a pit never wipes classroom progress—it bounces your hero safely back onto the last safe ground tile with a green puff cloud and a randomized whoopee-cushion toot sound (`SoundFX.play_fart`, with optional `assets/fart.ogg` override).
  * **Optional Top-Down Maze Overworld:** Classic maze layouts (`MAZE_A`–`MAZE_F` in `mazes.txt`) remain supported per level by setting `"overworld_type": "maze"` in `gameplay_parameters.py`.
* **Five Bilingual Classroom Mini-Games:**
  1. **Column Addition with Carryover (`scene_addition_carryover.py` — EN & FR):** Presents equations horizontally before stacking them into Tens and Units columns. Students add the units column, physically carry the `1` block overhead to the tens carryover box, and solve the tens column (with on-screen `▲ +1`, `▼ -1`, and `OK` touch/mouse buttons).
  2. **Number Comparison & Levers (`scene_compare.py` — EN & FR):** Supports two modes with full English and French spoken number words (`num_to_words_en` / `num_to_words_fr`)—`operator` mode (carry/drag `<`, `=`, `>` into the center slot) and `adjust_number` mode (step on or tap `+1`/`-1` levers to make the inequality true).
  3. **Club des 100 — French Sight Words (`scene_french_words.py` — FR):** Listen to a spoken French context sentence and carry/drag the missing high-frequency sight word from `mots_100.txt` and `french_contexts.txt` into the sentence blank.
  4. **La Fabrique des Mots — French Spelling / Dictée (`scene_french_spelling.py` — FR):** Listen to a sentence and target word, then carry/drag letter tiles into glowing slots in order—featuring confetti bursts, a **Loupe (Indice)** hint pad, and an audio replay pad.
  5. **Le Train des Phrases — French Sentence Train (`scene_french_sentence.py` — FR):** Listen to a French sentence and assemble scrambled word carriages onto the railway track in syntactic order until the locomotive chugs off screen.
  * **Combo Streak Multipliers:** Consecutive first-try classroom solutions build a streak multiplier up to **3×** (`500`–`600` base points × multiplier).
* **Kid-Friendly `CarryManager` Controls (`carry_mechanics.py`):**
  * Shared across all block-based classroom scenes to avoid fussy multi-block Sokoban pushing.
  * Supports **sticky overhead carry** (explicit pick-up, drop, and swap with a cyan hover highlight, golden carried halo, and magnetic target-slot delivery) alongside direct **mouse/touch drag-and-drop**.
  * Keeps `SPACE` free in block-carrying states to replay spoken instructions.
* **100% Procedural Visual Themes (`platformer_themes.py` & `classroom_themes.py`):**
  * Pre-baked static `.convert()` backdrops created once per scene for locked 60 FPS performance on desktop and WebAssembly.
  * **7 Platformer Themes:** `sunny`, `sunset`, `starlight`, `art_deco`, `blueprint`, `karateka`, and `retro_crt`.
  * **5 Classroom Interior Themes:** `classic`, `art_deco`, `blueprint`, `karateka`, and `retro_crt`.
* **Built-In Visual World Editor (`world_editor.py`):**
  * Full WYSIWYG platformer editor powered by the live `PlatformerScene` renderer.
  * Includes a 12-tile palette with keyboard shortcuts, Undo/Redo, grid (`G`) and jump/spring reach overlays (`J`), live theme cycling, stage width resizing (`18`–`180` columns), real-time sanity checks, instant in-editor playtesting (`F5`), and `worlds.txt` saving with automatic `.bak` backup.
* **Natural Bilingual Audio & Offline Voice Cache (`pregenerate_voices.py`):**
  * Pre-generates natural-sounding `gTTS` speech (`slow=True` for French) converted via `ffmpeg` to stereo `.ogg` files in `voice_cache/` for crisp offline playback across macOS, Linux/Raspberry Pi, and WebAssembly.
  * Falls back seamlessly to live `gTTS` downloads on desktop, browser `window.speechSynthesis` on Web, or native system speech (`say` on macOS, `espeak-ng`/`espeak` on Linux), paired with procedurally synthesized retro sound effects (`SoundFX`).
* **Cross-Platform Input & Deployment (`main.py`):**
  * Runs natively on **macOS** and **Linux / Raspberry Pi** (Edubuntu / Debian), and exports to **Web & Android Tablet** via `pygbag` (Emscripten WebAssembly).
  * Supports USB gamepads (dual analog sticks, D-Pad, hot-plugging, and macOS Y-axis inversion compensation), keyboard, mouse, and true multitouch (simultaneous Left/Right + Jump pads in the platformer; tap-and-drag in classrooms).
  * Saves Top-10 High Scores to `~/.pippa_retrogame_highscores.txt` on desktop (or `ANDROID_PRIVATE/high_scores.txt` on Android) and `window.localStorage` on Web.

---

## Campaign Progression

Configured in `gameplay_parameters.py`:

| Level | World ID & Active Theme | English School (`SCHOOL (EN)`) | French School (`ÉCOLE (FR)`) | Curriculum Tiers |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `WORLD_1` (`starlight`) | Column Addition with Carryover (`10–19` + `4–19`) | *La Fabrique des Mots* (French Spelling / Dictée) | `TIER_1`, `TIER_2` |
| **2** | `WORLD_2` (`art_deco` override) | Number Comparison (`operator` mode: `<`, `=`, `>`) | *Le Train des Phrases* (Sentence Ordering) | `TIER_1`, `TIER_2` |
| **3** | `WORLD_3` (`blueprint` override) | Number Comparison (`adjust_number` levers) | *Club des 100* (French Sight Words) | `TIER_1`, `TIER_2`, `TIER_3` |
| **4** | `WORLD_1` (`starlight`) | Column Addition with Carryover (`15–39` + `10–29`) | *Le Train des Phrases* (Sentence Ordering) | `TIER_1`–`TIER_4` |

*(Note: `WORLD_THEME_OVERRIDES` in `gameplay_parameters.py` currently overrides `WORLD_2` to `art_deco` and `WORLD_3` to `blueprint`, taking precedence over `// Theme:` headers in `worlds.txt`.)*

---

## Prerequisites & Installation

### macOS (Quick Start for Parents)

Double-click **`Play_game.command`** in Finder. It checks for Python 3 (prompting Apple Command Line Tools installation if missing), installs `pygame-ce`, `gTTS`, and `pyttsx3`, and launches the game automatically.

Or install manually in **Terminal**:

```bash
python3 --version
python3 -m pip install pygame-ce gTTS pyttsx3
```

### Linux / Raspberry Pi (Edubuntu / Ubuntu / Debian)

1. Install Python, `pip`, `ffmpeg` (for `.ogg` voice caching), and optional offline speech fallback:
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-pip ffmpeg espeak-ng libespeak1
   ```
2. Install the Python dependencies:
   ```bash
   python3 -m pip install pygame-ce gTTS pyttsx3
   ```
   *(If your distribution uses externally managed Python environments, either use a virtual environment or append `--break-system-packages`.)*

### Pre-Generating the Offline Voice Cache (Recommended for Offline / Linux / Pi / Web)

`voice_cache/` is gitignored so the repository stays lightweight. With `ffmpeg` installed and an internet connection, run:

```bash
python3 pregenerate_voices.py
```

This pre-caches all 500 French context sentences, 100 sight words, French alphabet letters, static EN/FR UI prompts, and units-column math prompts as stereo `.ogg` files in `voice_cache/`.

### Web & Android Tablet (`pygbag`)

```bash
python3 -m pip install pygbag
```

---

## Running the Game & Tools

Clone the repository and enter the project directory:

```bash
git clone https://github.com/johnmcculloch/pippa_educational_retro_game.git
cd pippa_educational_retro_game
```

* **Desktop Game:**
  ```bash
  python3 pippa_educational_retrogame.py
  ```
  *(Or run `python3 main.py`, or double-click `Play_game.command` on macOS.)*
* **Web / Tablet Build (`pygbag`):**
  ```bash
  pygbag .
  ```
  *(Uses `main.py` as the async entry point and serves locally for desktop/tablet browsers.)*
* **Visual Platform World Editor:**
  ```bash
  python3 world_editor.py
  ```
* **Standalone Scene & Theme Test Harnesses:**
  ```bash
  python3 scene_platformer.py art_deco
  python3 classroom_themes.py karateka
  python3 scene_addition_carryover.py blueprint
  python3 scene_compare.py art_deco
  python3 scene_french_words.py art_deco
  python3 scene_french_spelling.py blueprint
  python3 scene_french_sentence.py art_deco
  ```

---

## Controls

### Platformer Overworld (`scene_platformer.py`)

| Action | Keyboard | Gamepad | Mouse / Touch |
| :--- | :--- | :--- | :--- |
| **Run Left / Right** | `Arrow Keys` or `A` / `D` | Left/Right Analog Stick | On-screen `<` / `>` Touch Pads |
| **Jump / Double Jump** | `Space`, `Up`, or `W` | `A` (Button `0`) or D-Pad Up | On-screen `JUMP` Pad |
| **Enter School** | `Enter`, `Down`, `S`, or `E` | `B`/`X`/`Y`/`Start` (`1`, `2`, `3`, `7`) | Tap Schoolhouse or `ENTER` Pad |
| **Return to Menu** | `Esc` | — | — |

*(Classic Maze Mode also supports `W/A/S/D` or Arrow Keys, Analog Stick, or tap/drag steering toward a target point, with `Space`/`Enter` or Gamepad `0`/`1` to enter a school.)*

### Classroom Mini-Games

| Action | Keyboard | Gamepad | Mouse / Touch |
| :--- | :--- | :--- | :--- |
| **Move Hero** | `W, A, S, D` or Arrow Keys | Left or Right Stick | Dragging a block moves hero underneath |
| **Pick Up / Drop / Swap Block** | `Enter` or `Shift` / `Backspace` | `A` / `B` (Buttons `0`, `1`) | Tap & drag block directly to target slot |
| **Replay Spoken Prompt** | `Space` (or `Enter` when not carrying) | `A` / `Start` (in literacy scenes) | Tap audio replay button (`ESPACE`) |
| **Adjust Numbers / Levers** | `Up` / `Down` or `W` / `S` | Stick Up/Down or D-Pad | Tap `▲ +1` / `▼ -1` / `OK` buttons |
| **Confirm / Advance** | `Space` or `Enter` | `A` / `B` / `Start` (`0`, `1`, `7`) | Tap `OK` or active number box |
| **Exit Practice Mode** | `Esc` or `Q` | — | — |

### World Editor (`world_editor.py`)

| Action | Control |
| :--- | :--- |
| **Paint / Erase Tile** | `Left-Click` (drag to paint) / `Right-Click` (drag to erase) |
| **Eyedropper (Pick Tile)** | `Alt + Click` |
| **Select Tile Brush** | `1`–`0`, `-`, `=` (12 tiles: `.`, `#`, `=`, `B`, `?`, `o`, `^`, `M`, `P`, `F`, `E`, `G`) or click bottom palette |
| **Pan Camera** | `A` / `D` or `Left` / `Right` (`Shift` for fast pan), Mouse Wheel, Middle-Drag, or Scrollbar |
| **Toggle Grid / Jump Guide** | `G` (grid overlay) / `J` (1× jump, 2× jump, and spring height arcs) |
| **Undo / Redo** | `Ctrl/Cmd + Z` / `Ctrl/Cmd + Shift + Z` or `Ctrl/Cmd + Y` |
| **Live Playtest / Stop** | `F5` to playtest current stage / `Esc` to return to editor |
| **Save `worlds.txt`** | `Ctrl/Cmd + S` (creates `worlds.txt.bak` on first save) |

---

## Project Structure

```text
pippa_educational_retro_game/
├── main.py                        # Async entry point for pygbag (WebAssembly) & desktop
├── pippa_educational_retrogame.py # Core GameDirector, audio/TTS engine, menus, HUD, MazeScene
├── Play_game.command              # macOS one-click setup & launch script
├── gameplay_parameters.py         # Level progression, theme overrides, world/maze loaders
├── characters.py                  # Hero registry (Pippa, Marryo, Capivara, Danny) & sprite loader
├── carry_mechanics.py             # Shared CarryManager (overhead carry & touch drag-and-drop)
├── scene_platformer.py            # 2D side-scrolling platformer overworld with multitouch
├── scene_addition_carryover.py    # Bilingual column addition with carryover mini-game
├── scene_compare.py               # Bilingual comparison (<, =, >) & lever adjustment mini-game
├── scene_french_words.py          # Club des 100 (French sight words in context)
├── scene_french_spelling.py       # La Fabrique des Mots (French Dictée letter-tile spelling)
├── scene_french_sentence.py       # Le Train des Phrases (French syntactic sentence builder)
├── platformer_themes.py           # 7 procedural platformer themes & pre-baked sky backdrops
├── classroom_themes.py            # 5 procedural classroom interior themes & UI widgets
├── world_editor.py                # WYSIWYG platformer level editor & playtester
├── pregenerate_voices.py          # Offline gTTS + ffmpeg .ogg generator for voice_cache/
├── worlds.txt                     # ASCII stage layouts for platformer worlds
├── mazes.txt                      # ASCII stage layouts for optional top-down maze mode
├── mots_100.txt                   # 100 high-frequency French sight words across TIER_1–TIER_4
├── french_contexts.txt            # 500 contextual French sentences across TIER_1–TIER_4
├── assets/                        # Character PNGs, title_screen.png, and custom fart.ogg
└── voice_cache/                   # Pre-generated/cached TTS audio (.ogg / .mp3, gitignored)
```
