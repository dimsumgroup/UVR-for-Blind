"""Tests for frozen macOS bundle path resolution in uvr6.paths."""
from __future__ import annotations

import sys
from pathlib import Path

from uvr6 import paths as paths_mod


def test_frozen_macos_models_dir_defaults_to_user_data_dir(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(paths_mod, "IS_MACOS", True)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.delenv("UVR_MODELS_DIR", raising=False)

    base = tmp_path / "App.app" / "Contents" / "Frameworks"
    user_data = tmp_path / "Application Support" / "UVR"
    p = paths_mod.AppPaths(base_dir=base, user_data_dir=user_data)

    assert p.models_dir == user_data / "models"


def test_frozen_macos_models_dir_respects_env_override(monkeypatch, tmp_path: Path) -> None:
    custom = tmp_path / "external_models"
    monkeypatch.setattr(paths_mod, "IS_MACOS", True)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("UVR_MODELS_DIR", str(custom))

    p = paths_mod.AppPaths(base_dir=tmp_path / "bundle", user_data_dir=tmp_path / "data")
    assert p.models_dir == custom


def test_non_frozen_models_dir_defaults_to_base_dir(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(paths_mod, "IS_MACOS", True)
    monkeypatch.setattr(sys, "frozen", False, raising=False)
    monkeypatch.delenv("UVR_MODELS_DIR", raising=False)

    base = tmp_path / "repo"
    p = paths_mod.AppPaths(base_dir=base, user_data_dir=tmp_path / "data")
    assert p.models_dir == base / "models"
