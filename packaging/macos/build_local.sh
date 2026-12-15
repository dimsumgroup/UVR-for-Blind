#!/usr/bin/env sh
# Build "UVR for Blind.app" and "UVR-for-Blind-macOS-arm64.dmg" locally on an Apple Silicon Mac.
set -eu
(set -o pipefail) 2>/dev/null && set -o pipefail || true

INSTALL_DEPS=0
for arg in "$@"; do
  case "$arg" in
    --install-deps)
      INSTALL_DEPS=1
      ;;
    -h|--help)
      echo "Usage: sh packaging/macos/build_local.sh [--install-deps]"
      echo "  --install-deps   Install missing ffmpeg, rubberband, dylibbundler via Homebrew"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      echo "Usage: sh packaging/macos/build_local.sh [--install-deps]" >&2
      exit 2
      ;;
  esac
done

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

VENV_DIR="${VENV_DIR:-$ROOT/.venv-macos-build}"

append_path_if_dir() {
  dir="$1"
  if [ -d "$dir" ]; then
    case ":$PATH:" in
      *":$dir:"*) ;;
      *) PATH="$PATH:$dir" ;;
    esac
  fi
}

for extra_dir in \
  /opt/homebrew/bin \
  /usr/local/bin \
  /opt/local/bin \
  "$HOME/.local/bin" \
  "$HOME/bin" \
  "$HOME/miniforge3/bin" \
  "$HOME/miniconda3/bin" \
  "$HOME/anaconda3/bin" \
  "$HOME/opt/anaconda3/bin" \
  "$HOME/.pyenv/shims" \
  /Library/Frameworks/Python.framework/Versions/3.12/bin \
  /Library/Frameworks/Python.framework/Versions/3.11/bin
do
  append_path_if_dir "$extra_dir"
done
export PATH

check_python_compat() {
  cand="$1"
  command -v "$cand" >/dev/null 2>&1 || return 1
  "$cand" -c 'import sys; raise SystemExit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else 1)' >/dev/null 2>&1
}

find_compatible_python() {
  if [ -n "${PYTHON:-}" ]; then
    if check_python_compat "$PYTHON"; then
      command -v "$PYTHON"
      return 0
    fi
    echo "Warning: PYTHON='$PYTHON' was not found or is not Python 3.11-3.13; searching for another Python..." >&2
  fi

  for cand in python3.12 python3.11 python3.13 python3; do
    if check_python_compat "$cand"; then
      command -v "$cand"
      return 0
    fi
  done

  # If /usr/bin/python3 (< 3.11) shadowed a newer python3 in Homebrew/conda/Framework, check explicitly
  for dir in \
    /opt/homebrew/bin \
    /usr/local/bin \
    /opt/local/bin \
    "$HOME/miniforge3/bin" \
    "$HOME/miniconda3/bin" \
    "$HOME/anaconda3/bin" \
    "$HOME/opt/anaconda3/bin" \
    "$HOME/.pyenv/shims" \
    /Library/Frameworks/Python.framework/Versions/3.12/bin \
    /Library/Frameworks/Python.framework/Versions/3.11/bin
  do
    for cand in python3.12 python3.11 python3.13 python3; do
      if [ -x "$dir/$cand" ] && check_python_compat "$dir/$cand"; then
        printf '%s\n' "$dir/$cand"
        return 0
      fi
    done
  done
  return 1
}

PYTHON_BIN="$(find_compatible_python || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "Error: Python 3.11, 3.12, or 3.13 is required to build UVR for Blind." >&2
  if command -v python3 >/dev/null 2>&1; then
    echo "Detected python3: $(python3 --version 2>&1) at $(command -v python3)" >&2
  else
    echo "No python3 executable was found in PATH." >&2
  fi
  echo "Install Python 3.12 with: brew install python@3.12" >&2
  echo "Or download the macOS installer from: https://www.python.org/downloads/macos/" >&2
  exit 1
