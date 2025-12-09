from typing import Dict, List, Any
from .User import User
from .NPC.npc import NPC

class Stage:
	def __init__(self, user) -> None:
		self.user: User = user     # 保存 User 实例，之后可随时访问
		self.stage: int = 0
		
	def update_stage(self) -> int:
		judge_stage = self.stage + 1
		owned = set(
			self.user.has_evidence_testimony +
            self.user.has_evidence_others)
		
		for evid_id, info in self.user.all_evidence.items():
			group = evid_id[0]		# 第一位 = 组号
			# typ = evid_id[1]		# 第二位 = 0（普通） 1（奖励）  除第六组需单独判断外
			if group == str(judge_stage) and evid_id not in owned:
				return self.stage
		
		self.stage += 1
		return self.stage	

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

		for npc_name, clues in inform.items():
			if npc_name == npc.name:
				for each_clue in clues:
					if each_clue not in owned:
						npc.question_mark = True
						return
				npc.question_mark = False
