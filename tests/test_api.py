"""
Unit tests for API routes - Flask endpoints for game interaction.
"""
import pytest
import json
from unittest.mock import MagicMock, patch


class TestChatEndpoint:
    """Tests for the /api/chat POST endpoint."""
    
    def test_chat_endpoint_success(self):
        """
        Side-note: Valid chat request should return NPC response JSON.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = 0
        mock_npc._dialogues = [
            {"response": {"reply": "Test response", "unlock": []}}
        ]
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager') as mock_manager:
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat', 
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": "Hello?"
                        },
                        content_type='application/json'
                    )
                    
                    assert response.status_code == 200
                    data = json.loads(response.data)
                    assert "response" in data
    
    def test_chat_endpoint_builtin_match(self):
        """
        Side-note: When builtin dialogue matches, should return its reply.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = 0
        mock_npc._dialogues = [
            {"response": {"reply": "Builtin reply!", "unlock": ["101"]}}
        ]
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager') as mock_manager:
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": "Test question"
                        },
                        content_type='application/json'
                    )
                    
                    data = json.loads(response.data)
                    assert data["response"] == "Builtin reply!"
    
    def test_chat_endpoint_llm_fallback(self):
        """
        Side-note: When no builtin matches, should call LLM API.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = None
        mock_npc._call_api.return_value = "LLM response"
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": "Random question"
                        },
                        content_type='application/json'
                    )
                    
                    data = json.loads(response.data)
                    assert data["response"] == "LLM response"
    
    def test_chat_endpoint_saves_evidence(self):
        """
        Side-note: Successful builtin match should save unlocked evidence to user.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = 0
        mock_npc._dialogues = [
            {"response": {"reply": "Got it!", "unlock": ["new_evidence"]}}
        ]
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager') as mock_manager:
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": "Question"
                        },
                        content_type='application/json'
                    )
                    
                    # Verify save was called with new evidence
                    mock_manager.user.save.assert_called_once()
                    call_kwargs = mock_manager.user.save.call_args[1]
                    assert call_kwargs["new_evidence"] == ["new_evidence"]
    
    def test_chat_endpoint_with_evidences(self):
        """
        Side-note: Evidence list from request should be passed to NPC matching.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = 0
        mock_npc._dialogues = [
            {"response": {"reply": "Evidence-based reply", "unlock": []}}
        ]
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": ["101", "102"],
                            "chat": "I have evidence!"
                        },
                        content_type='application/json'
                    )
                    
                    # Verify evidences were passed to matching
                    mock_npc._match_builtin_response.assert_called_once()
                    call_args = mock_npc._match_builtin_response.call_args[0]
                    assert "I have evidence!" in call_args
                    assert ["101", "102"] in call_args
    
    def test_chat_endpoint_retries_on_error(self):
        """
        Side-note: Should retry LLM call up to 3 times on failure.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = None
        mock_npc._call_api.side_effect = [
            Exception("Error 1"),
            Exception("Error 2"),
            "Success on third try"
        ]
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": "Question"
                        },
                        content_type='application/json'
                    )
                    
                    data = json.loads(response.data)
                    assert data["response"] == "Success on third try"


class TestMainRoutes:
    """Tests for main blueprint routes."""
    
    def test_hello_world_endpoint(self):
        """
        Side-note: Root endpoint should return hello world message.
        """
        from flask import Flask
        from app.routers.main import main_bp
        
        app = Flask(__name__)
        app.register_blueprint(main_bp)
        
        with app.test_client() as client:
            response = client.get('/')
            
            assert response.status_code == 200
            assert b"Hello, World!" in response.data


class TestAPIEdgeCases:
    """Edge case tests for API endpoints."""
    
    def test_chat_missing_npc_field(self):
        """
        Side-note: Request without 'npc' field should cause error.
        """
        with patch('app.routers.api.NPCs', {}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "evidences": [],
                            "chat": "Hello?"
                        },
                        content_type='application/json'
                    )
                    
                    # Should fail due to KeyError
                    assert response.status_code >= 400
    
    def test_chat_empty_question(self):
        """
        Side-note: Empty chat content should still be processed.
        """
        mock_npc = MagicMock()
        mock_npc._match_builtin_response.return_value = None
        mock_npc._call_api.return_value = "Empty question response"
        
        with patch('app.routers.api.NPCs', {"TestNPC": mock_npc}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "npc": "TestNPC",
                            "evidences": [],
                            "chat": ""
                        },
                        content_type='application/json'
                    )
                    
                    assert response.status_code == 200
    
    def test_chat_unknown_npc(self):
        """
        Side-note: Request with unknown NPC name should cause KeyError.
        """
        with patch('app.routers.api.NPCs', {"KnownNPC": MagicMock()}):
            with patch('app.routers.api.GameManager'):
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    response = client.post('/api/chat',
                        json={
                            "npc": "UnknownNPC",
                            "evidences": [],
                            "chat": "Hello?"
                        },
                        content_type='application/json'
                    )
                    
                    # Should fail due to KeyError
                    assert response.status_code >= 400


class TestAPIIntegrationScenarios:
    """Integration-style API tests."""
    
    def test_interrogation_conversation_flow(self):
        """
        Side-note: Tests a multi-turn interrogation via API:
        1. Initial question (no evidence)
        2. Follow-up with evidence
        """
        mock_npc = MagicMock()
        mock_npc._dialogues = [
            {"response": {"reply": "I don't know", "unlock": []}},
            {"response": {"reply": "Okay, I confess...", "unlock": ["confession"]}}
        ]
        
        # First call: no match
        # Second call: match with evidence
        mock_npc._match_builtin_response.side_effect = [None, 1]
        mock_npc._call_api.return_value = "Generic response"
        
        with patch('app.routers.api.NPCs', {"Suspect": mock_npc}):
            with patch('app.routers.api.GameManager') as mock_manager:
                from flask import Flask
                from app.routers.api import api_bp
                
                app = Flask(__name__)
                app.register_blueprint(api_bp)
                
                with app.test_client() as client:
                    # First question - no evidence
                    r1 = client.post('/api/chat',
                        json={"npc": "Suspect", "evidences": [], "chat": "Did you do it?"},
                        content_type='application/json'
                    )
                    
                    # Second question - with evidence
                    r2 = client.post('/api/chat',
                        json={"npc": "Suspect", "evidences": ["weapon"], "chat": "Explain this!"},
                        content_type='application/json'
                    )
                    
                    data2 = json.loads(r2.data)
                    assert data2["response"] == "Okay, I confess..."

