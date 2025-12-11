"""
Unit tests for User class - manages player state, evidence, and action logging.
"""
import pytest
import json
from unittest.mock import patch, mock_open


class TestUserInitialization:
    """Tests for User object creation."""
    
    def test_user_basic_init(self):
        """
        Side-note: Verifies User initializes with empty evidence lists 
        and action log.
        """
        from app.services.User import User
        user = User("福尔摩斯")
        
        assert user.username == "福尔摩斯"
        assert user.has_evidence_testimony == []
        assert user.has_evidence_others == []
        assert user.action_log == []
    
    def test_user_with_custom_name(self):
        """
        Side-note: Tests User can be created with any username.
        """
        from app.services.User import User
        user = User("自定义侦探名")
        
        assert user.username == "自定义侦探名"


class TestUserCheck:
    """Tests for evidence checking functionality."""
    
    def test_check_returns_empty_when_all_evidence_present(self):
        """
        Side-note: When user has all required evidence, check() should 
        return an empty list (no missing evidence).
        """
        from app.services.User import User
        user = User("Test")
        user.has_evidence_testimony = ["101", "102", "103"]
        user.has_evidence_others = ["001", "002"]
        
        # All these should be found
        missing = user.check(["101", "102", "001"])
        assert missing == []
    
    def test_check_returns_missing_evidence(self):
        """
        Side-note: When user lacks some evidence, check() should return
        the list of missing evidence IDs.
        """
        from app.services.User import User
        user = User("Test")
        user.has_evidence_testimony = ["101"]
        user.has_evidence_others = ["001"]
        
        missing = user.check(["101", "102", "999"])
        assert set(missing) == {"102", "999"}
    
    def test_check_empty_requirement(self):
        """
        Side-note: Checking against empty list should always return empty.
        """
        from app.services.User import User
        user = User("Test")
        
        missing = user.check([])
        assert missing == []
    
    def test_check_searches_both_evidence_types(self):
        """
        Side-note: Evidence can be in either testimony or others list;
        check() should search both.
        """
        from app.services.User import User
        user = User("Test")
        user.has_evidence_testimony = ["testimony_1"]
        user.has_evidence_others = ["other_1"]
        
        # Should find both types
        missing = user.check(["testimony_1", "other_1"])
        assert missing == []


class TestUserSave:
    """Tests for saving user actions and updating evidence."""
    
    def test_save_adds_to_action_log(self):
        """
        Side-note: Every save() call should create an entry in action_log
        with sequential action_id.
        """
        from app.services.User import User
        user = User("Test")
        
        user.save(text_ques="问题1", text_answ="回答1")
        user.save(text_ques="问题2", text_answ="回答2")
        
        assert len(user.action_log) == 2
        assert user.action_log[0]["action_id"] == 0
        assert user.action_log[1]["action_id"] == 1
        assert user.action_log[0]["text_ques"] == "问题1"
    
    def test_save_adds_testimony_evidence(self):
        """
        Side-note: Tests that new_evidence_testimony kwarg adds evidence
        to the testimony list without duplicates.
        """
        from app.services.User import User
        user = User("Test")
        
        user.save(new_evidence_testimony=["101", "102"])
        assert "101" in user.has_evidence_testimony
        assert "102" in user.has_evidence_testimony
        
        # Adding same evidence again should not duplicate
        user.save(new_evidence_testimony=["101", "103"])
        assert user.has_evidence_testimony.count("101") == 1
        assert "103" in user.has_evidence_testimony
    
    def test_save_adds_other_evidence(self):
        """
        Side-note: Tests that new_evidence_others kwarg adds evidence
        to the others list without duplicates.
        """
        from app.services.User import User
        user = User("Test")
        
        user.save(new_evidence_others=["001", "002"])
        assert "001" in user.has_evidence_others
        
        user.save(new_evidence_others=["001"])  # Duplicate
        assert user.has_evidence_others.count("001") == 1
    
    def test_save_records_conversation_details(self):
        """
        Side-note: Tests saving full conversation context including
        NPC name, question, answer, and shown evidence.
        """
        from app.services.User import User
        user = User("Test")
        
        result = user.save(
            npc="范敏敏",
            text_ques="你和Rose吵架了吗？",
            text_answ="是的，她先动的手。",
            show_evidence=["205", "206"]
        )
        
        assert result is True
        entry = user.action_log[0]
        assert entry["npc"] == "范敏敏"
        assert entry["text_ques"] == "你和Rose吵架了吗？"
        assert entry["text_answ"] == "是的，她先动的手。"
        assert entry["show_evidence"] == ["205", "206"]
    
    def test_save_returns_true(self):
        """
        Side-note: save() should always return True to indicate success.
        """
        from app.services.User import User
        user = User("Test")
        
        result = user.save()
        assert result is True


