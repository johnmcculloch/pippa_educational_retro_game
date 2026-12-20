#!/usr/bin/env bash
set -euo pipefail

export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH:-}"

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
# [1/4] Detect hardware architecture & locate Python 3
# ------------------------------------------------------
echo "[1/4] Checking Mac architecture and Python 3..."

# sysctl hw.optional.arm64 returns 1 on Apple Silicon even if Terminal is running under Rosetta
IS_APPLE_SILICON="$(sysctl -n hw.optional.arm64 2>/dev/null || echo 0)"

python_supports_arch() {
    local py_bin="$1"
    local req_arch="$2"
    [ -n "$py_bin" ] && [ -x "$py_bin" ] || return 1
    /usr/bin/arch -"$req_arch" "$py_bin" -c \
        "import platform, sys, venv; raise SystemExit(0 if platform.machine() == '$req_arch' and sys.version_info >= (3, 9) else 1)" \
        >/dev/null 2>&1
}

# Build candidate list, putting Homebrew / python.org ahead of /usr/bin/python3
# so we don't trigger Apple's Command Line Tools stub dialog if Python is already installed.
PATH_PY="$(command -v python3 2>/dev/null || true)"
CANDIDATES=()
if [ -n "$PATH_PY" ] && [ "$PATH_PY" != "/usr/bin/python3" ]; then
    CANDIDATES+=("$PATH_PY")
fi
CANDIDATES+=(
    "/opt/homebrew/bin/python3"
    "/Library/Frameworks/Python.framework/Versions/Current/bin/python3"
    "/usr/local/bin/python3"
    "/usr/bin/python3"
)

PYTHON_BIN=""
TARGET_ARCH=""

if [ "$IS_APPLE_SILICON" = "1" ]; then
    for CAND in "${CANDIDATES[@]}"; do
        if python_supports_arch "$CAND" "arm64"; then
            PYTHON_BIN="$CAND"
            TARGET_ARCH="arm64"
            break
        fi
    done
    # Fallback only if an Apple Silicon Mac solely has an x86_64 Python running under Rosetta
    if [ -z "$PYTHON_BIN" ]; then
        for CAND in "${CANDIDATES[@]}"; do
            if python_supports_arch "$CAND" "x86_64"; then
                PYTHON_BIN="$CAND"
                TARGET_ARCH="x86_64"
                break
            fi
        done
    fi
else
    for CAND in "${CANDIDATES[@]}"; do
        if python_supports_arch "$CAND" "x86_64"; then
            PYTHON_BIN="$CAND"
            TARGET_ARCH="x86_64"
            break
        fi
    done
fi

if [ -z "$PYTHON_BIN" ] || [ -z "$TARGET_ARCH" ]; then
    echo ""
    echo "Python 3 (with Apple Command Line Tools) needs to finish setting up on this Mac."
    echo "I'm opening Apple's Command Line Tools installer for you."
    echo "1. Click 'Install' in the Apple popup window."
    echo "2. Wait for it to finish (usually 2–5 minutes)."
    echo "3. Re-run this same command in Terminal."
    echo ""
    xcode-select --install || true
    exit 1
fi

PY_VER="$(/usr/bin/arch -"$TARGET_ARCH" "$PYTHON_BIN" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "      Found Python $PY_VER ($TARGET_ARCH) at $PYTHON_BIN."

# ------------------------------------------------------
# [2/4] Download or update the game
# ------------------------------------------------------
echo "[2/4] Downloading Pippa's School Quest into $INSTALL_DIR..."

# Avoid invoking /usr/bin/git when it is only an uninstalled Command Line Tools shim
HAS_GIT=0
GIT_BIN="$(command -v git 2>/dev/null || true)"
if [ -n "$GIT_BIN" ]; then
    if [ "$GIT_BIN" != "/usr/bin/git" ] || xcode-select -p >/dev/null 2>&1; then
        if "$GIT_BIN" --version >/dev/null 2>&1; then
            HAS_GIT=1
        fi
    fi
fi

