"""
Unit tests for Scene class - manages game scenes and interactive objects.
"""
import pytest
import json
import tempfile
import os
from unittest.mock import patch, mock_open


class TestSceneInitialization:
    """Tests for Scene object creation and JSON loading."""
    
    def test_scene_loads_from_json(self, sample_scenes):
        """
        Side-note: Scene should properly load and parse scene.json file.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            assert len(scene.scenes_by_name) == 2
            assert "舞厅大厅" in scene.scenes_by_name
            assert "准备室" in scene.scenes_by_name
    
    def test_scene_indexes_by_name(self, sample_scenes):
        """
        Side-note: Scenes should be accessible via name-based dictionary lookup.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            hall = scene.scenes_by_name["舞厅大厅"]
            assert hall["id"] == 0
            assert hall["time"] == "19:00"
    
    def test_scene_handles_missing_name(self):
        """
        Side-note: Scenes without 'name' field should be skipped during loading.
        """
        data = {
            "scenes": [
                {"id": 0, "description": "No name scene"},  # Missing name
                {"id": 1, "name": "Named Scene", "description": "Has name"}
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(data))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            assert len(scene.scenes_by_name) == 1
            assert "Named Scene" in scene.scenes_by_name
    
    def test_scene_handles_empty_scenes_list(self):
        """
        Side-note: Empty scenes array should result in empty dictionary.
        """
        data = {"scenes": []}
        
        with patch('builtins.open', mock_open(read_data=json.dumps(data))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            assert scene.scenes_by_name == {}


class TestSceneObject:
    """Tests for the object() method that retrieves scene objects."""
    
    def test_object_returns_scene_objects(self, sample_scenes):
        """
        Side-note: object() should return list of interactive objects in a scene.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            objects = scene.object("舞厅大厅")
            
            assert len(objects) == 2
            assert objects[0]["id"] == "obj1"
            assert objects[0]["label"] == "舞台"
    
    def test_object_returns_empty_for_unknown_scene(self, sample_scenes):
        """
        Side-note: Unknown scene names should return empty list, not error.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            objects = scene.object("不存在的场景")
            
            assert objects == []
    
    def test_object_returns_empty_for_scene_without_objects(self):
        """
        Side-note: Scenes without objects array should return empty list.
        """
        data = {
            "scenes": [
                {"name": "Empty Scene", "description": "No objects here"}
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(data))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            objects = scene.object("Empty Scene")
            assert objects == []
    
    def test_object_includes_evidence_links(self, sample_scenes):
        """
        Side-note: Scene objects should include evidence IDs for unlock triggers.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            objects = scene.object("准备室")
            
            # Objects should have evidence associations
            wardrobe = next(obj for obj in objects if obj["label"] == "衣柜")
            assert wardrobe["evidence"] == "303"


class TestSceneGameplayScenarios:
    """Tests simulating scene exploration gameplay."""
    
    def test_explore_crime_scene(self, sample_scenes):
        """
        Side-note: Simulates player exploring the crime scene (准备室).
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            # Player enters crime scene
            objects = scene.object("准备室")
            
            # Should find interactive objects
            labels = [obj["label"] for obj in objects]
            assert "衣柜" in labels
            assert "窗台" in labels
            
            # Each object can unlock evidence
            evidence_ids = [obj["evidence"] for obj in objects if obj["evidence"]]
            assert "303" in evidence_ids
            assert "304" in evidence_ids
    
    def test_scene_progression(self, sample_scenes):
        """
        Side-note: Tests navigating between different scenes.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            # Start in main hall
            hall_objects = scene.object("舞厅大厅")
            assert len(hall_objects) > 0
            
            # Move to crime scene
            crime_objects = scene.object("准备室")
            assert len(crime_objects) > 0
            
            # Scenes should be independent
            assert hall_objects != crime_objects


class TestSceneEdgeCases:
    """Edge case tests for Scene functionality."""
    
    def test_scene_with_real_file(self, tmp_path):
        """
        Side-note: Tests Scene loading with actual file I/O.
        """
        scene_data = {
            "scenes": [
                {
                    "name": "Test Scene",
                    "objects": [{"id": "1", "label": "Test Object"}]
                }
            ]
        }
        
        scene_file = tmp_path / "test_scene.json"
        scene_file.write_text(json.dumps(scene_data), encoding='utf-8')
        
        from app.services.Scene import Scene
        scene = Scene(str(scene_file))
        
        objects = scene.object("Test Scene")
        assert len(objects) == 1
        assert objects[0]["label"] == "Test Object"
    
    def test_scene_with_unicode_names(self):
        """
        Side-note: Scene names with Chinese characters should work correctly.
        """
        data = {
            "scenes": [
                {"name": "舞厅大厅", "objects": []},
                {"name": "准备室", "objects": []},
                {"name": "后台走廊", "objects": []}
            ]
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(data))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            assert "舞厅大厅" in scene.scenes_by_name
            assert "准备室" in scene.scenes_by_name
            assert "后台走廊" in scene.scenes_by_name
    
    def test_scene_preserves_all_metadata(self, sample_scenes):
        """
        Side-note: Scene objects should preserve all metadata fields.
        """
        with patch('builtins.open', mock_open(read_data=json.dumps(sample_scenes))):
            from app.services.Scene import Scene
            scene = Scene("fake_path.json")
            
            hall = scene.scenes_by_name["舞厅大厅"]
            
            # All fields should be preserved
            assert "id" in hall
            assert "name" in hall
            assert "time" in hall
            assert "description" in hall
            assert "triggers" in hall

