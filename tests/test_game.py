"""Service-level integration tests that avoid mocking and use real data."""

from __future__ import annotations

import pytest

from app.services import GameManager
from app.services.Game import Manager


def test_manager_default_player_name():
    """New Manager instances should default to the canonical detective name."""
    manager = Manager()
    assert manager.user.username == "福尔摩斯"


def test_manager_visit_scene_uses_real_scene_file():
    """visit_scene should delegate to the real Scene object and return a list."""
    manager = Manager()
    hall_objects = manager.visit_scene("舞厅大厅")
    assert isinstance(hall_objects, list)
    # scene.json currently defines no explicit objects for these rooms
    assert hall_objects == []

    unknown_objects = manager.visit_scene("不存在的场景")
    assert unknown_objects == []


@pytest.mark.slow
def test_manager_chat_hits_builtin_dialogue():
    """
    Use a real NPC question to trigger the built-in dialogue path and avoid
    external LLM calls.
    """
    manager = Manager()
    # Give the player a valid non-testimony evidence they are allowed to use
    manager.user.has_evidence_others = ["001"]

    result = manager.chat(
        npc_name="DengDaLing",
        question="Rose是个怎样的人？",
        use_evidences=["001"],
    )

    assert result["response"]
    # Response text should match the real DengDaLing JSON description of Rose
    assert "人长得漂亮" in result["response"]


def test_game_manager_singleton_survives_api_calls(client):
    """The global GameManager singleton should be reused across API requests."""
    first_user = GameManager.user

    # Prepare the global user so chat validation passes
    GameManager.user.has_evidence_others = ["001"]
    payload = {
        "npc": "DengDaLing",
        "evidences": ["001"],
        "question": "Rose是个怎样的人？",
    }

    client.post("/api/chat", json=payload)
    client.post("/api/chat", json=payload)

    assert GameManager.user is first_user
    assert len(GameManager.user.action_log) == 2