download_via_zip() {
    mkdir -p "$INSTALL_DIR"
    local tmp_zip tmp_ext
    tmp_zip="$(mktemp "${TMPDIR:-/tmp}/pippa_quest.XXXXXX")"
    tmp_ext="$(mktemp -d "${TMPDIR:-/tmp}/pippa_quest_ext.XXXXXX")"
    curl -fsSL "$ZIP_URL" -o "$tmp_zip"
    unzip -qo "$tmp_zip" -d "$tmp_ext"
    cp -R "$tmp_ext"/pippa_educational_retro_game-*/* "$INSTALL_DIR"/
    rm -rf "$tmp_zip" "$tmp_ext"
}

if [ -d "$INSTALL_DIR/.git" ] && [ "$HAS_GIT" = "1" ]; then
    echo "      Existing installation found — updating..."
    if ! git -C "$INSTALL_DIR" pull --ff-only; then
        echo "      Fast-forward pull did not apply cleanly — syncing latest files..."
        git -C "$INSTALL_DIR" fetch --depth 1 origin main && git -C "$INSTALL_DIR" reset --hard origin/main
    fi
elif [ "$HAS_GIT" = "1" ]; then
    if [ -d "$INSTALL_DIR" ]; then
        echo "      Existing folder found (no git) — refreshing files from GitHub..."
        download_via_zip
    else
        git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
    fi
else
    echo "      Using ZIP download..."
    download_via_zip
fi

# ------------------------------------------------------
# [3/4] Create architecture-matched .venv & verify deps
# ------------------------------------------------------
echo "[3/4] Setting up game packages for $TARGET_ARCH (this may take 1–2 minutes)..."

NEED_FRESH_VENV=0
if [ ! -x "$VENV_DIR/bin/python3" ]; then
    NEED_FRESH_VENV=1
elif ! python_supports_arch "$VENV_DIR/bin/python3" "$TARGET_ARCH"; then
    echo "      Recreating virtual environment for $TARGET_ARCH..."
    NEED_FRESH_VENV=1
fi

if [ "$NEED_FRESH_VENV" = "1" ]; then
    rm -rf "$VENV_DIR"
    /usr/bin/arch -"$TARGET_ARCH" "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

/usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -m pip install --quiet --upgrade pip
/usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -m pip install --quiet pygame-ce gTTS

# Smoke-test native extension imports (e.g. pygame base.*.so) under TARGET_ARCH.
# If an older .venv had wrong-architecture wheels installed, rebuild it cleanly.
if ! /usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -c "import pygame, gtts" >/dev/null 2>&1; then
    echo "      Repairing package architecture mismatch inside virtual environment..."
    rm -rf "$VENV_DIR"
    /usr/bin/arch -"$TARGET_ARCH" "$PYTHON_BIN" -m venv "$VENV_DIR"
    /usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -m pip install --quiet --upgrade pip
    /usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -m pip install --quiet --no-cache-dir pygame-ce gTTS
    /usr/bin/arch -"$TARGET_ARCH" "$VENV_DIR/bin/python3" -c "import pygame, gtts"
fi

# ------------------------------------------------------
# [4/4] Build Desktop app bundle with Pippa icon
# ------------------------------------------------------
echo "[4/4] Creating 'Pippa's School Quest' icon on your Desktop..."
mkdir -p "$HOME/Desktop"

LSREGISTER="/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"
if [ -d "$APP_DIR" ] && [ -x "$LSREGISTER" ]; then
    "$LSREGISTER" -u "$APP_DIR" >/dev/null 2>&1 || true
fi
rm -rf "$APP_DIR"
mkdir -p "$APP_DIR/Contents/MacOS" "$APP_DIR/Contents/Resources"

# Explicitly declare architecture priority in Info.plist so macOS LaunchServices on
# Apple Silicon does NOT run this script bundle under Rosetta 2 (x86_64).
if [ "$TARGET_ARCH" = "arm64" ]; then
    ARCH_PLIST_KEYS='    <key>LSArchitecturePriority</key>
    <array>
        <string>arm64</string>
        <string>x86_64</string>
    </array>
    <key>LSRequiresNativeExecution</key>
    <true/>'
else
    ARCH_PLIST_KEYS='    <key>LSArchitecturePriority</key>
    <array>
        <string>x86_64</string>
    </array>'
fi

cat > "$APP_DIR/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>Pippa's School Quest</string>
    <key>CFBundleDisplayName</key>
    <string>Pippa's School Quest</string>
    <key>CFBundleIdentifier</key>
    <string>org.pippa.schoolquest.app</string>
    <key>CFBundleVersion</key>
    <string>1.1</string>
    <key>CFBundleShortVersionString</key>
    <string>1.1</string>
    <key>CFBundleExecutable</key>
    <string>launch</string>
    <key>CFBundleIconFile</key>
    <string>AppIcon</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>NSHighResolutionCapable</key>
    <true/>
$ARCH_PLIST_KEYS
</dict>
</plist>
PLIST

cat > "$APP_DIR/Contents/MacOS/launch" <<'LAUNCH'
#!/bin/bash
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export LANG="${LANG:-en_US.UTF-8}"
export PYTHONUTF8=1
cd "$HOME/PippaSchoolQuest" || exit 1
LOG_FILE="/tmp/pippa_school_quest.log"
ENTRY_SCRIPT="main.py"
if [ ! -f "$ENTRY_SCRIPT" ]; then
    ENTRY_SCRIPT="pippa_educational_retrogame.py"
fi
{
    echo "=== Pippa's School Quest ($(date)) ==="
    echo "Shell arch: $(uname -m) | Target Python arch: __TARGET_ARCH__ | Entry: $ENTRY_SCRIPT"
} >"$LOG_FILE" 2>&1
/usr/bin/arch -__TARGET_ARCH__ "$HOME/PippaSchoolQuest/.venv/bin/python3" "$ENTRY_SCRIPT" >>"$LOG_FILE" 2>&1
STATUS=$?
if [ "$STATUS" -ne 0 ]; then
    osascript -e "display alert \"Pippa's School Quest could not start\" message \"Something went wrong (error $STATUS). Details were saved to $LOG_FILE.\" as critical" >/dev/null 2>&1 || true
fi
exit "$STATUS"
LAUNCH
sed -i '' "s/__TARGET_ARCH__/$TARGET_ARCH/g" "$APP_DIR/Contents/MacOS/launch"
chmod +x "$APP_DIR/Contents/MacOS/launch"

# Convert assets/pippa.png into a native macOS AppIcon.icns (non-fatal if tools unavailable)
ICON_SRC="$INSTALL_DIR/assets/pippa.png"
ICON_DST="$APP_DIR/Contents/Resources/AppIcon.icns"
if [ -f "$ICON_SRC" ] && command -v sips >/dev/null 2>&1; then
    if sips -s format icns "$ICON_SRC" --out "$ICON_DST" >/dev/null 2>&1 && [ -s "$ICON_DST" ]; then
        echo "      Custom Pippa app icon created."
    elif command -v iconutil >/dev/null 2>&1; then
        TMP_ICON_DIR="$(mktemp -d "${TMPDIR:-/tmp}/pippa_icon.XXXXXX")"
        ICONSET="$TMP_ICON_DIR/AppIcon.iconset"
        mkdir -p "$ICONSET"
        if (
            for SIZE in 16 32 128 256 512; do
                sips -z "$SIZE" "$SIZE" "$ICON_SRC" --out "$ICONSET/icon_${SIZE}x${SIZE}.png" >/dev/null 2>&1
                DBL=$((SIZE * 2))
                sips -z "$DBL" "$DBL" "$ICON_SRC" --out "$ICONSET/icon_${SIZE}x${SIZE}@2x.png" >/dev/null 2>&1
            done
            iconutil -c icns "$ICONSET" -o "$ICON_DST" >/dev/null 2>&1
        ) && [ -s "$ICON_DST" ]; then
            echo "      Custom Pippa app icon created."
        else
            echo "      Note: Could not build custom icon; using default app icon."
        fi
        rm -rf "$TMP_ICON_DIR"
    else
        echo "      Note: Could not build custom icon; using default app icon."
    fi
fi

# Ad-hoc sign and register with LaunchServices so macOS refreshes architecture & icon metadata
if command -v codesign >/dev/null 2>&1; then
    codesign --force --deep --sign - "$APP_DIR" >/dev/null 2>&1 || true
fi
if [ -x "$LSREGISTER" ]; then
    "$LSREGISTER" -f "$APP_DIR" >/dev/null 2>&1 || true
fi
touch "$APP_DIR"

echo ""
echo "======================================================"
echo "   All done! Look on your Desktop for:"
echo "      Pippa's School Quest"
echo ""
echo "   Just double-click it to play!"
echo "   (Your high scores are kept in ~/.pippa_retrogame_highscores.txt)"
echo "======================================================"
