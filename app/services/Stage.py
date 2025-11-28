import json
from pathlib import Path
from typing import List, Dict, Any

from .User import User


class Stage:
    """
    关卡 / 成就系统：
    - 只负责读取“所有证据 & 成就规则”
    - 根据 User.has_evidence 计算“哪些成就已满足”
    """

    def __init__(
        self,
        evidence_path: str = "./data/evidences.json",
        achievement_path: str = "./data/achievements.json",
    ) -> None:

        with open(Path(evidence_path), "r", encoding="utf-8") as f:
            data = json.load(f)
        self.evidences = data.get("evidences", [])

        with open(Path(achievement_path), "r", encoding="utf-8") as f:
            data = json.load(f)
        self.achievements = data.get("achievements", [])

    def update_achievements(self, user: User) -> List[Dict]:
        """检查玩家是否满足成就触发条件"""
        owned = set(user.has_evidence)
        already = set(getattr(user, "unlocked_achievements", []))

        newly = []

        for ach in self.achievements:
            aid = ach["id"]
            need = set(ach.get("trigger_evidence", []))

            if aid not in already and need.issubset(owned):
                newly.append(ach)
                user.unlocked_achievements.append(aid)

        return newly

    def get_achievements(self, owned_evidences: List[int]) -> List[Dict]:
        """返回所有已满足条件的成就"""
        result = []
        owned = set(owned_evidences)

        for ach in self.achievements:
            need = set(ach.get("trigger_evidence", []))
            if need.issubset(owned):
                result.append(ach)

        return result