fi
echo "==> Using Python: $PYTHON_BIN ($("$PYTHON_BIN" --version 2>&1))"

resolve_ffmpeg() {
  if [ -n "${FFMPEG_PATH:-}" ]; then
    if [ -d "$FFMPEG_PATH" ] && [ -x "$FFMPEG_PATH/ffmpeg" ]; then
      printf '%s\n' "$FFMPEG_PATH/ffmpeg"
      return 0
    elif [ -f "$FFMPEG_PATH" ] && [ -x "$FFMPEG_PATH" ]; then
      printf '%s\n' "$FFMPEG_PATH"
      return 0
    elif command -v "$FFMPEG_PATH" >/dev/null 2>&1; then
      command -v "$FFMPEG_PATH"
      return 0
    else
      echo "Warning: FFMPEG_PATH='$FFMPEG_PATH' is not executable; falling back to PATH search." >&2
    fi
  fi
  if command -v ffmpeg >/dev/null 2>&1; then
    command -v ffmpeg
    return 0
  fi
  return 1
}

FFMPEG_BIN="$(resolve_ffmpeg || true)"

if [ "$INSTALL_DEPS" -eq 1 ]; then
  if command -v brew >/dev/null 2>&1; then
    BREW_TO_INSTALL=""
    if [ -z "$FFMPEG_BIN" ]; then
      BREW_TO_INSTALL="${BREW_TO_INSTALL} ffmpeg"
    fi
    if ! command -v rubberband >/dev/null 2>&1; then
      BREW_TO_INSTALL="${BREW_TO_INSTALL} rubberband"
    fi
    if ! command -v dylibbundler >/dev/null 2>&1; then
      BREW_TO_INSTALL="${BREW_TO_INSTALL} dylibbundler"
    fi
    if [ -n "$BREW_TO_INSTALL" ]; then
      echo "==> Installing missing Homebrew tools:$BREW_TO_INSTALL..."
      # shellcheck disable=SC2086
      brew install $BREW_TO_INSTALL
      FFMPEG_BIN="$(resolve_ffmpeg || true)"
    fi
  else
    echo "Warning: --install-deps passed, but Homebrew ('brew') was not found. Continuing without installing." >&2
  fi
fi

FFPROBE_BIN=""
if [ -n "$FFMPEG_BIN" ]; then
  FFMPEG_DIR="$(dirname "$FFMPEG_BIN")"
  if [ -f "$FFMPEG_DIR/ffprobe" ] && [ -x "$FFMPEG_DIR/ffprobe" ]; then
    FFPROBE_BIN="$FFMPEG_DIR/ffprobe"
  fi
fi
if [ -z "$FFPROBE_BIN" ] && command -v ffprobe >/dev/null 2>&1; then
  FFPROBE_BIN="$(command -v ffprobe)"
fi

RUBBERBAND_BIN="$(command -v rubberband 2>/dev/null || true)"
DYLIBBUNDLER_BIN="$(command -v dylibbundler 2>/dev/null || true)"

echo "==> Checking external audio CLI tools (optional)..."
MISSING_BREW=""
if [ -n "$FFMPEG_BIN" ]; then
  echo "  - ffmpeg:       $FFMPEG_BIN"
else
  echo "  - Warning: ffmpeg not found (MP3 export & some formats will require ffmpeg on PATH or in the bundle)." >&2
  MISSING_BREW="${MISSING_BREW} ffmpeg"
fi
if [ -n "$FFPROBE_BIN" ]; then
  echo "  - ffprobe:      $FFPROBE_BIN"
else
  echo "  - Warning: ffprobe not found." >&2
fi
if [ -n "$RUBBERBAND_BIN" ]; then
  echo "  - rubberband:   $RUBBERBAND_BIN"
else
  echo "  - Warning: rubberband not found (Time Stretch / Pitch will be limited without rubberband or signalsmith_stretch)." >&2
  MISSING_BREW="${MISSING_BREW} rubberband"
