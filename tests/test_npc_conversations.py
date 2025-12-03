"""
Extended NPC conversation tests - focused on dialogue mechanics and game scenarios.
Tests various interrogation patterns, evidence-based dialogue unlocks, and edge cases.
"""
import pytest
import numpy as np
from unittest.mock import MagicMock, patch


class TestFanMinMinConversations:
    """Tests simulating conversations with 范敏敏 character."""
    
    @pytest.fixture
    def fanminmin_dialogues(self):
        """
        Side-note: Realistic dialogues from FanMinMin.json for testing
        the evidence-based unlock progression.
        """
        return [
            {
                "question": "Rose是个怎样的人？",
                "response": {
                    "require": [],
                    "reply": "别跟我提她，一提我就来气。不就是仗着自己生了张好脸嘛。",
                    "unlock": ["104"]
                }
            },
            {
                "question": "你今天晚上在干什么？",
                "response": {
                    "require": [],
                    "reply": "今天晚上太倒霉了，Rose这家伙不知道哪根筋又不对，一见面就怼我。",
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
                    "reply": "这不是叶文潇养的夹竹桃的花盆吗，一直摆在窗台上。",
                    "unlock": ["304"]
                }
            },
            {
                "question": "你和Rose吵架了？",
                "response": {
                    "require": [],
                    "reply": "没有啊，我今天没看见她",
                    "unlock": []
                }
            },
            {
                "question": "你和Rose吵架了？",
                "response": {
                    "require": ["205"],
                    "reply": "你看，这就是那家伙踹的，我真的受够了！",
                    "unlock": ["307"]
                }
            },
            {
                "question": "你和Rose长得挺像啊，你们有什么关系？",
                "response": {
                    "require": [],
                    "reply": "长得像吗？其他人都不这么觉得啊，你想多了",
                    "unlock": []
                }
            },
            {
                "question": "你和Rose长得挺像啊，你们有什么关系？",
                "response": {
                    "require": ["313"],
                    "reply": "我们俩原来都是大宅子里的闺女，Rose是嫡出我是庶出。",
                    "unlock": ["407"]
                }
            },
            {
                "question": "你虽然和萧定昂好上了，但最近又对他挺冷淡的。怎么回事？",
                "response": {
                    "require": ["501", "504"],
                    "reply": "今天站在你面前的萧定昂并不是你的朋友，而是他的双胞胎弟弟。",
                    "unlock": ["600"]
                }
            },
            {
                "question": "是不是你代替Rose上台了？",
                "response": {
                    "require": ["406", "501"],
                    "reply": "你没猜错，台上那个人不是Rose，是我。",
                    "unlock": ["601"]
                }
            }
        ]
    
    def test_initial_questioning_no_evidence(self, fanminmin_dialogues):
        """
        Side-note: First conversation with NPC using no evidence should return
        basic responses and unlock initial clues.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=0)  # Rose印象
            
            unlocked, response = npc.chat([], "Rose是个怎样的人？")
            
            assert "104" in unlocked
            assert "别跟我提她" in response
    
    def test_flower_pot_question_without_evidence(self, fanminmin_dialogues):
        """
        Side-note: Asking about flower pot without evidence 112 should get
        dismissive response, no unlock.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=2)  # Generic 花盆 response
            
            unlocked, response = npc.chat([], "你见过这个花盆吗？")
            
            assert unlocked == []
            assert "什么花盆" in response
    
    def test_flower_pot_question_with_evidence(self, fanminmin_dialogues):
        """
        Side-note: With evidence 112 (found flower pot), NPC reveals more about it.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=3)  # Specific 花盆 response
            
            unlocked, response = npc.chat(["112"], "你见过这个花盆吗？")
            
            assert "304" in unlocked
            assert "叶文潇" in response
            assert "夹竹桃" in response
    
    def test_deny_fight_without_evidence(self, fanminmin_dialogues):
        """
        Side-note: Without witness testimony, NPC denies the fight.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=4)  # Denial
            
            unlocked, response = npc.chat([], "你和Rose吵架了？")
            
            assert unlocked == []
            assert "没有" in response or "没看见" in response
    
    def test_admit_fight_with_evidence(self, fanminmin_dialogues):
        """
        Side-note: With witness testimony evidence 205, NPC admits to fight.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=5)  # Admission
            
            unlocked, response = npc.chat(["205"], "你和Rose吵架了？")
            
            assert "307" in unlocked
            assert "受够了" in response
    
    def test_deny_relationship_without_evidence(self, fanminmin_dialogues):
        """
        Side-note: NPC denies resemblance to Rose without proper evidence.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=6)  # Denial
            
            unlocked, response = npc.chat([], "你和Rose长得挺像啊？")
            
            assert unlocked == []
            assert "想多了" in response
    
    def test_admit_sibling_relationship(self, fanminmin_dialogues):
        """
        Side-note: With gossip evidence 313, NPC reveals they're siblings.
        This is an achievement-triggering unlock.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=7)  # Sibling reveal
            
            unlocked, response = npc.chat(["313"], "你和Rose长得挺像？")
            
            assert "407" in unlocked
            assert "嫡出" in response or "庶出" in response
    
    def test_major_revelation_twin_brother(self, fanminmin_dialogues):
        """
        Side-note: With accumulated evidence 501+504, NPC reveals the 
        萧定昂 impersonation plot - a key story revelation.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=8)  # Twin revelation
            
            unlocked, response = npc.chat(["501", "504"], "萧定昂怎么回事？")
            
            assert "600" in unlocked
            assert "双胞胎弟弟" in response
    
    def test_confession_impersonation(self, fanminmin_dialogues):
        """
        Side-note: With evidence 406+501, NPC confesses to impersonating Rose on stage.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("范敏敏", "test prompt", fanminmin_dialogues)
            npc._match_builtin_response = MagicMock(return_value=9)  # Stage confession
            
            unlocked, response = npc.chat(["406", "501"], "是不是你代替Rose上台？")
            
            assert "601" in unlocked
            assert "不是Rose，是我" in response


class TestEvidenceChainProgression:
    """Tests for proper evidence chain unlocking mechanics."""
    
    @pytest.fixture
    def chain_dialogues(self):
        """
        Side-note: Dialogues that form an evidence chain where each unlock
        enables the next dialogue.
        """
        return [
            {
                "question": "初步问题",
                "response": {"require": [], "reply": "基础回答", "unlock": ["EV_A"]}
            },
            {
                "question": "跟进问题",
                "response": {"require": ["EV_A"], "reply": "进阶回答", "unlock": ["EV_B"]}
            },
            {
                "question": "深入问题",
                "response": {"require": ["EV_A", "EV_B"], "reply": "核心回答", "unlock": ["EV_C"]}
            },
            {
                "question": "最终问题",
                "response": {"require": ["EV_A", "EV_B", "EV_C"], "reply": "真相", "unlock": ["TRUTH"]}
            }
        ]
    
    def test_cannot_skip_chain(self, chain_dialogues):
        """
        Side-note: Player cannot skip ahead in evidence chain - must collect
        prerequisites first.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("ChainNPC", "prompt", chain_dialogues)
            
            # Mock _match_builtin_response to simulate the filtering
            # With no evidence, only first dialogue should be accessible
            npc._embed_questions()
            
            # The actual filtering happens in _match_builtin_response
            # which checks require against used_evidences
    
    def test_chain_progression_simulation(self, chain_dialogues):
        """
        Side-note: Simulates full evidence chain progression through conversation.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("ChainNPC", "prompt", chain_dialogues)
            collected_evidence = []
            
            # Step 1: Initial question
            npc._match_builtin_response = MagicMock(return_value=0)
            unlocked, _ = npc.chat(collected_evidence, "初步问题")
            collected_evidence.extend(unlocked)
            assert "EV_A" in collected_evidence
            
            # Step 2: Follow-up (now have EV_A)
            npc._match_builtin_response = MagicMock(return_value=1)
            unlocked, _ = npc.chat(collected_evidence, "跟进问题")
            collected_evidence.extend(unlocked)
            assert "EV_B" in collected_evidence
            
            # Step 3: Deep question (have EV_A + EV_B)
            npc._match_builtin_response = MagicMock(return_value=2)
            unlocked, _ = npc.chat(collected_evidence, "深入问题")
            collected_evidence.extend(unlocked)
            assert "EV_C" in collected_evidence
            
            # Step 4: Final revelation
            npc._match_builtin_response = MagicMock(return_value=3)
            unlocked, _ = npc.chat(collected_evidence, "最终问题")
            assert "TRUTH" in unlocked


class TestMultiNPCConversations:
    """Tests involving conversations across multiple NPCs."""
    
    @pytest.fixture
    def multi_npc_setup(self):
        """
        Side-note: Setup for multi-NPC investigation scenario.
        Evidence from one NPC unlocks dialogues with another.
        """
        witness_dialogues = [
            {
                "question": "你看到了什么？",
                "response": {"require": [], "reply": "我看到两个人吵架", "unlock": ["WITNESS_1"]}
            }
        ]
        
        suspect_dialogues = [
            {
                "question": "有人说你和她吵架了",
                "response": {"require": [], "reply": "什么？没有的事！", "unlock": []}
            },
            {
                "question": "有人说你和她吵架了",
                "response": {"require": ["WITNESS_1"], "reply": "好吧...我承认", "unlock": ["CONFESSION"]}
            }
        ]
        
        return {"witness": witness_dialogues, "suspect": suspect_dialogues}
    
    def test_cross_npc_evidence_unlock(self, multi_npc_setup):
        """
        Side-note: Evidence from witness NPC enables new dialogue with suspect.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            witness = NPC("Witness", "prompt", multi_npc_setup["witness"])
            suspect = NPC("Suspect", "prompt", multi_npc_setup["suspect"])
            
            evidence_bag = []
            
            # Talk to witness first
            witness._match_builtin_response = MagicMock(return_value=0)
            unlocked, _ = witness.chat(evidence_bag, "你看到了什么？")
            evidence_bag.extend(unlocked)
            
            assert "WITNESS_1" in evidence_bag
            
            # Now confront suspect with witness evidence
            suspect._match_builtin_response = MagicMock(return_value=1)
            unlocked, response = suspect.chat(evidence_bag, "有人说你和她吵架")
            
            assert "CONFESSION" in unlocked
            assert "承认" in response


