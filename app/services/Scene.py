import json
from pathlib import Path

from typing import List, Dict, Any


class Scene:
    '''负责从 scene.json 中读取所有场景，并根据场景名返回“当前界面有哪些可交互物品”'''

    def __init__(self, scene_path: str = "app/data/scene.json") -> None:
        with open(Path(scene_path), "r", encoding="utf-8") as f:
            data = json.load(f)
        scenes = data.get("scenes", [])
        # 用 dict 索引方便快速查找
        self.scenes_by_name: Dict[str, Dict[str, Any]] = {
            s["name"]: s for s in scenes if "name" in s
        }        


    def object(self, scene_name: str) -> List[Dict[str, Any]]:
        """返回场景中可点击的对象列表。每个物品一般包含 {id, label, evidence, ...}"""
        scene = self.scenes_by_name.get(scene_name)
        if not scene:
            return []
        return scene.get("objects", [])        