fi
if [ -n "$DYLIBBUNDLER_BIN" ]; then
  echo "  - dylibbundler: $DYLIBBUNDLER_BIN"
else
  echo "  - Note: dylibbundler not found (only needed if bundling Homebrew binaries for redistribution to other Macs)."
  MISSING_BREW="${MISSING_BREW} dylibbundler"
fi
if [ -n "$MISSING_BREW" ] && command -v brew >/dev/null 2>&1; then
  echo "  Tip: install missing tools anytime with: brew install$MISSING_BREW"
  echo "       or re-run this script with: sh packaging/macos/build_local.sh --install-deps"
fi

echo "==> Creating build venv in $VENV_DIR..."
"$PYTHON_BIN" -m venv "$VENV_DIR"
# shellcheck disable=SC1091
. "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip
pip install -r requirements/base.txt -r requirements/macos.txt pytest pyinstaller

echo "==> Running macOS accessibility and bundle path tests..."
QT_QPA_PLATFORM=offscreen PYTHONPATH=. pytest -v tests/test_macos_accessibility.py tests/test_macos_bundle_paths.py

echo "==> Building Signalsmith Stretch CLI (if C++ compiler is available)..."
SIGNALSMITH_BIN=""
if command -v xcode-select >/dev/null 2>&1 && ! xcode-select -p >/dev/null 2>&1; then
  echo "Warning: Xcode Command Line Tools are not installed (xcode-select -p failed); skipping signalsmith_stretch." >&2
else
  BUILD_CXX="${CXX:-}"
  if [ -z "$BUILD_CXX" ]; then
    if command -v c++ >/dev/null 2>&1; then
      BUILD_CXX="c++"
    elif command -v clang++ >/dev/null 2>&1; then
      BUILD_CXX="clang++"
    fi
  fi
  if [ -n "$BUILD_CXX" ] && command -v "$BUILD_CXX" >/dev/null 2>&1; then
    if CXX="$BUILD_CXX" sh tools/signalsmith/build_unix.sh; then
      if [ -x ./signalsmith_stretch ]; then
        SIGNALSMITH_BIN="./signalsmith_stretch"
      fi
    else
      echo "Warning: failed to compile signalsmith_stretch; continuing without it." >&2
    fi
  else
    echo "Warning: no c++ or clang++ compiler found; skipping signalsmith_stretch." >&2
  fi
fi

echo "==> Staging available CLI binaries..."
rm -rf packaging/macos/bin
mkdir -p packaging/macos/bin

if [ -n "$FFMPEG_BIN" ]; then
  cp "$FFMPEG_BIN" packaging/macos/bin/ffmpeg
  chmod 755 packaging/macos/bin/ffmpeg
fi
if [ -n "$FFPROBE_BIN" ]; then
  cp "$FFPROBE_BIN" packaging/macos/bin/ffprobe
  chmod 755 packaging/macos/bin/ffprobe
fi
if [ -n "$RUBBERBAND_BIN" ]; then
  cp "$RUBBERBAND_BIN" packaging/macos/bin/rubberband
  chmod 755 packaging/macos/bin/rubberband
fi
if [ -n "$SIGNALSMITH_BIN" ]; then
  cp "$SIGNALSMITH_BIN" packaging/macos/bin/signalsmith_stretch
  chmod 755 packaging/macos/bin/signalsmith_stretch
fi

DYLIB_TARGETS=""
for tool_name in ffmpeg ffprobe rubberband; do
  staged="packaging/macos/bin/$tool_name"
  if [ -f "$staged" ] && command -v otool >/dev/null 2>&1; then
    if otool -L "$staged" 2>/dev/null | grep -Eq '^[[:space:]]*(/opt/homebrew/|/usr/local/|/opt/local/)'; then
      DYLIB_TARGETS="${DYLIB_TARGETS} ${staged}"
    fi
  fi
done