class TestUserReplay:
    """Tests for action log retrieval."""
    
    def test_replay_returns_empty_for_new_user(self):
        """
        Side-note: New user with no actions should have empty replay.
        """
        from app.services.User import User
        user = User("Test")
        
        log = user.replay()
        assert log == []
    
    def test_replay_returns_all_actions_in_order(self):
        """
        Side-note: replay() should return actions in chronological order
        as they were recorded.
        """
        from app.services.User import User
        user = User("Test")
        
        user.save(action="first")
        user.save(action="second")
        user.save(action="third")
        
        log = user.replay()
        assert len(log) == 3
        assert log[0]["action"] == "first"
        assert log[1]["action"] == "second"
        assert log[2]["action"] == "third"
    
    def test_replay_preserves_all_entry_data(self):
        """
        Side-note: replay() should preserve all kwargs passed to save().
        """
        from app.services.User import User
        user = User("Test")
        
        user.save(
            npc="NPC1",
            text_ques="Q",
            text_answ="A",
            new_evidence_testimony=["101"],
            custom_field="custom_value"
        )
        
        log = user.replay()
        entry = log[0]
        assert entry["npc"] == "NPC1"
        assert entry["new_evidence_testimony"] == ["101"]
        assert entry["custom_field"] == "custom_value"


class TestUserCountAchievements:
    """Tests for achievement counting functionality."""
    
    def test_count_achievements_with_achievements(self):
        """
        Side-note: Tests counting achievements when user has some achievement
        evidence in their testimony list.
        """
        from app.services.User import User
        user = User("Test")
        
        achievements_data = {
            "achievements": {
                "achievement_1": {"name": "First Discovery"},
                "achievement_2": {"name": "Second Discovery"}
            }
        }
        
        user.has_evidence_testimony = ["achievement_1", "other_evidence"]
        
        with patch('builtins.open', mock_open(read_data=json.dumps(achievements_data))):
            count = user.count_achievements()
            assert count == 1
    
    def test_count_achievements_with_none(self):
        """
        Side-note: Tests that count is 0 when user has no achievement evidence.
        """
        from app.services.User import User
        user = User("Test")
        
        achievements_data = {
            "achievements": {
                "achievement_1": {},
                "achievement_2": {}
            }
        }
        
        user.has_evidence_testimony = ["non_achievement_evidence"]
        
        with patch('builtins.open', mock_open(read_data=json.dumps(achievements_data))):
            count = user.count_achievements()
            assert count == 0
    
    def test_count_achievements_all_unlocked(self):
        """
        Side-note: Tests counting when user has unlocked all achievements.
        """
        from app.services.User import User
        user = User("Test")
        
        achievements_data = {
            "achievements": {
                "ach_1": {},
                "ach_2": {},
                "ach_3": {}
            }
        }
        
        user.has_evidence_testimony = ["ach_1", "ach_2", "ach_3", "extra"]
        
        with patch('builtins.open', mock_open(read_data=json.dumps(achievements_data))):
            count = user.count_achievements()
            assert count == 3


