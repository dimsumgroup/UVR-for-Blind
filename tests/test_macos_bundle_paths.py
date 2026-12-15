"""Tests for macOS frozen .app bundle model path resolution."""
from __future__ import annotations

import sys
from pathlib import Path

from uvr6 import paths as paths_mod


def test_frozen_macos_defaults_models_dir_to_user_data_dir(monkeypatch, tmp_path):
    monkeypatch.delenv("UVR_MODELS_DIR", raising=False)
    monkeypatch.setattr(paths_mod, "IS_MACOS", True)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path / "App.app" / "Contents" / "Frameworks"), raising=False)

    user_dir = tmp_path / "Application Support" / "UVR"
    p = paths_mod.AppPaths(user_data_dir=user_dir)
    assert p.models_dir == user_dir / "models"


def test_frozen_macos_respects_uvr_models_dir_env(monkeypatch, tmp_path):
    custom = tmp_path / "custom_models"
    monkeypatch.setenv("UVR_MODELS_DIR", str(custom))
    monkeypatch.setattr(paths_mod, "IS_MACOS", True)
    monkeypatch.setattr(sys, "frozen", True, raising=False)

    p = paths_mod.AppPaths(user_data_dir=tmp_path / "user")
    assert p.models_dir == Path(custom)
