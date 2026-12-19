# Installation Guide (For Parents & Families)

*No coding experience required!* Pick your computer below, copy and paste **one line**, and you will get a clickable **Pippa's School Quest** icon right on your Desktop.

Jump to: [macOS (Easiest)](#macos-recommended--about-2-minutes) · [Linux / Raspberry Pi](#linux--ubuntu--edubuntu--raspberry-pi) · [Windows (Experimental)](#windows-experimental) · [Updating & Uninstalling](#updating--uninstalling)

---

## macOS (Recommended — about 2 minutes)

1. Press **`Cmd + Space`** on your keyboard to open Spotlight Search.
2. Type **`Terminal`** and press **`Enter`**. *(A small text window will open — don't worry, you only need to paste one line!)*
3. Copy this exact line, paste it into Terminal, and press **`Enter`**:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_mac.sh | bash
   ```

4. Wait 1–2 minutes while it downloads the game and builds your app icon.
5. Close Terminal. Look on your **Desktop** for **`Pippa's School Quest`** (with Pippa's icon) — **double-click it to play!**

> [!NOTE]
> **First time on a Mac?** If Apple pops up a box asking to install **"Command Line Developer Tools"**, click **Install**, wait a few minutes for it to finish, then paste that same line into Terminal one more time. Because the app icon is created right on your own Mac, you won't get any scary "unidentified developer" warnings.

### macOS Quick FAQ
- **Where is the game installed?** In a folder called `PippaSchoolQuest` inside your Home folder (`~/PippaSchoolQuest`).
- **Does it work with a USB game controller?** Yes! Plug in most USB controllers (like a Logitech F310) before or during play.
- **No sound / French voice sounds robotic?** Make sure you have an internet connection the first time a French sentence plays—after it downloads once, it is cached automatically for offline replay.
- **Where are high scores saved?** Safely outside the game folder in `~/.pippa_retrogame_highscores.txt`, so updating the game never erases them.
- **Something went wrong launching?** Check `/tmp/pippa_school_quest.log` or send it to John.

---

## Linux / Ubuntu / Edubuntu / Raspberry Pi

1. Open **Terminal** (press **`Ctrl + Alt + T`** on most Linux desktops).
2. Paste this single line and press **`Enter`**:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_linux.sh | bash
   ```

   *(If prompted for your password, that's only so `apt` can install Python, `ffmpeg`, and speech tools if they aren't installed yet.)*
3. When it finishes, look for **Pippa's School Quest** on your **Desktop** or in your **Applications → Education / Games** menu!

> [!TIP]
> **Offline / Raspberry Pi Tip:** If your kid's computer or Pi won't always be online, pre-download all natural French & English voices once while connected to Wi-Fi:
> ```bash
> cd ~/PippaSchoolQuest && .venv/bin/python3 pregenerate_voices.py
> ```
> After that, every word and sentence plays offline in crisp, natural French!

---

## Windows (Experimental)

> [!WARNING]
> **Disclaimer:** This game is built and tested on **macOS** and **Linux / Raspberry Pi**. Windows support is **experimental** — it *should* work, though font sizes, audio voices, or game controllers may occasionally behave quirksily.
>
> *(Psst… if Windows ever frustrates you, remember that **Linux** — like [Ubuntu](https://ubuntu.com/), [Linux Mint](https://linuxmint.com/), or school-friendly [Edubuntu](https://www.edubuntu.org/) — is completely free, fast, ad-free, and genuinely doable even on an older laptop! No expensive new hardware required. 😄)*

If you'd like to try it on Windows:

1. Open the **Microsoft Store**, search for **Python 3.12**, and click **Get / Install** (free).
2. Press the **Windows key**, type **`PowerShell`**, and press **`Enter`**.
3. Copy and paste this line into PowerShell and press **`Enter`**:

   ```powershell
   irm https://raw.githubusercontent.com/johnmcculloch/pippa_educational_retro_game/main/install_windows.ps1 | iex
   ```

4. Look on your **Desktop** for the **`Pippa's School Quest`** shortcut and double-click it to play!

---

## Updating & Uninstalling

### Updating to the latest version
Just re-run the exact same copy-paste command for your computer above. Your **Top-10 High Score Leaderboard** is saved separately and will **not** be erased.

### Uninstalling completely
- **macOS:** Drag `Pippa's School Quest` on your Desktop to the Trash, and delete the `PippaSchoolQuest` folder in your Home folder.
- **Linux:** Delete `~/PippaSchoolQuest`, `~/Desktop/PippasSchoolQuest.desktop`, and `~/.local/share/applications/pippas-school-quest.desktop`.
- **Windows:** Delete the `Pippa's School Quest` shortcut on your Desktop and the `PippaSchoolQuest` folder inside your user folder (`C:\Users\<YourName>\PippaSchoolQuest`).

*(Optional: delete `~/.pippa_retrogame_highscores.txt` if you also want to reset the high score board.)*

---

[← Back to Main Page](../README.md) · [Developer & Technical Guide](DEVELOPER.md)
