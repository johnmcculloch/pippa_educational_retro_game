#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/johnmcculloch/pippa_educational_retro_game.git"
ZIP_URL="https://github.com/johnmcculloch/pippa_educational_retro_game/archive/refs/heads/main.zip"
INSTALL_DIR="$HOME/PippaSchoolQuest"
VENV_DIR="$INSTALL_DIR/.venv"

echo "======================================================"
echo "   Pippa's School Quest — Linux One-Step Installer"
echo "======================================================"
echo ""

# ------------------------------------------------------
# [1/4] Check Python 3, venv, and helpful audio tools
# ------------------------------------------------------
echo "[1/4] Checking Python 3 and system packages..."
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c "import venv" >/dev/null 2>&1; then
    if command -v apt-get >/dev/null 2>&1; then
        echo "      Installing python3, python3-venv, ffmpeg, and espeak-ng (you may be asked for your password)..."
        sudo apt-get update
        sudo apt-get install -y python3 python3-venv python3-pip curl unzip ffmpeg espeak-ng
    else
        echo "Please install Python 3 (with venv), curl, and unzip using your distro's package manager, then re-run this script."
        exit 1
    fi
else
    if command -v apt-get >/dev/null 2>&1; then
        MISSING=()
        command -v ffmpeg >/dev/null 2>&1 || MISSING+=(ffmpeg)
        command -v espeak-ng >/dev/null 2>&1 || MISSING+=(espeak-ng)
        command -v curl >/dev/null 2>&1 || MISSING+=(curl)
        command -v unzip >/dev/null 2>&1 || MISSING+=(unzip)
        if [ "${#MISSING[@]}" -gt 0 ]; then
            echo "      Installing helpful optional tools: ${MISSING[*]}..."
            sudo apt-get update && sudo apt-get install -y "${MISSING[@]}" || true
        fi
    fi
fi

# ------------------------------------------------------
# [2/4] Download or update the game
# ------------------------------------------------------
echo "[2/4] Downloading Pippa's School Quest into $INSTALL_DIR..."
if [ -d "$INSTALL_DIR/.git" ] && command -v git >/dev/null 2>&1; then
    echo "      Existing installation found — updating..."
    git -C "$INSTALL_DIR" pull --ff-only
elif command -v git >/dev/null 2>&1; then
    if [ -d "$INSTALL_DIR" ]; then
        echo "      Existing folder found (no git) — refreshing files from GitHub..."
        TMP_ZIP="$(mktemp /tmp/pippa_quest.XXXXXX.zip)"
        TMP_EXT="$(mktemp -d /tmp/pippa_quest_ext.XXXXXX)"
        curl -fsSL "$ZIP_URL" -o "$TMP_ZIP"
        unzip -qo "$TMP_ZIP" -d "$TMP_EXT"
        cp -R "$TMP_EXT"/pippa_educational_retro_game-*/* "$INSTALL_DIR"/
        rm -rf "$TMP_ZIP" "$TMP_EXT"
    else
        git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
    fi
else
    echo "      Using ZIP download (git not installed)..."
    mkdir -p "$INSTALL_DIR"
    TMP_ZIP="$(mktemp /tmp/pippa_quest.XXXXXX.zip)"
    TMP_EXT="$(mktemp -d /tmp/pippa_quest_ext.XXXXXX)"
    curl -fsSL "$ZIP_URL" -o "$TMP_ZIP"
    unzip -qo "$TMP_ZIP" -d "$TMP_EXT"
    cp -R "$TMP_EXT"/pippa_educational_retro_game-*/* "$INSTALL_DIR"/
    rm -rf "$TMP_ZIP" "$TMP_EXT"
fi

# ------------------------------------------------------
# [3/4] Create virtual environment & install dependencies
# ------------------------------------------------------
echo "[3/4] Setting up game packages (this may take 1–2 minutes)..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/python3" -m pip install --quiet --upgrade pip
"$VENV_DIR/bin/python3" -m pip install --quiet pygame-ce gTTS pyttsx3

# ------------------------------------------------------
# [4/4] Create Desktop & Applications menu shortcuts
# ------------------------------------------------------
echo "[4/4] Creating launcher icons..."
APPS_DIR="$HOME/.local/share/applications"
mkdir -p "$APPS_DIR"
MENU_FILE="$APPS_DIR/pippas-school-quest.desktop"

cat > "$MENU_FILE" <<DESKTOP
[Desktop Entry]
Type=Application
Version=1.0
Name=Pippa's School Quest
Comment=Bilingual English & French educational retro platformer
Exec=$VENV_DIR/bin/python3 $INSTALL_DIR/pippa_educational_retrogame.py
Path=$INSTALL_DIR
Icon=$INSTALL_DIR/assets/pippa.png
Terminal=false
Categories=Education;Game;
DESKTOP
chmod +x "$MENU_FILE"

if [ -d "$HOME/Desktop" ]; then
    DESKTOP_FILE="$HOME/Desktop/PippasSchoolQuest.desktop"
    cp "$MENU_FILE" "$DESKTOP_FILE"
    chmod +x "$DESKTOP_FILE"
    if command -v gio >/dev/null 2>&1; then
        gio set "$DESKTOP_FILE" metadata::trusted true >/dev/null 2>&1 || true
    fi
fi

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPS_DIR" >/dev/null 2>&1 || true
fi

echo ""
echo "======================================================"
echo "   All done! Look for 'Pippa's School Quest' on your"
echo "   Desktop or in your Applications menu."
echo ""
echo "   Tip for offline / Raspberry Pi use:"
echo "   cd $INSTALL_DIR && .venv/bin/python3 pregenerate_voices.py"
echo "======================================================"
