#!/usr/bin/env sh
# Self-contained local macOS (Apple Silicon) build script for UVR for Blind (Accessible Web UI).
#
# Key features:
# - Zero PySide6 / Qt (smaller, faster build; pure HTML5 + WAI-ARIA VoiceOver UI).
# - Automatically downloads standalone static Apple Silicon ffmpeg & ffprobe and bundles them
#   inside UVR for Blind.app (no Homebrew or system-wide install required!).
# - Keeps ALL build caches (venv, pip wheel cache, PyInstaller cache, temp files, downloaded
#   binaries) strictly INSIDE this repository folder — deleting this folder after copying the
#   built .app/.dmg removes 100% of temporary build files and leaves zero leftover space!
#
# Usage (from repository root):
#   sh packaging/macos/build_local.sh
#
# Optional environment variables:
#   PYTHON_BIN=/path/to/python3.12   Override Python interpreter
#   FFMPEG_PATH=/path/to/ffmpeg      Use a specific existing ffmpeg binary
#   SKIP_FFMPEG_DOWNLOAD=1           Skip auto-downloading static ffmpeg/ffprobe

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/../.." && pwd)
cd "$REPO_ROOT"

# Extend PATH for standard macOS tool locations without modifying user shell profiles.
PATH="/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/Current/bin:$PATH"
export PATH

# Keep EVERY cache strictly inside this repo folder so deleting the folder frees 100% of build space.
CACHE_ROOT="$REPO_ROOT/.build-cache"
export PIP_CACHE_DIR="$CACHE_ROOT/pip"
export PYINSTALLER_CONFIG_DIR="$CACHE_ROOT/pyinstaller"
export XDG_CACHE_HOME="$CACHE_ROOT/xdg"
export TMPDIR="$CACHE_ROOT/tmp"
mkdir -p "$PIP_CACHE_DIR" "$PYINSTALLER_CONFIG_DIR" "$XDG_CACHE_HOME" "$TMPDIR"

VENV_DIR="$REPO_ROOT/.venv-macos-web-build"
BIN_DIR="$REPO_ROOT/packaging/macos/bin"
DIST_DIR="$REPO_ROOT/dist"
BUILD_DIR="$REPO_ROOT/build"
APP_NAME="UVR for Blind"
DMG_NAME="UVR-for-Blind-macOS-arm64.dmg"

echo "=== UVR for Blind (Accessible Web UI) — Local macOS Build ==="
echo "Repository: $REPO_ROOT"
echo "All temporary build caches are isolated inside: $CACHE_ROOT"

# 1. Pick Python 3.11–3.13
if [ -z "${PYTHON_BIN:-}" ]; then
  for cand in \
    /opt/homebrew/bin/python3.12 \
    /opt/homebrew/bin/python3.13 \
    /opt/homebrew/bin/python3.11 \
    /usr/local/bin/python3.12 \
    /usr/local/bin/python3.13 \
    /usr/local/bin/python3.11 \
    /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 \
    /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 \
    python3.12 python3.13 python3.11 python3; do
    if command -v "$cand" >/dev/null 2>&1; then
      if "$cand" -c "import sys; raise SystemExit(0 if (3,11) <= sys.version_info[:2] <= (3,13) else 1)" >/dev/null 2>&1; then
        PYTHON_BIN=$(command -v "$cand")
        break
      fi
    fi
  done
fi

if [ -z "${PYTHON_BIN:-}" ]; then
  echo "ERROR: Python 3.11, 3.12, or 3.13 was not found." >&2
  echo "Install Python from https://www.python.org/downloads/macos/ and run this script again." >&2
  exit 1
fi
echo "Using Python: $PYTHON_BIN ($("$PYTHON_BIN" --version))"

# 2. Create/reuse clean local build virtualenv (PySide6-free)
if [ ! -d "$VENV_DIR" ]; then
  echo "Creating local build virtualenv at $VENV_DIR..."
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1091
. "$VENV_DIR/bin/activate"

echo "Installing dependencies (without PySide6)..."
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements/web-base.txt -r requirements/macos.txt
python -m pip install "pyinstaller>=6.10" "pytest>=8.0"

# Optional signalsmith_stretch (only if Xcode Command Line Tools are already installed)
if xcode-select -p >/dev/null 2>&1; then
  python -m pip install signalsmith_stretch || echo "Note: optional signalsmith_stretch skipped."
else
  echo "Note: Xcode Command Line Tools not installed; skipping optional signalsmith_stretch."
fi

