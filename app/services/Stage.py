from typing import Dict, List, Any
from .User import User
from .NPC.npc import NPC

class Stage:
	def __init__(self, user) -> None:
		self.user: User = user     # 保存 User 实例，之后可随时访问
		self.stage: int = 0
		
	def update_stage(self) -> int:
		pass

	def update_npc_question_marks(self, user: User, npc: NPC) -> None:
		"""
		每个 NPC 有若干证言线索，如果这些线索全部被玩家获得 → question_mark=False
		否则为 True
		"""
		owned = set(self.user.has_evidence_testimony)

		inform = {
			"FanMinMin": ["104", "206", "304", "307", "407", "505", "600", "601"],
			"DengDaLing": ["102", "204", "302", "401", "503", "602", "801"],
			"CuiAnYan": ["203", "402", "404", "502", "703", "704"],
			"BaiJingTing": ["202", "301", "305", "405", "603", "701", "705", "802"],
			"XiaoDingAng": ["101", "201", "501", "504", "611"],
			"XiaoDingGang": ["621"],
			"YeWenXiao": ["103", "205", "303", "306", "403", "406", "506", "702"]
		}

		for npc_name, npc in self.npcs.items():
			# 假设 NPC 中有 npc.testimony_ids = ["101", "102"] 之类
			need = getattr(npc, "testimony_ids", [])

			if all(evid in owned for evid in need):
				npc.question_mark = False
			else:
				npc.question_mark = True
				