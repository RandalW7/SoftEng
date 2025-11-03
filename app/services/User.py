class User:
    def __init__(self, username):
        self.username = username
        self.all_evidence = []
        self.has_evidence = []

    def check(self, need_evidence:list[int]) -> list[int]:
        pass

    def save(self, action_id:int, **kwargs) -> bool:
        pass

    def replay(self) -> list[dict]:
        pass

    