# 3. Run automated Web UI & macOS path tests before packaging
echo "Running automated accessibility and backend tests..."
python -m pytest -v tests/

# 4. Stage standalone ffmpeg & ffprobe inside packaging/macos/bin/ (self-contained, no brew needed)
rm -rf "$BIN_DIR"
mkdir -p "$BIN_DIR"

stage_local_binary() {
  src="$1"
  name="$2"
  if [ -n "$src" ] && [ -f "$src" ]; then
    cp -L "$src" "$BIN_DIR/$name"
    chmod +x "$BIN_DIR/$name"
    return 0
  fi
  return 1
}

download_static_ffmpeg_tool() {
  tool="$1"
  arch_tag="arm64"
  if [ "$(uname -m)" = "x86_64" ]; then
    arch_tag="amd64"
  fi
  zip_path="$TMPDIR/${tool}-static.zip"
  extract_dir="$TMPDIR/${tool}-extract"
  rm -rf "$zip_path" "$extract_dir"
  mkdir -p "$extract_dir"
  url="https://ffmpeg.martin-riedl.de/redirect/latest/macos/${arch_tag}/release/${tool}.zip"
  echo "Downloading standalone static macOS (${arch_tag}) ${tool}..."
  if curl -fL --retry 3 --connect-timeout 20 -o "$zip_path" "$url"; then
    if unzip -qo "$zip_path" -d "$extract_dir" && [ -f "$extract_dir/$tool" ]; then
      cp "$extract_dir/$tool" "$BIN_DIR/$tool"
      chmod +x "$BIN_DIR/$tool"
      xattr -dr com.apple.quarantine "$BIN_DIR/$tool" >/dev/null 2>&1 || true
      rm -rf "$zip_path" "$extract_dir"
      return 0
    fi
  fi
  rm -rf "$zip_path" "$extract_dir"
  return 1
}

# Locate or fetch ffmpeg
if [ -n "${FFMPEG_PATH:-}" ] && [ -f "$FFMPEG_PATH" ]; then
  echo "Using FFMPEG_PATH: $FFMPEG_PATH"
  stage_local_binary "$FFMPEG_PATH" ffmpeg
  ffprobe_sibling="$(dirname -- "$FFMPEG_PATH")/ffprobe"
  [ -f "$ffprobe_sibling" ] && stage_local_binary "$ffprobe_sibling" ffprobe
elif [ "${SKIP_FFMPEG_DOWNLOAD:-0}" != "1" ]; then
  # Prefer static download so the .app has zero external Homebrew .dylib dependencies!
  if ! download_static_ffmpeg_tool ffmpeg; then
    echo "Primary static ffmpeg download failed; trying imageio-ffmpeg fallback..."
    if python -m pip install "imageio-ffmpeg>=0.5" >/dev/null 2>&1; then
      ie_bin=$(python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null || true)
      if [ -n "$ie_bin" ] && [ -f "$ie_bin" ]; then
        stage_local_binary "$ie_bin" ffmpeg
      fi
    fi
  fi
  download_static_ffmpeg_tool ffprobe || true
fi

# Fallback to locally installed ffmpeg/ffprobe if static fetch did not populate them
if [ ! -f "$BIN_DIR/ffmpeg" ] && command -v ffmpeg >/dev/null 2>&1; then
  stage_local_binary "$(command -v ffmpeg)" ffmpeg
fi
if [ ! -f "$BIN_DIR/ffprobe" ] && command -v ffprobe >/dev/null 2>&1; then
  stage_local_binary "$(command -v ffprobe)" ffprobe
fi
if command -v rubberband >/dev/null 2>&1; then
  stage_local_binary "$(command -v rubberband)" rubberband
fi

# If dylibbundler is available and a binary came from Homebrew, bundle its dylibs cleanly.
if command -v dylibbundler >/dev/null 2>&1; then
  for b in ffmpeg ffprobe rubberband; do
    if [ -f "$BIN_DIR/$b" ]; then
      if otool -L "$BIN_DIR/$b" 2>/dev/null | grep -E "(/opt/homebrew|/usr/local)" >/dev/null 2>&1; then
        echo "Relocating dynamic libraries for $b..."
        dylibbundler -of -b -x "$BIN_DIR/$b" -d "$BIN_DIR" -p "@executable_path/../Frameworks/" || true
      fi
    fi
  done
fi

if [ -f "$BIN_DIR/ffmpeg" ]; then
  echo "Bundled ffmpeg verified:"
  "$BIN_DIR/ffmpeg" -version | head -n 1 || true
