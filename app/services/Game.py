from .User import User
from .Guardian import Guardian
from .Stage import Stage
from .Scene import Scene


class Manager:
    def __init__(self):
        self.user = User("福尔摩斯")  # 用 evidence.json 初始化
        self.npclist = []  # 用 FanMinMiN.json等初始化
        self.guardian = Guardian()
        self.stage = Stage()
        self.scene = Scene()  # 用 scene.json 初始化

    def chat(self, npc_name: str, question: str) -> str:
        pass

    def save_asking(self, question: str, answer: str, evidence: list[int]) -> bool:
        pass

    def save_enter_scene(self, scene_num: int) -> bool:
        pass

    def save_get_item(self, item_id: str) -> bool:
        pass

    def scene(self, scene_num: int) -> list:
        pass

    def get_item(self, item_id: str) -> str:
        pass

    def replay(self) -> list[dict]:
        pass


GameManager = Manager()
