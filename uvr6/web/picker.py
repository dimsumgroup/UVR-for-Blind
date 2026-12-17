"""Native macOS Finder file and folder pickers via osascript.

Using macOS's native Finder dialogs gives VoiceOver users 100% native accessibility and returns
real local paths directly without copying large WAV/FLAC files over HTTP. Non-macOS platforms
or cancelled dialogs return cleanly so the web UI can fall back to browser file upload or direct
path entry.
"""
from __future__ import annotations

import os
import subprocess
import sys


def _osascript(script: str, timeout: float = 300.0) -> tuple[bool, str, str]:
    if sys.platform != "darwin":
        return False, "", "Native Finder picker is only available on macOS."
    try:
        proc = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError:
        return False, "", "osascript was not found."
    except subprocess.TimeoutExpired:
        return False, "", "File picker timed out."
    except OSError as exc:
        return False, "", str(exc)

    if proc.returncode != 0:
        err = (proc.stderr or "").strip()
        # macOS AppleScript error -128 means the user clicked Cancel.
        if "-128" in err or "User canceled" in err or "User cancelled" in err:
            return True, "", ""
        return False, "", err or "Finder dialog failed."
    return True, (proc.stdout or "").strip(), ""


def pick_audio_files(prompt: str = "Select audio files for UVR for Blind") -> tuple[list[str], str]:
    """Open macOS Finder multi-file picker and return ``(paths, error)``."""
    safe_prompt = prompt.replace("\\", "\\\\").replace('"', '\\"')
    script = (
        'activate\n'
        f'set chosenFiles to choose file with prompt "{safe_prompt}" with multiple selections allowed\n'
        'set outLines to {}\n'
        'repeat with f in chosenFiles\n'
        '  set end of outLines to POSIX path of f\n'
        'end repeat\n'
        'set AppleScript\'s text item delimiters to linefeed\n'
        'return outLines as text\n'
    )
    ok, out, err = _osascript(script)
    if not ok:
        return [], err
    if not out:
        return [], ""
    paths = [line.strip() for line in out.splitlines() if line.strip() and os.path.exists(line.strip())]
    return paths, ""


def pick_single_audio_file(prompt: str = "Select an audio file for UVR for Blind") -> tuple[str, str]:
    """Open macOS Finder single-file picker and return ``(path, error)``."""
    safe_prompt = prompt.replace("\\", "\\\\").replace('"', '\\"')
    script = f'activate\nreturn POSIX path of (choose file with prompt "{safe_prompt}")'
    ok, out, err = _osascript(script)
    if not ok:
        return "", err
    path = out.strip()
    return (path if path and os.path.exists(path) else ""), ""


def pick_folder(prompt: str = "Select output folder for UVR for Blind") -> tuple[str, str]:
    """Open macOS Finder folder picker and return ``(folder_path, error)``."""
    safe_prompt = prompt.replace("\\", "\\\\").replace('"', '\\"')
    script = f'activate\nreturn POSIX path of (choose folder with prompt "{safe_prompt}")'
    ok, out, err = _osascript(script)
    if not ok:
        return "", err
    folder = out.strip()
    if len(folder) > 1 and folder.endswith("/"):
        folder = folder.rstrip("/")
    return folder, ""