else
  echo "Note: ffmpeg not bundled (WAV and FLAC separation still work without ffmpeg)."
fi

# 5. Generate distinct custom high-contrast app icon (Pillow, no PySide6)
echo "Generating UVR for Blind icon..."
python packaging/macos/make_icon.py packaging/macos/uvr_for_blind.icns

# 6. Build macOS .app bundle with PyInstaller
echo "Building ${APP_NAME}.app..."
rm -rf "$BUILD_DIR" "$DIST_DIR"
pyinstaller --clean --noconfirm packaging/macos/uvr_macos.spec

APP_PATH="$DIST_DIR/${APP_NAME}.app"
if [ ! -d "$APP_PATH" ]; then
  echo "ERROR: Expected app bundle not found at $APP_PATH" >&2
  exit 1
fi

# 7. Ad-hoc sign so macOS Gatekeeper / local launch works cleanly
echo "Ad-hoc signing ${APP_NAME}.app..."
codesign --force --deep --sign - "$APP_PATH"

# 8. Smoke test frozen binary (--help)
echo "Running frozen app smoke test..."
"$APP_PATH/Contents/MacOS/$APP_NAME" --help >/dev/null

# 9. Package DMG with Applications symlink and bilingual First-Launch guide
echo "Creating ${DMG_NAME}..."
DMG_STAGE="$TMPDIR/dmg_stage"
rm -rf "$DMG_STAGE"
mkdir -p "$DMG_STAGE"
cp -R "$APP_PATH" "$DMG_STAGE/"
ln -s /Applications "$DMG_STAGE/Applications"

cat > "$DMG_STAGE/README-First-Launch.txt" <<'EOF'
UVR for Blind — macOS 無障礙網頁版使用說明 / First Launch Guide
================================================================

【繁體中文】
1. 將「UVR for Blind.app」拖曳到「Applications（應用程式）」資料夾。
2. 首次開啟若 macOS 提示無法驗證開發者：
   請在「UVR for Blind.app」上按 Control + 點選（或 VoiceOver 按 VO+Shift+M）→ 選擇「打開」→ 再點選「打開」；
   或到「系統設定 → 隱私權與安全性」點選「仍要打開」。
3. 啟動後會自動開啟瀏覽器（Safari 或 Chrome）顯示無障礙操作介面（預設繁體中文，頂部可切換 English）。
4. 按 VO+M 連按兩下可前往 macOS 狀態列（時間與電池電量旁），打開「UVR for Blind」即可重新開啟網頁、開啟資料夾或結束程式。
5. 支援標準 Tab 鍵與 macOS VoiceOver（VO+Command+H 跳標題、VO+U 轉輪），完全沒有 Qt 假對話框干擾。
6. 模型預設儲存在：~/Library/Application Support/UVR/models
   輸出音訊預設儲存在：~/UVR Conversions
7. 編譯完成並複製好 App 後，可直接將原本的原始碼資料夾移到垃圾桶清空，不會殘留任何編譯暫存檔。

[English]
1. Drag "UVR for Blind.app" into the "Applications" folder.
2. On first launch, if macOS warns about an unidentified developer, Control-click
   "UVR for Blind.app" -> Open -> Open (or System Settings -> Privacy & Security -> Open Anyway).
3. Launching the app starts the local server (127.0.0.1 only) and opens the accessible
   HTML5 + WAI-ARIA interface in your default browser.
4. Press VO+M twice to reach the macOS Status Bar (next to Clock and Battery), open
   "UVR for Blind" to reopen the Web UI, open folders, or quit the app.
5. Models are stored in: ~/Library/Application Support/UVR/models
   Outputs default to: ~/UVR Conversions
EOF

rm -f "$DIST_DIR/$DMG_NAME"
hdiutil create -volname "$APP_NAME" -srcfolder "$DMG_STAGE" -ov -format UDZO "$DIST_DIR/$DMG_NAME"
rm -rf "$DMG_STAGE"

echo ""
echo "================================================================"
echo "BUILD COMPLETE!"
echo "  App bundle: $APP_PATH"
echo "  DMG image : $DIST_DIR/$DMG_NAME"
echo ""
echo "Space cleanup note:"
echo "  After installing '${APP_NAME}.app' to /Applications, you can"
echo "  delete this entire repository folder — all venv, pip cache,"
echo "  PyInstaller cache, and downloaded ffmpeg build files live"
echo "  inside it, so deleting the folder frees 100% of build space."
echo "================================================================"
