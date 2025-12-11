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
    result = manager.chat(
        npc_name="DengDaLing",
        question="Rose是个怎样的人？",
        use_evidences=["占位符证据"],
    )

    assert result["response"]
    assert "Rose" in result["response"]
    assert result["evidence"] == ["102"]


def test_game_manager_singleton_survives_api_calls(client):
    """The global GameManager singleton should be reused across API requests."""
    first_user = GameManager.user

    payload = {
        "npc": "DengDaLing",
        "evidences": ["anything"],
        "chat": "Rose是个怎样的人？",
    }

    client.post("/api/chat", json=payload)
    client.post("/api/chat", json=payload)

    assert GameManager.user is first_user
    assert len(GameManager.user.action_log) == 2