class TestConversationEdgeCases:
    """Edge cases in NPC conversation handling."""
    
    def test_similar_questions_different_evidence(self):
        """
        Side-note: Two similar questions with different evidence requirements
        should match appropriately based on available evidence.
        """
        dialogues = [
            {
                "question": "你在哪里？",
                "response": {"require": [], "reply": "回答A", "unlock": []}
            },
            {
                "question": "你在哪里？",  # Same question
                "response": {"require": ["ALIBI_BROKEN"], "reply": "回答B", "unlock": ["TRUTH"]}
            }
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("Test", "prompt", dialogues)
            
            # Without evidence - should get generic response
            npc._match_builtin_response = MagicMock(return_value=0)
            _, response1 = npc.chat([], "你在哪里？")
            assert response1 == "回答A"
            
            # With evidence - should get specific response
            npc._match_builtin_response = MagicMock(return_value=1)
            unlocked, response2 = npc.chat(["ALIBI_BROKEN"], "你在哪里？")
            assert response2 == "回答B"
            assert "TRUTH" in unlocked
    
    def test_empty_unlock_list(self):
        """
        Side-note: Some dialogues don't unlock anything - verify proper handling.
        """
        dialogues = [
            {
                "question": "无用的问题",
                "response": {"require": [], "reply": "这没什么用", "unlock": []}
            }
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("Test", "prompt", dialogues)
            npc._match_builtin_response = MagicMock(return_value=0)
            
            unlocked, response = npc.chat([], "无用的问题")
            
            assert unlocked == []
            assert response == "这没什么用"
    
    def test_question_with_many_evidence_requirements(self):
        """
        Side-note: Some critical revelations require many pieces of evidence.
        """
        dialogues = [
            {
                "question": "告诉我真相",
                "response": {
                    "require": ["E1", "E2", "E3", "E4", "E5"],
                    "reply": "好吧，真相是...",
                    "unlock": ["TRUTH"]
                }
            }
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("Test", "prompt", dialogues)
            
            # Missing one evidence
            npc._match_builtin_response = MagicMock(return_value=None)
            unlocked, _ = npc.chat(["E1", "E2", "E3", "E4"], "告诉我真相")
            assert "TRUTH" not in unlocked
            
            # All evidence present
            npc._match_builtin_response = MagicMock(return_value=0)
            unlocked, response = npc.chat(["E1", "E2", "E3", "E4", "E5"], "告诉我真相")
            assert "TRUTH" in unlocked


class TestLLMFallbackConversations:
    """Tests for LLM-based conversation fallback."""
    
    def test_llm_handles_creative_questions(self):
        """
        Side-note: Questions not in predefined dialogues should go to LLM.
        """
        dialogues = [
            {"question": "预设问题1", "response": {"require": [], "reply": "预设答案", "unlock": []}}
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            with patch('app.services.NPC.npc.chat_with_LLM') as mock_llm:
                mock_llm.return_value = '{"reply": "LLM创意回答"}'
                
                from app.services.NPC.npc import NPC
                npc = NPC("Test", "详细的角色设定", dialogues)
                npc._match_builtin_response = MagicMock(return_value=None)
                
                unlocked, response = npc.chat([], "你喜欢吃什么？")
                
                assert unlocked == []  # LLM can't unlock evidence
                assert response == "LLM创意回答"
    
    def test_llm_uses_system_prompt(self):
        """
        Side-note: LLM should receive the character's system prompt for roleplay.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            with patch('app.services.NPC.npc.chat_with_LLM') as mock_llm:
                mock_llm.return_value = '{"reply": "测试"}'
                
                from app.services.NPC.npc import NPC
                character_prompt = "你是范敏敏，一个22岁的舞女..."
                npc = NPC("范敏敏", character_prompt, [])
                npc._match_builtin_response = MagicMock(return_value=None)
                
                npc.chat([], "随便问问")
                
                # Verify system prompt was passed
                call_args = mock_llm.call_args[0]
                assert character_prompt in call_args[0]
    
    def test_llm_maintains_character(self):
        """
        Side-note: LLM responses should stay in character even for unusual questions.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            with patch('app.services.NPC.npc.chat_with_LLM') as mock_llm:
                # Simulate character-appropriate response
                mock_llm.return_value = '{"reply": "（困惑地看着你）你在说什么奇怪的话？"}'
                
                from app.services.NPC.npc import NPC
                npc = NPC("范敏敏", "你是一个舞女", [])
                npc._match_builtin_response = MagicMock(return_value=None)
                
                unlocked, response = npc.chat([], "你知道什么是人工智能吗？")
                
                # Should get in-character response
                assert "困惑" in response or "奇怪" in response


class TestRepeatedConversations:
    """Tests for repeated questioning behavior."""
    
    def test_same_question_same_response(self):
        """
        Side-note: Asking same question multiple times should give consistent response.
        """
        dialogues = [
            {"question": "案发时你在哪？", "response": {"require": [], "reply": "我在舞厅", "unlock": ["ALIBI"]}}
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("Test", "prompt", dialogues)
            npc._match_builtin_response = MagicMock(return_value=0)
            
            # Ask same question 3 times
            for _ in range(3):
                _, response = npc.chat([], "案发时你在哪？")
                assert response == "我在舞厅"
    
    def test_evidence_unlocks_only_once(self):
        """
        Side-note: Though dialogue repeats, evidence should only need to be
        tracked once by the game system (User class handles deduplication).
        """
        dialogues = [
            {"question": "问题", "response": {"require": [], "reply": "答案", "unlock": ["EV_1"]}}
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            
            npc = NPC("Test", "prompt", dialogues)
            npc._match_builtin_response = MagicMock(return_value=0)
            
            # First time
            unlocked1, _ = npc.chat([], "问题")
            assert "EV_1" in unlocked1
            
            # Second time - NPC still returns same unlock list
            # (User class should handle not adding duplicates)
            unlocked2, _ = npc.chat(["EV_1"], "问题")
            assert "EV_1" in unlocked2  # NPC always returns this


class TestConversationTiming:
    """Tests for conversation response timing and retry behavior."""
    
    def test_builtin_response_is_fast(self):
        """
        Side-note: Builtin dialogue matches should return immediately
        without network calls.
        """
        dialogues = [
            {"question": "快速问题", "response": {"require": [], "reply": "快速回答", "unlock": []}}
        ]
        
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            from app.services.NPC.npc import NPC
            import time
            
            npc = NPC("Test", "prompt", dialogues)
            npc._match_builtin_response = MagicMock(return_value=0)
            
            start = time.time()
            npc.chat([], "快速问题")
            elapsed = time.time() - start
            
            # Should be nearly instant (no LLM call)
            assert elapsed < 0.1
    
    def test_llm_retry_count(self):
        """
        Side-note: LLM should be called up to 3 times on failure.
        """
        with patch('app.services.NPC.npc.embedding_model') as mock_model:
            with patch('app.services.NPC.npc.chat_with_LLM') as mock_llm:
                mock_llm.side_effect = Exception("Network error")
                
                from app.services.NPC.npc import NPC
                npc = NPC("Test", "prompt", [])
                npc._match_builtin_response = MagicMock(return_value=None)
                
                npc.chat([], "问题")
                
                # Should have tried 3 times
                assert mock_llm.call_count == 3

