import json
from pathlib import Path

from typing import List, Dict, Any, Iterable, Set


class Hint:
	def __init__(self, hint_path: str = "app/data/hint.json") -> None:
		with open(Path(hint_path), "r", encoding="utf-8") as f:
			data = json.load(f)
		self.hints: List[Dict[str, Any]] = data.get("hints", [])


	def get_available_hints(
		self,
		stage: int,
		owned_evidences: Iterable[int],
		used_hint_ids: Iterable[int] | None = None,
	) -> List[Dict[str, Any]]:
		"""
		返回在当前 stage + 已有证据下，**符合触发条件且未使用过**的所有提示。
		"""
		owned: Set[int] = set(owned_evidences)
		used: Set[int] = set(used_hint_ids or [])

		result: List[Dict[str, Any]] = []
		for h in self.hints:
			# hint 对应的 stage 要符合要求，且不能已被用过
			if h.get("stage") not in (None, stage):
				continue
			if h.get("id") in used:
				continue
			need = set(h.get("trigger", []))
			if need.issubset(owned):
				result.append(h)
		return result


	def get_one_hint(
		self,
		stage: int,
		owned_evidences: Iterable[int],
		used_hint_ids: Iterable[int] | None = None,
	) -> Dict[str, Any] | None:
		"""
		取第一条可用提示，前端可以每次调用一次，形成“逐步给提示”的效果。
		"""
		available = self.get_available_hints(stage, owned_evidences, used_hint_ids)
		return available[0] if available else None

