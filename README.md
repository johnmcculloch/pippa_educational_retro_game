<div align="center">

# Pippa's School Quest

**A free, joyful bilingual (English & French) retro adventure game for ages 6–8.**<br>
Built for early-elementary learners in **MCPS French Immersion** — combining forgiving Mario-style platforming with math and French reading, spelling, and sentence building.

[Screenshots](#visual-tour) · [Easy Install (Mac, Linux & Windows)](#easy-install-for-parents) · [How to Play](#how-to-play) · [Developer Guide](docs/DEVELOPER.md)

<br>

<img src="docs/screenshots/01_title_screen.png" alt="Pippa's School Quest Title Screen" width="760">

</div>

<br>

- **Made for ages 6–8 (zero frustration):** Generous jumping with double-jump, friendly bouncing critters, and **no punishing Game Overs** — falling into a pit simply bounces your hero safely back up with a silly toot sound!
- **Real bilingual learning:** Practice **column addition**, **number bonds**, **number comparisons**, **French sight words**, **Dictée (spelling)**, and **sentence building** with natural spoken French and English prompts.
- **Play your way:** Works with a **keyboard**, **mouse / trackpad**, **touchscreen**, or **USB game controller**.
- **Built for motivation:** Pick from 4 heroes, chain combo streak multipliers, chase the **Top-10 High Score Leaderboard**, or jump straight into **Practice Mode** for focused homework review.

---

## Visual Tour

### Meet the Heroes & Explore Themed 2D Worlds
Choose **Pippa**, **Marryo**, **Capivara**, or **Danny**, then run, bounce off springs, collect spinning gold coins, and visit both the **French École** and **English School** in every stage across vibrant, retro-inspired themes.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/02_hero_select.png" alt="Hero Selection Roster" width="420"><br>
      <b>Pick Your Hero</b> — 4 playable characters
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/03_platformer_paris_nuit.png" alt="2D Platformer in Paris Nuit Theme" width="420"><br>
      <b>Paris Nuit</b> — Rooftops, coins &amp; <i>ÉCOLE FR</i>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/04_platformer_art_deco.png" alt="2D Platformer in Art Deco Theme" width="420"><br>
      <b>Art Deco Skyway</b> — Golden platforms &amp; soaring jumps
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/05_platformer_blueprint.png" alt="2D Platformer in Blueprint Theme" width="420"><br>
      <b>Blueprint Bridges</b> — Double-jumps across floating decks
    </td>
  </tr>
</table>

### Bilingual Math Classrooms (English & French)
Hands-on visual math games that turn carrying, composing ten, and comparing numbers into playful physical puzzles.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/06_math_addition_carryover.png" alt="Column Addition with Carryover" width="420"><br>
      <b>Column Addition (EN &amp; FR)</b> — Carry the glowing <code>1</code> overhead
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/07_math_number_bond_balloons.png" alt="Friends-of-10 Balloons" width="420"><br>
      <b>Friends-of-10 Balloons</b> — Pop the partner that makes 10
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/08_math_number_bond_gems.png" alt="Gem Splitter in French Observatory Theme" width="420"><br>
      <b>Gem Splitter / Liens Numériques</b> — Discover number pairs in FR or EN
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/09_math_compare_operator.png" alt="Number Comparison in Retro CRT Theme" width="420"><br>
      <b>Number Compare (<code>&lt; = &gt;</code>)</b> — Carry the right symbol (or flip levers!)
    </td>
  </tr>
</table>

### French Immersion Literacy Classrooms
Listen to natural spoken French sentences, replay the audio anytime with **`Space`**, and carry or drag blocks into place.

<table>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/screenshots/12_french_sentence_train.png" alt="Le Train des Phrases French Sentence Builder" width="660"><br>
      <b>Le Train des Phrases (Sentence Train)</b> — Arrange scrambled word carriages in order until the train chugs away!
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/10_french_words_sight.png" alt="Club des 100 French Sight Words" width="420"><br>
      <b>Club des 100 (Sight Words)</b> — Pick the missing high-frequency word
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/11_french_spelling_dictee.png" alt="La Fabrique des Mots French Spelling Dictée" width="420"><br>
      <b>La Fabrique des Mots (Dictée)</b> — Build French words with hints &amp; confetti
    </td>
  </tr>
</table>

---

## Easy Install (for Parents)

**No coding experience needed!** Our one-step installer downloads the game, sets everything up automatically, and puts a clickable **Pippa's School Quest** icon right on your Desktop.

> ### [📖 Open the Step-by-Step Installation Guide (`docs/INSTALL.md`)](docs/INSTALL.md)
> Includes plain-English walkthroughs for **macOS**, **Linux / Raspberry Pi**, **Windows (experimental)**, updating, and uninstalling.

**In a hurry? Paste one line into Terminal:**

- **macOS** *(open Spotlight with `Cmd + Space`, type `Terminal`, press Enter)*:
  ```bash
  curl -fsSL https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_mac.sh | bash
  ```
- **Linux / Ubuntu / Edubuntu / Raspberry Pi** *(press `Ctrl + Alt + T`)*:
  ```bash
  curl -fsSL https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_linux.sh | bash
  ```
- **Windows (Experimental):** See the [Windows section in `docs/INSTALL.md`](docs/INSTALL.md#windows-experimental) *(plus a friendly nudge toward free, kid-friendly Linux!)*.

---

## How to Play

### The Game Loop (4 Easy Steps)
1. **Run & Jump** across the colorful 2D world — grab coins, bump `?` blocks, bounce on springs, and stomp (or hop over) little mushroom critters.
2. **Enter the French École & English School** — stand in front of either door and press **`Enter`** (or tap it).
3. **Complete the Mini-Games** — listen carefully to the spoken prompt, solve the math or French puzzle, and build your **combo multiplier** (up to **3×**!).
4. **Slide Down the Flagpole** to celebrate and advance through all **10 levels**!

> **Tip — Practice Mode (Homework Helper):** From the Main Menu, choose **Practice a Scene / Atelier** to play endless rounds of any single mini-game (with an **EN / FR** toggle). Press **`Esc`** or **`Q`** anytime to go back to the menu.

### Two Golden Rules for Kids
- **`Space`** = **Jump** (outside) · **Replay the spoken French or Math prompt** (inside classrooms!)
- **`Enter`** *(or mouse click-and-drag)* = **Enter a school door** (outside) · **Pick up, drop, or swap a block** (inside classrooms!)

### Controls Cheat Sheet

#### In the 2D Platformer World
| Action | Keyboard | USB Game Controller | Mouse / Touch |
| :--- | :--- | :--- | :--- |
| **Run Left / Right** | `Arrow Keys` or `A` / `D` | Left or Right Stick | On-screen `<` / `>` buttons |
| **Jump / Double Jump** | `Space`, `Up`, or `W` | `A` button or D-Pad Up | On-screen `JUMP` button |
| **Enter School Door** | `Enter`, `Down`, `S`, or `E` | `B` / `X` / `Y` / `Start` | Tap the schoolhouse or `ENTER` button |
| **Return to Menu** | `Esc` | — | — |

#### Inside Math & French Classrooms
| Action | Keyboard | USB Game Controller | Mouse / Touch |
| :--- | :--- | :--- | :--- |
| **Move Hero** | `Arrow Keys` or `W` `A` `S` `D` | Left or Right Stick | Dragging a block moves your hero automatically |
| **Pick Up / Drop Block** | `Enter` (or `Shift` / `Backspace`) | `A` or `B` button | **Click & drag** (or tap & drag) directly to the glowing slot! |
| **Replay Spoken Audio** | `Space` | `A` / `Start` (in literacy rooms) | Tap the **Replay / Écouter** button |
| **Adjust Numbers / Levers** | `Up` / `Down` or `W` / `S` | Stick Up/Down or D-Pad | Tap **`▲ +1`**, **`▼ -1`**, and **`OK`** buttons |
| **Confirm / Next** | `Space` or `Enter` | `A` / `B` / `Start` | Tap **`OK`** or the highlighted box |
| **Exit Practice Mode** | `Esc` or `Q` | — | — |

---

## For Developers & Tinkerers

Curious how it works under the hood, want to design new levels in the built-in **World Editor**, pre-cache offline voices, or run it on Web/Android tablets with `pygbag`?

👉 See **[`docs/DEVELOPER.md`](docs/DEVELOPER.md)** for the full 10-level campaign table, project structure, World Editor shortcuts, and offline audio tools.
