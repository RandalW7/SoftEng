"""Integration tests for the Scene class using real scene.json data."""

from __future__ import annotations

from pathlib import Path

from app.services.Scene import Scene


DATA_ROOT = Path(__file__).resolve().parent.parent / "data"


def test_scene_loads_real_file():
    """Scene should load all scene definitions from the real JSON file."""
    scene = Scene(str(DATA_ROOT / "scene.json"))
    assert "舞厅大厅" in scene.scenes_by_name
    assert "准备室" in scene.scenes_by_name
    assert all("description" in s for s in scene.scenes_by_name.values())


def test_object_returns_empty_when_not_defined():
    """Known scenes without explicit objects and unknown scenes return []."""
    scene = Scene(str(DATA_ROOT / "scene.json"))

    hall_objects = scene.object("舞厅大厅")
    prepare_objects = scene.object("准备室")
    missing_objects = scene.object("未知场景")

    assert hall_objects == []
    assert prepare_objects == []
    assert missing_objects == []



