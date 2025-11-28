from .LLM import chat_with_LLM
import json
from . import prompts

from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer("BAAI/bge-base-zh-v1.5")


class NPC:
    def __init__(
        self, _sys_prompt: str, _dialogues: list[dict], _is_hidden: bool = False
    ) -> None:
        self.sys_prompt: str = _sys_prompt
        self.like: int = 0
        self.dialogues: list[dict] = _dialogues
        self.embedded_questions: list[np.ndarray] = []
        self.is_hidden: bool = _is_hidden

    def embed_questions(self) -> None:
        questions = [dialogue["question"] for dialogue in self.dialogues]
        embeddings: list[np.ndarray] = embedding_model.encode(questions)
        self.embedded_questions = embeddings

    # def match_builtin_response(self, question: str) -> str:

    def chat(self, content: str) -> str:
        llm_response: str = chat_with_LLM(self.sys_prompt, content)
        response_body: dict[str, str] = json.loads(llm_response)
        return response_body.get("reply") or (_ for _ in ()).throw(
            ValueError("Invalid NPC response format!")
        )
