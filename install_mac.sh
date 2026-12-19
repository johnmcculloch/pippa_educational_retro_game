#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/johnmcculloch/pippa_educational_retro_game.git"
ZIP_URL="https://github.com/johnmcculloch/pippa_educational_retro_game/archive/refs/heads/main.zip"
INSTALL_DIR="$HOME/PippaSchoolQuest"
VENV_DIR="$INSTALL_DIR/.venv"
APP_DIR="$HOME/Desktop/Pippa's School Quest.app"

echo "======================================================"
echo "   Pippa's School Quest — macOS One-Step Installer"
echo "======================================================"
echo ""

# ------------------------------------------------------
# [1/4] Check Python 3
# ------------------------------------------------------
echo "[1/4] Checking for Python 3..."
if ! command -v python3 >/dev/null 2>&1; then
    echo ""
    echo "Python 3 was not found on this Mac."
    echo "I'm opening Apple's Command Line Tools installer for you."
    echo "1. Click 'Install' in the Apple popup window."
    echo "2. Wait for it to finish (usually 2–5 minutes)."
    echo "3. Re-run this same command in Terminal."
    echo ""
    xcode-select --install || true
    exit 1
fi
# Verify python3 and venv work (macOS stub /usr/bin/python3 fails without Command Line Tools)
if ! python3 -c "import venv" >/dev/null 2>&1; then
    echo ""
    echo "Python 3 needs Apple's Command Line Tools to finish setting up."
    echo "1. Click 'Install' in the Apple popup window."
    echo "2. Wait for it to finish (usually 2–5 minutes)."
    echo "3. Re-run this same command in Terminal."
    echo ""
    xcode-select --install || true
    exit 1
fi
PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "      Found Python $PY_VER."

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
        TMP_ZIP="$(mktemp -t pippa_quest.XXXXXX.zip)"
        TMP_EXT="$(mktemp -d -t pippa_quest_ext.XXXXXX)"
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
    TMP_ZIP="$(mktemp -t pippa_quest.XXXXXX.zip)"
    TMP_EXT="$(mktemp -d -t pippa_quest_ext.XXXXXX)"
    curl -fsSL "$ZIP_URL" -o "$TMP_ZIP"
    unzip -qo "$TMP_ZIP" -d "$TMP_EXT"
    cp -R "$TMP_EXT"/pippa_educational_retro_game-*/* "$INSTALL_DIR"/
    rm -rf "$TMP_ZIP" "$TMP_EXT"
fi

# ------------------------------------------------------
# [3/4] Create isolated virtual environment & install deps
# ------------------------------------------------------
echo "[3/4] Setting up game packages (this may take 1–2 minutes)..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/python3" -m pip install --quiet --upgrade pip
"$VENV_DIR/bin/python3" -m pip install --quiet pygame-ce gTTS pyttsx3

# ------------------------------------------------------
# [4/4] Build Desktop app bundle with Pippa icon
# ------------------------------------------------------
echo "[4/4] Creating 'Pippa's School Quest' icon on your Desktop..."
mkdir -p "$HOME/Desktop"
rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/Contents/MacOS" "$APP_DIR/Contents/Resources"

cat > "$APP_DIR/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>Pippa's School Quest</string>
    <key>CFBundleDisplayName</key>
    <string>Pippa's School Quest</string>
    <key>CFBundleIdentifier</key>
    <string>org.pippa.schoolquest</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleExecutable</key>
    <string>launch</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
PLIST

cat > "$APP_DIR/Contents/MacOS/launch" <<'LAUNCH'
#!/usr/bin/env bash
cd "$HOME/PippaSchoolQuest" || exit 1
LOG_FILE="/tmp/pippa_school_quest.log"
"$HOME/PippaSchoolQuest/.venv/bin/python3" pippa_educational_retrogame.py >"$LOG_FILE" 2>&1
STATUS=$?
if [ "$STATUS" -ne 0 ]; then
    osascript -e "display alert \"Pippa's School Quest could not start\" message \"Something went wrong (error $STATUS). Details were saved to $LOG_FILE.\" as critical" >/dev/null 2>&1 || true
fi
exit "$STATUS"
LAUNCH
chmod +x "$APP_DIR/Contents/MacOS/launch"

# Convert assets/pippa.png into a native macOS AppIcon.icns (non-fatal if tools unavailable)
ICON_SRC="$INSTALL_DIR/assets/pippa.png"
if [ -f "$ICON_SRC" ] && command -v sips >/dev/null 2>&1 && command -v iconutil >/dev/null 2>&1; then
    TMP_ICON_DIR="$(mktemp -d -t pippa_icon.XXXXXX)"
    ICONSET="$TMP_ICON_DIR/AppIcon.iconset"
    mkdir -p "$ICONSET"
    if (
        for SIZE in 16 32 128 256 512; do
            sips -z "$SIZE" "$SIZE" "$ICON_SRC" --out "$ICONSET/icon_${SIZE}x${SIZE}.png" >/dev/null 2>&1
            DBL=$((SIZE * 2))
            sips -z "$DBL" "$DBL" "$ICON_SRC" --out "$ICONSET/icon_${SIZE}x${SIZE}@2x.png" >/dev/null 2>&1
        done
        iconutil -c icns "$ICONSET" -o "$APP_DIR/Contents/Resources/AppIcon.icns" >/dev/null 2>&1
    ); then
        echo "      Custom Pippa app icon created."
    else
        echo "      Note: Could not build custom icon; using default app icon."
    fi
    rm -rf "$TMP_ICON_DIR"
fi

# Refresh Finder icon cache timestamp
touch "$APP_DIR"

echo ""
echo "======================================================"
echo "   All done! Look on your Desktop for:"
echo "      Pippa's School Quest"
echo ""
echo "   Just double-click it to play!"
echo "   (Your high scores are kept in ~/.pippa_retrogame_highscores.txt)"
echo "======================================================"