class TestUserGameplayScenarios:
    """Integration-style tests simulating game progression."""
    
    def test_player_progression_through_investigation(self):
        """
        Side-note: Simulates a player's investigation flow:
        1. Get initial memories
        2. Talk to NPCs and collect testimonies
        3. Unlock new evidence through conversations
        """
        from app.services.User import User
        user = User("侦探")
        
        # Step 1: Initial scene investigation
        user.save(
            new_evidence_others=["001", "002", "003"],
            action="initial_scene_check"
        )
        assert len(user.has_evidence_others) == 3
        
        # Step 2: Talk to first NPC
        user.save(
            npc="萧定昂",
            text_ques="Rose是什么样的人？",
            text_answ="她平常尖酸刻薄。",
            new_evidence_testimony=["101"],
            show_evidence=[]
        )
        assert "101" in user.has_evidence_testimony
        
        # Step 3: Talk with evidence presentation
        user.save(
            npc="范敏敏",
            text_ques="你和Rose吵架了？",
            text_answ="是她先动的手！",
            show_evidence=["101"],
            new_evidence_testimony=["307"]
        )
        
        # Verify full state
        assert len(user.action_log) == 3
        assert "307" in user.has_evidence_testimony
    
    def test_evidence_check_for_dialogue_unlock(self):
        """
        Side-note: Tests the pattern of checking evidence requirements
        before presenting dialogue options to player.
        """
        from app.services.User import User
        user = User("侦探")
        
        # Required evidence for a key dialogue: ["501", "504"]
        required = ["501", "504"]
        
        # Initially missing both
        missing = user.check(required)
        assert len(missing) == 2
        
        # Get first evidence
        user.save(new_evidence_testimony=["501"])
        missing = user.check(required)
        assert missing == ["504"]
        
        # Get second evidence
        user.save(new_evidence_testimony=["504"])
        missing = user.check(required)
        assert missing == []  # Now can access the dialogue


class TestUserEdgeCases:
    """Edge case tests for User functionality."""
    
    def test_save_with_no_arguments(self):
        """
        Side-note: save() with no arguments should still create a log entry.
        """
        from app.services.User import User
        user = User("Test")
        
        user.save()
        
        assert len(user.action_log) == 1
        assert user.action_log[0]["action_id"] == 0
    
    def test_check_with_none_values(self):
        """
        Side-note: Tests behavior when evidence lists might contain None.
        """
        from app.services.User import User
        user = User("Test")
        user.has_evidence_testimony = ["101", None]  # Edge case
        
        # Should handle gracefully
        missing = user.check(["101"])
        assert missing == []
    
    def test_large_action_log(self):
        """
        Side-note: Tests that action log can handle many entries
        without performance issues.
        """
        from app.services.User import User
        user = User("Test")
        
        for i in range(1000):
            user.save(action_number=i)
        
        assert len(user.action_log) == 1000
        assert user.action_log[999]["action_id"] == 999
        
        log = user.replay()
        assert len(log) == 1000


class TestUserEvidenceViews:
    """Tests for pagination and evidence view helpers using a small fake index."""

    def test_get_testimony_page_uses_all_evidence_index(self):
        from app.services.User import User

        user = User("Test")
        # Inject a tiny in-memory evidence index instead of relying on the JSON shape
        user.all_evidence = {
            "101": {"name": "证言A", "type": "证言", "series": 1, "ifAchivementTrigger": False},
            "102": {"name": "证言B", "type": "证言", "series": 1, "ifAchivementTrigger": False},
        }
        user.has_evidence_testimony = ["101", "102"]

        page = user.get_testimony_page(page=1, page_size=1)
        assert page["page"] == 1
        assert page["page_size"] == 1
        assert page["total"] == 2
        assert page["total_pages"] == 2
        assert len(page["items"]) == 1
        assert page["items"][0]["id"] in {"101", "102"}

    def test_get_other_evidences_returns_summarised_list(self):
        from app.services.User import User

        user = User("Test")
        user.all_evidence = {
            "001": {
                "name": "物证A",
                "type": "物证",
                "series": "S1",
                "content": "内容A",
            },
            "002": {
                "name": "物证B",
                "type": "物证",
                "series": "S2",
                "content": "内容B",
            },
        }
        user.has_evidence_others = ["001", "002"]

        others = user.get_other_evidences()
        assert {e["id"] for e in others} == {"001", "002"}
        assert all("series" in e and "content" in e for e in others)

