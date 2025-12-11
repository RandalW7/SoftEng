"""Integration-style tests that hit the real Flask blueprints."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from app.services import GameManager
from app.services.NPC import NPCs


def test_root_endpoint_returns_hello_world(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Hello, World!" in resp.data


def test_npc_listing_uses_real_builder(client):
    resp = client.get("/api/npc")
    assert resp.status_code == 200
    data = resp.get_json()

    # Endpoint only returns currently visible NPCs (hidden ones like catgirl are excluded)
    visible = GameManager.show_npcs()
    assert set(data) == set(visible)
    assert "catgirl" not in data


@pytest.mark.slow
def test_chat_hits_builtin_dialogue_without_mocking(client):
    """
    Use a known question from the real JSON so the builtin matcher is hit
    and no external LLM call is required.
    """
    # Use a real evidence ID that is classified as a non-testimony clue
    GameManager.user.has_evidence_others = ["001"]
    payload = {
        "npc": "DengDaLing",
        "evidences": ["001"],
        "question": "Rose是个怎样的人？",
    }

    resp = client.post("/api/chat", json=payload)
    assert resp.status_code == 200
    body = resp.get_json()

    assert "response" in body
    # The reply text comes from the real JSON and describes Rose positively
    assert "人长得漂亮" in body["response"]

    # The singleton user should record the save call in its action log
    assert len(GameManager.user.action_log) == 1
    last_entry = GameManager.user.action_log[-1]
    assert last_entry["new_evidence_testimony"] == ["102"]


def test_evidence_endpoints_return_consistent_shape_for_new_player(client):
    """A fresh GameManager user should see empty evidence collections."""
    resp_testimony = client.get("/api/evidence/testimony?page=1&page_size=5")
    assert resp_testimony.status_code == 200
    testimony = resp_testimony.get_json()
    assert testimony["page"] == 1
    assert testimony["page_size"] == 5
    assert testimony["total"] == 0
    assert testimony["items"] == []

    resp_others = client.get("/api/evidence/others")
    assert resp_others.status_code == 200
    others = resp_others.get_json()
    assert "evidences" in others
    assert isinstance(others["evidences"], list)
    assert others["evidences"] == []


def test_stage_marks_reflect_npc_question_marks(client):
    resp = client.get("/api/stage/marks")
    assert resp.status_code == 200
    marks = resp.get_json()

    # Should have a flag for every NPC object
    assert set(marks.keys()) == set(NPCs.keys())
    assert all(isinstance(val, bool) for val in marks.values())


def test_chat_uses_llm_fallback_when_no_builtin_match(client):
    """
    When builtin matching fails, the endpoint should call the NPC's LLM path
    (patched here to avoid real network calls) and still return a response.
    """
    # Prepare user state so GameManager.chat validation passes
    GameManager.user.has_evidence_others = ["001"]
    payload = {
        "npc": "DengDaLing",
        "evidences": ["001"],
        "question": "这是一个不在预设里的问题？",
    }

    npc = GameManager.npclist["DengDaLing"]

    with patch.object(npc, "_match_builtin_response", return_value=None), patch.object(
        npc, "_call_api", return_value="LLM回答"
    ) as mock_call:
        resp = client.post("/api/chat", json=payload)

    assert resp.status_code == 200
    body = resp.get_json()
    assert body["response"] == "LLM回答"
    # LLM should have been called at least once
    assert mock_call.call_count >= 1


def test_chat_retries_llm_up_to_three_times(client):
    """
    If the LLM call keeps failing, the view should retry up to 3 times and
    eventually fall back to an empty 200 OK response.
    """
    GameManager.user.has_evidence_others = ["001"]
    payload = {
        "npc": "DengDaLing",
        "evidences": ["001"],
        "question": "触发LLM失败重试",
    }

    npc = GameManager.npclist["DengDaLing"]

    with patch.object(npc, "_match_builtin_response", return_value=None), patch.object(
        npc, "_call_api", side_effect=Exception("Network error")
    ) as mock_call:
        resp = client.post("/api/chat", json=payload)

    # Even after failures the endpoint should respond (with empty body)
    assert resp.status_code == 200
    # View loops at most 3 times
    assert mock_call.call_count == 3


def test_answer_endpoint_uses_judger_and_returns_shape(client):
    """
    /api/answer should delegate to the judge_answer helper and surface its
    boolean tuple as a JSON object with three fields.
    """
    payload = {
        "murderer": "崔安彦",
        "motivation": "误认为邓达岭对Rose有意，为扫清障碍谋划除掉Rose。",
        "method": "毒杀",
    }

    # Patch the judge_answer function used inside GameManager.end_game
    with patch("app.services.Game.judge_answer", return_value=(True, False, True)) as mock_judge:
        resp = client.post("/api/answer", json=payload)

    assert resp.status_code == 200
    body = resp.get_json()
    assert body == {"murderer": True, "motivation": False, "method": True}
    mock_judge.assert_called_once_with(**payload)


