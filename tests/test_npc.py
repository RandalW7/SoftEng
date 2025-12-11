"""Integration tests for real NPC objects and dialogue data."""

from __future__ import annotations

import pytest

from app.services.NPC import NPCs


def test_npc_builder_loads_all_characters():
    """The NPC builder should expose all configured characters from JSON."""
    assert len(NPCs) >= 7
    assert {"FanMinMin", "DengDaLing", "CuiAnYan"}.issubset(NPCs.keys())
    assert all(hasattr(npc, "_dialogues") for npc in NPCs.values())


@pytest.mark.slow
def test_match_builtin_response_with_exact_question():
    """A known question should hit DengDaLing's builtin dialogues."""
    npc = NPCs["DengDaLing"]
    question = "Rose是个怎样的人？"
    result = npc._match_builtin_response(question, [])
    assert result is not None
    dialogue = npc._dialogues[result]
    # The reply content is defined in DengDaLing.json
    assert "人长得漂亮" in dialogue["response"]["reply"]


@pytest.mark.slow
def test_chat_returns_builtin_reply_and_unlocks_evidence():
    """npc.chat should return the builtin reply and correct unlock list."""
    npc = NPCs["DengDaLing"]
    unlocked, reply = npc.chat(["占位符"], "Rose是个怎样的人？")
    assert "人长得漂亮" in reply
    assert unlocked == ["102"]


def test_reveal_sets_hidden_flag():
    """reveal() should unhide NPCs when called."""
    npc = NPCs["XiaoDingGang"]
    npc.is_hidden = True
    npc.reveal()
    assert npc.is_hidden is False



