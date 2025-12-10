from typing import Dict, List, Any
from app.services.NPC import NPCs
from .User import User
from .NPC.npc import NPC

class Stage:
	def __init__(self, user) -> None:
		self.user: User = user     # 保存 User 实例，之后可随时访问
		self.stage: int = 1		   # 初态为 1 (0 阶段没有线索需要解锁)，终态为 9 (收集完 8 的全部线索)
		
	def update_stage(self) -> int:
		'''若当前阶段所有线索均被解锁，则进入下一阶段 (同时需要手动重置所有 npc 的 question_mark)'''
		judge_stage = self.stage + 1
		owned = set(
			self.user.has_evidence_testimony +
            self.user.has_evidence_others)

		if judge_stage == 6:
			if {"601", "602", "603"}.issubset(owned):
				if "611" not in owned:
					self.user.has_evidence_testimony.append("611")
				if "612" not in owned:
					self.user.has_evidence_testimony.append("612")
			
			if "600" in owned and "621" not in owned:
				self.user.has_evidence_testimony.append("621")
			
			owned = set(self.user.has_evidence_testimony + self.user.has_evidence_others)
			if {"611", "612", "621"}.issubset(owned):
				self.stage += 1
			return self.stage

		for evid_id, info in self.user.all_evidence.items():
			group = evid_id[0]		# 第一位 = 组号
			typ = evid_id[1]		# 第二位 = 0（普通） 1（奖励）  除第六组需单独判断外

			# 正确性的前提是 all_evidence 升序排列
			if group == str(judge_stage) and typ == '0' and evid_id not in owned:
				return self.stage
			if group == str(judge_stage) and typ == '1' and evid_id not in owned:
				if self.user.all_evidence[str(evid_id)]["type"] == "证言":
					self.user.has_evidence_testimony.append(str(evid_id))
				else:
					self.user.has_evidence_others.append(str(evid_id))
		
		self.stage += 1
		for npc in NPCs.values():
			npc.question_mark = True
			
		return self.stage	

	def update_npc_question_marks(self, npc: NPC) -> None:
		"""
		每个 NPC 有若干证言线索，如果这些线索全部被玩家获得 → question_mark=False
		否则为 True
		"""
		owned = set(self.user.has_evidence_testimony)

		inform = {
			"FanMinMin": {"1": ["104"], "2": ["206"], "3": ["304", "307"], "4": ["407"], "5": ["505"], "6": ["600", "601"], "7": [], "8": []},
			"DengDaLing": {"1": ["102"], "2": ["204"], "3": ["302"], "4": ["401"], "5": ["503"], "6": ["602"], "7":[], "8": ["801"]},
			"CuiAnYan": {"1": [], "2": ["203"], "3": [], "4": ["402", "404"], "5": ["502"], "6": [], "7": ["703", "704"], "8": []},
			"BaiJingTing": {"1": [], "2": ["202"], "3": ["301", "305"], "4": ["405"], "5": [], "6": ["603"], "7": ["701", "705"], "8": ["802"]},
			"XiaoDingAng": {"1": ["101"], "2": ["201"], "3": [], "4": [], "5": ["501", "504"], "6": ["611"], "7": [], "8": []},
			"XiaoDingGang": {"1": [], "2": [], "3": [], "4": [], "5": [], "6": ["621"], "7": [], "8": []},
			"YeWenXiao": {"1": ["103"], "2": ["205"], "3": ["303", "306"], "4": ["403", "406"], "5": ["506"], "6": [], "7": ["702"], "8": []}
		}

		for npc_name, clues in inform.items():
			if npc_name == npc.name:
				for each_clue in clues[str(self.stage)]:
					if each_clue not in owned:
						npc.question_mark = True
						return
				npc.question_mark = False
