from typing import List, Dict, Any
import json

class User:
    def __init__(self, username) -> None:
        self.username: str = username       # 可删
        self.has_evidence_testimony: List[str] = []     # 证言类线索
        self.has_evidence_others: List[str] = []        # 非证言类线索
        self.action_log: List[Dict[str, Any]] = []        # 玩家操作记录

    def check(self, need_evidence: list[str]) -> list[str]:
        """返回缺失的证据编号"""
        return [e for e in need_evidence 
                if e not in self.has_evidence_testimony 
                and e not in self.has_evidence_others]

    def save(self, **kwargs) -> bool:
        '''记录玩家的一次行为。kwargs 可包含：
            - new_evidence_testimony: list[str]    也可以用 int，一次应该不会触发多条
            - new_evidence_others: List[str]
            - show_evidence: list[str]      玩家在本次对话中出示的线索
            - npc: str                      本次与玩家对话的 npc
            - text_ques: str                问
            - text_answ: str                答
        '''
        action_id = len(self.action_log)
        entry = {"action_id": action_id, **kwargs}
        self.action_log.append(entry)
        
        if "new_evidence_testimony" in kwargs:
            for ev in kwargs["new_evidence_testimony"]:
                if ev not in self.has_evidence_testimony:
                    self.has_evidence_testimony.append(ev)
        if "new_evidence_others" in kwargs:
            for ev in kwargs["new_evidence_others"]:
                if ev not in self.has_evidence_others:
                    self.has_evidence_others.append(ev)
        return True

    def replay(self) -> list[dict]:
        '''返回玩家操作日志，用于回放'''
        return self.action_log

    def count_achievements(self) -> int:
        '''统计证言类线索中包含成就的数量'''
        result = 0
        with open("achievements.json", "r", encoding="utf-8") as f:
            achievements = json.load(f)["achievements"]
        achievement_keys = achievements.keys()

        for ev in achievement_keys:
            if ev in self.has_evidence_testimony:
                result += 1
        return result
    
