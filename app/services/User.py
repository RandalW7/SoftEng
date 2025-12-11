from typing import List, Dict, Any
import json


class User:
    def __init__(self, username) -> None:
        self.username: str = username  # 可删
        self.has_evidence_testimony: List[str] = []  # 证言类线索
        self.has_evidence_others: List[str] = []  # 非证言类线索
        self.all_evidence: Dict[str, Dict] = {}  # 所有线索，不区分证言 or 非证言
        self.action_log: List[Dict[str, Any]] = []  # 玩家操作记录

        with open("./data/evidences.json", "r", encoding="utf-8") as f:
            data = json.load(f)["evidences"]
        self.all_evidence = data.get

    def check(self, need_evidence: List[str]) -> List[str]:
        """返回缺失的证据编号"""
        return [
            e
            for e in need_evidence
            if e not in self.has_evidence_testimony
            and e not in self.has_evidence_others
        ]

    def save(self, **kwargs) -> bool:
        """记录玩家的一次行为。kwargs 可包含：
        - new_evidence_testimony: list[str]    也可以用 int，一次应该不会触发多条
        - new_evidence_others: List[str]
        - show_evidence: list[str]      玩家在本次对话中出示的线索
        - npc: str                      本次与玩家对话的 npc
        - text_ques: str                问
        - text_answ: str                答
        """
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
        """返回玩家操作日志，用于回放"""
        return self.action_log

    def count_achievements(self) -> int:
        """统计证言类线索中包含成就的数量 (用于结束时判分)"""
        result = 0
        with open("achievements.json", "r", encoding="utf-8") as f:
            achievements = json.load(f)["achievements"]
        achievement_keys = achievements.keys()

        for ev in achievement_keys:
            if ev in self.has_evidence_testimony:
                result += 1
        return result

    def check_and_unlock(self, user):
        """根据 trigger 自动解锁新线索。"""

        unlocked = []  # 本次自动解锁的线索ID

        owned = set(self.has_evidence_testimony + self.has_evidence_others)

        changed = True
        while changed:  # 处理链式触发
            changed = False
            for evid_id, info in self.all_evidence.items():
                if evid_id in owned:
                    continue  # 已经拥有

                trigger_list = info.get("trigger", [])

                # 判断触发条件
                if all(req in owned for req in trigger_list):
                    # 触发成功，自动解锁
                    if info["type"] == "证言":
                        self.has_evidence_testimony.append(evid_id)
                    else:
                        self.has_evidence_others.append(evid_id)

                    owned.add(evid_id)
                    unlocked.append(evid_id)
                    changed = True  # 可能连续触发

        return unlocked

    def get_testimony_page(self, page: int = 1, page_size: int = 10):
        """证言类线索分页返回"""
        testimony_items = [
            evid_id for evid_id in self.has_evidence_testimony
            if not self.all_evidence[evid_id]["ifAchivementTrigger"]
        ]

        total = len(testimony_items)
        start = (page - 1) * page_size
        end = start + page_size

        items = self.has_evidence_testimony[start:end]

        return {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size,
            "items": [
                {
                    "id": evid_id,
                    "name": self.all_evidence[evid_id]["name"],
                    "type": self.all_evidence[evid_id]["type"],
                }
                for evid_id in items
            ],
        }

    def get_other_evidences(self):
        """返回所有非证言类线索（无需分页） 这里只返回前端需要用到的信息"""
        return [
            {
                "id": evid_id,
                "series": self.all_evidence[evid_id]["series"],
                "name": self.all_evidence[evid_id]["name"],
                "type": self.all_evidence[evid_id]["type"],
                "content": self.all_evidence[evid_id]["content"],
            }
            for evid_id in self.has_evidence_others
        ]

    def get_achievements_in_testimony(self):
        """返回所有成就 (成就都属于证言类型) 这里只返回前端需要用到的信息"""
        return [
            {
                "id": evid_id,
                "series": self.all_evidence[evid_id]["series"],
                "name": self.all_evidence[evid_id]["name"],
                "type": self.all_evidence[evid_id]["type"],
                "content": self.all_evidence[evid_id]["content"],
            }
            for evid_id in self.has_evidence_testimony if self.all_evidence[evid_id]["ifAchivementTrigger"] is True
        ]
