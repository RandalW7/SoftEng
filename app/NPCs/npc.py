class NPC:
    def __init__(self, _sys_prompt) -> None:
        self.sys_prompt: str = _sys_prompt
        self.like: int = 0

    def chat(self, content: str):
        pass
