"""
Unit tests for Hint class - manages progressive hint system for players.
"""
import pytest
import json
from unittest.mock import patch, mock_open


class TestHintInitialization:
    """Tests for Hint object creation."""
    
    def test_hint_loads_from_json(self, sample_hints):
        """
        Side-note: Hint should properly load hints from JSON file.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            assert len(hint.hints) == 3
    
    def test_hint_handles_missing_hints_key(self):
        """
        Side-note: JSON without 'hints' key should result in empty list.
        """
        data = {"other_key": []}
        
        with patch('builtins.open', mock_open(read_data=json.dumps(data))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            assert hint.hints == []


class TestGetAvailableHints:
    """Tests for retrieving available hints based on player state."""
    
    def test_get_hints_matching_stage(self, sample_hints):
        """
        Side-note: Only hints for current stage should be returned.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Stage 1 hints
            available = hint.get_available_hints(
                stage=1,
                owned_evidences=[101, 102],  # Has trigger requirements
                used_hint_ids=[]
            )
            
            # Should include hints for stage 1
            hint_ids = [h["id"] for h in available]
            assert 1 in hint_ids  # Stage 1, requires [101, 102]
            assert 3 in hint_ids  # Stage 1, no requirements
            assert 2 not in hint_ids  # Stage 2
    
    def test_get_hints_filters_by_trigger(self, sample_hints):
        """
        Side-note: Hints should only appear if player has trigger evidence.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Without required evidence
            available = hint.get_available_hints(
                stage=1,
                owned_evidences=[],  # Missing 101, 102
                used_hint_ids=[]
            )
            
            hint_ids = [h["id"] for h in available]
            assert 1 not in hint_ids  # Requires [101, 102]
            assert 3 in hint_ids  # No requirements
    
    def test_get_hints_excludes_used(self, sample_hints):
        """
        Side-note: Already used hints should not appear again.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            available = hint.get_available_hints(
                stage=1,
                owned_evidences=[101, 102],
                used_hint_ids=[1]  # Already used hint 1
            )
            
            hint_ids = [h["id"] for h in available]
            assert 1 not in hint_ids  # Used
            assert 3 in hint_ids  # Not used
    
    def test_get_hints_none_available(self, sample_hints):
        """
        Side-note: Should return empty list when no hints match criteria.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            available = hint.get_available_hints(
                stage=99,  # Non-existent stage
                owned_evidences=[],
                used_hint_ids=[]
            )
            
            assert available == []
    
    def test_get_hints_with_subset_evidence(self, sample_hints):
        """
        Side-note: Hint should appear if owned_evidences is superset of trigger.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Player has MORE than required evidence
            available = hint.get_available_hints(
                stage=1,
                owned_evidences=[100, 101, 102, 103, 104],  # Superset
                used_hint_ids=[]
            )
            
            hint_ids = [h["id"] for h in available]
            assert 1 in hint_ids  # Requires only [101, 102]


