from typing import List, Dict, Any

class User:
    def __init__(self, username) -> None:
        self.username: str = username
        self.unlocked_achievements: List[int] = []
        self.has_evidence: List[int] = []
        self.action_log: List[Dict[str, Any]] = []        # 玩家操作记录


    def check(self, need_evidence: list[int]) -> list[int]:
        """返回缺失的证据编号"""
        return [e for e in need_evidence if e not in self.has_evidence]


    def save(self, **kwargs) -> bool:
        '''记录玩家的一次行为。kwargs 可包含：
            - new_evidence: list[str]
            - npc: str
            - text: str
            - scene: str'''
        action_id = len(self.action_log)
        entry = {"action_id": action_id, **kwargs}
        self.action_log.append(entry)
        
        if "new_evidence" in kwargs:
            for ev in kwargs["new_evidence"]:
                if ev not in self.has_evidence:
                    self.has_evidence.append(ev)

        return True


    def replay(self) -> list[dict]:
        '''返回玩家操作日志，用于回放'''
        return self.action_log

    