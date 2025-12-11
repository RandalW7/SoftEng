"""Integration tests for the real hint configuration file.

These tests intentionally use the real JSON under ``agentbackend/data`` and
exercise the public ``Hint`` API without mocking, to mirror how hints are used
in the running game.
"""

from __future__ import annotations

from pathlib import Path

from app.services.Hint import Hint


# In the backend project layout the JSON lives in ``agentbackend/data``.
DATA_ROOT = Path(__file__).resolve().parent.parent / "data"


def test_hint_loads_real_json():
    """Hint should load all configured hint entries from the real file."""
    hint = Hint(str(DATA_ROOT / "hint.json"))
    assert len(hint.hints) == 3
    assert {h["id"] for h in hint.hints} == {1, 2, 3}


def test_get_available_hints_respects_stage_and_trigger_strings():
    """Owned evidences and stage should filter hints exactly as configured."""
    hint = Hint(str(DATA_ROOT / "hint.json"))

    # Stage 1 needs to satisfy the string trigger characters
    stage1_owned = set("长时间无操作")
    available_stage1 = hint.get_available_hints(
        stage=1, owned_evidences=stage1_owned, used_hint_ids=[]
    )
    ids_stage1 = {h["id"] for h in available_stage1}
    assert 1 in ids_stage1

    # Stage 3 trigger is another string; supply its characters to satisfy subset logic
    stage3_owned = set("获得evidence_303但未访问范敏敏")
    available_stage3 = hint.get_available_hints(
        stage=3, owned_evidences=stage3_owned, used_hint_ids=[]
    )
    ids_stage3 = {h["id"] for h in available_stage3}
    assert 2 in ids_stage3


def test_get_available_hints_excludes_used_ids():
    """Hints already used by the player should be filtered out."""
    hint = Hint(str(DATA_ROOT / "hint.json"))
    stage1_owned = set("长时间无操作")

    all_available = hint.get_available_hints(
        stage=1, owned_evidences=stage1_owned, used_hint_ids=[]
    )
    assert all_available, "Expected at least one available hint at stage 1"
    first_id = all_available[0]["id"]

    # Mark the first hint as already used; it should disappear from results
    remaining = hint.get_available_hints(
        stage=1, owned_evidences=stage1_owned, used_hint_ids=[first_id]
    )
    assert all(h["id"] != first_id for h in remaining)


def test_get_one_hint_returns_first_available():
    """get_one_hint should return the first available hint or None."""
    hint = Hint(str(DATA_ROOT / "hint.json"))
    stage1_owned = set("长时间无操作")
    result = hint.get_one_hint(
        stage=1, owned_evidences=stage1_owned, used_hint_ids=[]
    )
    assert result is not None
    assert "text" in result