class TestGetOneHint:
    """Tests for getting a single progressive hint."""
    
    def test_get_one_returns_first_available(self, sample_hints):
        """
        Side-note: get_one_hint returns first available hint for progressive reveal.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            result = hint.get_one_hint(
                stage=1,
                owned_evidences=[101, 102],
                used_hint_ids=[]
            )
            
            assert result is not None
            assert "text" in result
    
    def test_get_one_returns_none_when_empty(self, sample_hints):
        """
        Side-note: get_one_hint returns None when no hints available.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            result = hint.get_one_hint(
                stage=99,  # No hints for this stage
                owned_evidences=[],
                used_hint_ids=[]
            )
            
            assert result is None
    
    def test_get_one_progressive_reveal(self, sample_hints):
        """
        Side-note: Simulates getting hints one at a time, tracking used ones.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            used = []
            
            # Get first hint
            h1 = hint.get_one_hint(stage=1, owned_evidences=[101, 102], used_hint_ids=used)
            assert h1 is not None
            used.append(h1["id"])
            
            # Get second hint (should be different)
            h2 = hint.get_one_hint(stage=1, owned_evidences=[101, 102], used_hint_ids=used)
            if h2 is not None:
                assert h2["id"] != h1["id"]


class TestHintGameplayScenarios:
    """Tests simulating hint system usage during gameplay."""
    
    def test_progressive_hint_system(self):
        """
        Side-note: Tests the intended use case: player stuck, gets hints progressively.
        """
        hint_data = {
            "hints": [
                {"id": 1, "stage": 1, "trigger": [], "text": "第一个提示"},
                {"id": 2, "stage": 1, "trigger": [], "text": "第二个提示"},
                {"id": 3, "stage": 1, "trigger": [], "text": "第三个提示"},
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(hint_data))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            used_hints = []
            hints_received = []
            
            # Player requests hints multiple times
            for _ in range(4):
                h = hint.get_one_hint(stage=1, owned_evidences=[], used_hint_ids=used_hints)
                if h:
                    hints_received.append(h["text"])
                    used_hints.append(h["id"])
            
            # Should get 3 hints then None
            assert len(hints_received) == 3
            assert hint.get_one_hint(stage=1, owned_evidences=[], used_hint_ids=used_hints) is None
    
    def test_stage_specific_hints(self):
        """
        Side-note: Tests that hints change as player advances through stages.
        """
        hint_data = {
            "hints": [
                {"id": 1, "stage": 1, "trigger": [], "text": "Stage 1 hint"},
                {"id": 2, "stage": 2, "trigger": [], "text": "Stage 2 hint"},
                {"id": 3, "stage": 3, "trigger": [], "text": "Stage 3 hint"},
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(hint_data))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Stage 1
            h1 = hint.get_one_hint(stage=1, owned_evidences=[], used_hint_ids=[])
            assert "Stage 1" in h1["text"]
            
            # Progress to stage 2
            h2 = hint.get_one_hint(stage=2, owned_evidences=[], used_hint_ids=[])
            assert "Stage 2" in h2["text"]
    
    def test_evidence_unlocks_new_hints(self):
        """
        Side-note: Tests that collecting evidence unlocks more specific hints.
        """
        hint_data = {
            "hints": [
                {"id": 1, "stage": 1, "trigger": [], "text": "Generic hint"},
                {"id": 2, "stage": 1, "trigger": [101], "text": "Specific hint after evidence 101"},
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(hint_data))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Before evidence
            available_before = hint.get_available_hints(stage=1, owned_evidences=[], used_hint_ids=[])
            assert len(available_before) == 1
            assert available_before[0]["id"] == 1
            
            # After getting evidence
            available_after = hint.get_available_hints(stage=1, owned_evidences=[101], used_hint_ids=[])
            assert len(available_after) == 2


class TestHintEdgeCases:
    """Edge case tests for Hint functionality."""
    
    def test_hint_with_null_stage(self):
        """
        Side-note: Hints with null/None stage should match any stage.
        """
        hint_data = {
            "hints": [
                {"id": 1, "stage": None, "trigger": [], "text": "Universal hint"},
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(hint_data))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # Should appear in any stage
            for stage in [1, 2, 3, 99]:
                available = hint.get_available_hints(stage=stage, owned_evidences=[], used_hint_ids=[])
                assert len(available) == 1
    
    def test_empty_used_hint_ids_default(self, sample_hints):
        """
        Side-note: used_hint_ids defaults to None, should work same as empty list.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            # With None
            result_none = hint.get_available_hints(
                stage=1,
                owned_evidences=[101, 102],
                used_hint_ids=None
            )
            
            # With empty list
            result_empty = hint.get_available_hints(
                stage=1,
                owned_evidences=[101, 102],
                used_hint_ids=[]
            )
            
            assert len(result_none) == len(result_empty)
    
    def test_hint_iterable_evidence(self, sample_hints):
        """
        Side-note: owned_evidences should accept any iterable (list, set, tuple).
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_hints))):
            from app.services.Hint import Hint
            hint = Hint("fake_path.json")
            
            evidence_set = {101, 102}
            evidence_tuple = (101, 102)
            evidence_list = [101, 102]
            
            result_set = hint.get_available_hints(stage=1, owned_evidences=evidence_set, used_hint_ids=[])
            result_tuple = hint.get_available_hints(stage=1, owned_evidences=evidence_tuple, used_hint_ids=[])
            result_list = hint.get_available_hints(stage=1, owned_evidences=evidence_list, used_hint_ids=[])
            
            # All should return same results
            assert len(result_set) == len(result_tuple) == len(result_list)