run_dylibbundler() {
  if [ "$#" -eq 0 ]; then
    return 0
  fi
  mkdir -p packaging/macos/bin/libs
  targets="$*"
  set -- -od -b -d packaging/macos/bin/libs -p "@executable_path/libs/"

  seen_dirs=":"
  brew_prefix=""
  if command -v brew >/dev/null 2>&1; then
    brew_prefix="$(brew --prefix 2>/dev/null || true)"
  fi
  if [ -n "$brew_prefix" ] && [ -d "$brew_prefix/lib" ]; then
    seen_dirs="${seen_dirs}${brew_prefix}/lib:"
    set -- "$@" -s "$brew_prefix/lib"
  fi
  for libdir in /opt/homebrew/lib /usr/local/lib /opt/local/lib; do
    if [ -d "$libdir" ]; then
      case "$seen_dirs" in
        *":$libdir:"*) ;;
        *)
          seen_dirs="${seen_dirs}${libdir}:"
          set -- "$@" -s "$libdir"
          ;;
      esac
    fi
  done

  # shellcheck disable=SC2086
  for t in $targets; do
    set -- "$@" -x "$t"
  done

  "$DYLIBBUNDLER_BIN" "$@"
}

if [ -n "$DYLIB_TARGETS" ]; then
  if [ -n "$DYLIBBUNDLER_BIN" ]; then
    echo "==> Relocating Homebrew/local dylibs for:$DYLIB_TARGETS..."
    # shellcheck disable=SC2086
    if ! run_dylibbundler $DYLIB_TARGETS; then
      echo "Warning: dylibbundler could not relocate all libraries; staged binaries will still work on this Mac." >&2
    fi
  else
    echo "Warning: dylibbundler is not installed; staged binaries ($DYLIB_TARGETS) will still work on this Mac, but may not be portable to Macs without those libraries." >&2
  fi
fi

echo "==> Generating app icon (.icns)..."
python packaging/macos/make_icon.py packaging/macos/app_icon.icns

echo "==> Building UVR for Blind.app with PyInstaller..."
pyinstaller --noconfirm --clean packaging/macos/uvr_macos.spec

for tool_name in ffmpeg ffprobe rubberband signalsmith_stretch; do
  for dir_path in "dist/UVR for Blind.app/Contents/Resources" "dist/UVR for Blind.app/Contents/Frameworks"; do
    if [ -f "$dir_path/$tool_name" ]; then
      chmod +x "$dir_path/$tool_name"
    fi
  done
done

echo "==> Ad-hoc signing app bundle..."
codesign --force --deep --sign - "dist/UVR for Blind.app"

echo "==> Smoke testing frozen executable..."
"dist/UVR for Blind.app/Contents/MacOS/UVR for Blind" --help >/dev/null

echo "==> Packaging UVR-for-Blind-macOS-arm64.dmg..."
rm -rf dmg_stage
mkdir -p dmg_stage
cp -R "dist/UVR for Blind.app" dmg_stage/
ln -s /Applications dmg_stage/Applications
cat <<'EOF' > "dmg_stage/README-First-Launch.txt"
UVR for Blind (Unofficial macOS Accessibility Build - Apple Silicon)
====================================================================
1. Drag "UVR for Blind.app" into Applications.
2. Because this community build is ad-hoc signed (not notarized by Apple),
   run the following command once in Terminal before first launch:
     xattr -cr "/Applications/UVR for Blind.app"
   Or open System Settings -> Privacy & Security -> Open Anyway.
3. Accessibility highlights:
   - Full Tab / Shift+Tab navigation across all buttons, dropdowns, checkboxes,
     sliders, and dialogs (even if macOS Keyboard Navigation is off).
   - Native macOS menu bar (VO+M) and VoiceOver progress announcements.
   - Downloaded models are stored in ~/Library/Application Support/UVR/models.
EOF
hdiutil create -volname "UVR for Blind" -srcfolder dmg_stage -ov -format UDZO "UVR-for-Blind-macOS-arm64.dmg"

echo "==> Done! Output: $ROOT/UVR-for-Blind-macOS-arm64.dmg"
