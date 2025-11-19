from .LLM import chat_with_LLM
import json
from . import prompts


class NPC:
    def __init__(self, _sys_prompt) -> None:
        self.sys_prompt: str = _sys_prompt
        self.like: int = 0

    def chat(self, content: str) -> str:
        llm_response: str = chat_with_LLM(self.sys_prompt, content)
        response_body: dict[str, str] = json.loads(llm_response)
        return response_body.get("reply") or (_ for _ in ()).throw(
            ValueError("Invalid NPC response format!")
        )


catgirl = NPC(prompts.catgirl)
NPCs = {"catgirl": catgirl}
