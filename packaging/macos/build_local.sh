#!/usr/bin/env bash
# Build "UVR for Blind.app" and "UVR-for-Blind-macOS-arm64.dmg" locally on an Apple Silicon Mac.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
VENV_DIR="${VENV_DIR:-$ROOT/.venv-macos-build}"

echo "==> Checking Homebrew tools (ffmpeg, rubberband, dylibbundler)..."
for tool in ffmpeg ffprobe rubberband dylibbundler; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing '$tool'. Install with: brew install ffmpeg rubberband dylibbundler" >&2
    exit 1
  fi
done

echo "==> Creating build venv in $VENV_DIR..."
"$PYTHON" -m venv "$VENV_DIR"
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip
pip install -r requirements/base.txt -r requirements/macos.txt pytest pyinstaller

echo "==> Running macOS accessibility and bundle path tests..."
QT_QPA_PLATFORM=offscreen PYTHONPATH=. pytest -v tests/test_macos_accessibility.py tests/test_macos_bundle_paths.py

echo "==> Building Signalsmith Stretch CLI..."
sh tools/signalsmith/build_unix.sh

echo "==> Staging self-contained CLI binaries..."
rm -rf packaging/macos/bin
mkdir -p packaging/macos/bin/libs
cp "$(which ffmpeg)" packaging/macos/bin/ffmpeg
cp "$(which ffprobe)" packaging/macos/bin/ffprobe
cp "$(which rubberband)" packaging/macos/bin/rubberband
cp ./signalsmith_stretch packaging/macos/bin/signalsmith_stretch
chmod +x packaging/macos/bin/ffmpeg packaging/macos/bin/ffprobe packaging/macos/bin/rubberband packaging/macos/bin/signalsmith_stretch

BREW_PREFIX="$(brew --prefix)"
dylibbundler -od -b -s "${BREW_PREFIX}/lib" \
  -x packaging/macos/bin/ffmpeg \
  -x packaging/macos/bin/ffprobe \
  -x packaging/macos/bin/rubberband \
  -d packaging/macos/bin/libs \
  -p "@executable_path/libs/"

echo "==> Generating app icon (.icns)..."
python packaging/macos/make_icon.py packaging/macos/app_icon.icns

echo "==> Building UVR for Blind.app with PyInstaller..."
UVR_MACOS_ARCH=arm64 pyinstaller --noconfirm --clean packaging/macos/uvr_macos.spec
chmod +x "dist/UVR for Blind.app/Contents/Resources/ffmpeg" \
         "dist/UVR for Blind.app/Contents/Resources/ffprobe" \
         "dist/UVR for Blind.app/Contents/Resources/rubberband" \
         "dist/UVR for Blind.app/Contents/Resources/signalsmith_stretch"

echo "==> Ad-hoc signing app bundle..."
codesign --force --deep --sign - "dist/UVR for Blind.app"

echo "==> Smoke testing frozen executable..."
"dist/UVR for Blind.app/Contents/MacOS/UVR for Blind" --help >/dev/null

echo "==> Packaging UVR-for-Blind-macOS-arm64.dmg..."
rm -rf dmg_stage
mkdir -p dmg_stage
cp -R "dist/UVR for Blind.app" dmg_stage/
ln -s /Applications dmg_stage/Applications
hdiutil create -volname "UVR for Blind" -srcfolder dmg_stage -ov -format UDZO "UVR-for-Blind-macOS-arm64.dmg"

echo "==> Done! Output: $ROOT/UVR-for-Blind-macOS-arm64.dmg"
