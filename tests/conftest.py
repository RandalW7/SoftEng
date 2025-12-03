"""
Pytest configuration and shared fixtures for all tests.
Contains mock data, test NPCs, and common test utilities.
"""
import pytest
import json
import numpy as np
from unittest.mock import MagicMock, patch


# ============================================================
# Mock Fixtures - Avoid loading heavy ML models during tests
# ============================================================

@pytest.fixture
def mock_embedding_model():
    """
    Side-note: Mocks the SentenceTransformer to avoid loading BAAI/bge-base-zh-v1.5
    during tests. Returns predictable embeddings based on input text.
    """
    mock_model = MagicMock()
    
    def fake_encode(text, convert_to_numpy=True):
        """Generate deterministic fake embeddings based on text hash."""
        if isinstance(text, list):
            return np.array([np.random.RandomState(hash(t) % 2**32).rand(768) for t in text])
        return np.random.RandomState(hash(text) % 2**32).rand(768)
    
    mock_model.encode = fake_encode
    return mock_model


@pytest.fixture
def sample_dialogues():
    """
    Side-note: Provides a minimal set of NPC dialogues for testing.
    Covers various require conditions and unlock scenarios.
    """
    return [
        {
            "question": "你今天晚上在干什么？",
            "response": {
                "require": [],
                "reply": "今晚太倒霉了，被Rose打了一顿。",
                "unlock": ["206"]
            }
        },
        {
            "question": "你见过这个花盆吗？",
            "response": {
                "require": [],
                "reply": "什么花盆？",
                "unlock": []
            }
        },
        {
            "question": "你见过这个花盆吗？",
            "response": {
                "require": ["112"],
                "reply": "这是叶文潇养夹竹桃的花盆，一直摆在窗台上。",
                "unlock": ["304"]
            }
        },
        {
            "question": "Rose是个怎样的人？",
            "response": {
                "require": [],
                "reply": "别跟我提她，一提我就来气。",
                "unlock": ["104"]
            }
        },
        {
            "question": "你和Rose吵架了？",
            "response": {
                "require": ["205"],
                "reply": "是她先动的手，我真的受够了！",
                "unlock": ["307"]
            }
        }
    ]


@pytest.fixture
def sample_evidences():
    """
    Side-note: Provides test evidence data matching the game's evidence format.
    """
    return {
        "001": {
            "series": 0,
            "name": "你的回忆：关于死者",
            "type": "回忆",
            "trigger": [],
            "content": "Rose倒在准备室内，已经死亡。",
            "ifAchivementTrigger": False
        },
        "104": {
            "series": 1,
            "name": "范敏敏的证言：Rose的印象",
            "type": "证言",
            "trigger": [],
            "content": "Rose平常总是打压别人。",
            "ifAchivementTrigger": False
        },
        "112": {
            "series": 1,
            "name": "现场勘察2：花盆",
            "type": "现场勘察",
            "trigger": ["101", "102", "103", "104"],
            "content": "窗台旁边有一个花盆倒在地上。",
            "ifAchivementTrigger": False
        },
        "205": {
            "series": 2,
            "name": "叶文潇的证言：今晚的行动",
            "type": "证言",
            "trigger": [],
            "content": "发现Rose和范敏敏闹起来了。",
            "ifAchivementTrigger": False
        },
        "206": {
            "series": 2,
            "name": "范敏敏的证言：今晚的行动",
            "type": "证言",
            "trigger": [],
            "content": "与Rose发生争执。",
            "ifAchivementTrigger": False
        }
    }


@pytest.fixture
def sample_scenes():
    """
    Side-note: Provides test scene data for Scene class tests.
    """
    return {
        "scenes": [
            {
                "id": 0,
                "name": "舞厅大厅",
                "time": "19:00",
                "description": "舞厅灯光昏暗，舞女登台演出。",
                "objects": [
                    {"id": "obj1", "label": "舞台", "evidence": "111"},
                    {"id": "obj2", "label": "观众席", "evidence": None}
                ],
                "triggers": [111, 112, 113]
            },
            {
                "id": 1,
                "name": "准备室",
                "description": "舞女更衣与休息的地方，案发现场。",
                "objects": [
                    {"id": "obj3", "label": "衣柜", "evidence": "303"},
                    {"id": "obj4", "label": "窗台", "evidence": "304"}
                ],
                "triggers": [303, 304, 622]
            }
        ]
    }


@pytest.fixture
def sample_hints():
    """
    Side-note: Provides test hint data for Hint class tests.
    """
    return {
        "hints": [
            {
                "id": 1,
                "stage": 1,
                "trigger": [101, 102],
                "text": "也许该问问大家今晚都在做什么？"
            },
            {
                "id": 2,
                "stage": 2,
                "trigger": [201],
                "text": "蜂蜜水……也许范敏敏知道更多。"
            },
            {
                "id": 3,
                "stage": 1,
                "trigger": [],
                "text": "先收集基础证据。"
            }
        ]
    }


# ============================================================
# Flask App Fixture
# ============================================================

@pytest.fixture
def flask_app():
    """
    Side-note: Creates a test Flask application with test configuration.
    """
    from flask import Flask
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    return app


@pytest.fixture
def client(flask_app):
    """
    Side-note: Creates a test client for API endpoint testing.
    """
    return flask_app.test_client()

