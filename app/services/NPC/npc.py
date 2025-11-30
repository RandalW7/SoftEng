from .LLM import chat_with_LLM
import json
import logging
from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer("BAAI/bge-base-zh-v1.5")
THRESHOLD: float = 0.8

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NPC:
    def __init__(
        self, _sys_prompt: str, _dialogues: list[dict], _is_hidden: bool = False
    ) -> None:
        self.sys_prompt: str = _sys_prompt
        self.like: int = 0
        self.dialogues: list[dict] = _dialogues
        self.is_hidden: bool = _is_hidden

    def embed_questions(self) -> None:
        """Embed builtin dialogue questions"""
        questions = [dialogue["question"] for dialogue in self.dialogues]
        embeddings: np.ndarray = embedding_model.encode(
            questions, convert_to_numpy=True
        )
        self.embedded_questions = embeddings

    def match_builtin_response(
        self, question: str, used_evidence: list[str]
    ) -> int | None:
        """Return the index of the dialogue that matches the question best.
        If no dialogue matches the question, return None.
        The threshold for the cosine similarity is 0.8.

        Priority rules:
        1. Filter out dialogues whose require is not satisfied by used_evidence
        2. Among remaining dialogues, find those with similarity above threshold
        3. If multiple dialogues match the same question, prefer the one with more require (more specific)
        """
        # Filter: require must be subset of used_evidence
        available_mask: list[bool] = [
            set(dialogue["response"]["require"]).issubset(set(used_evidence))
            for dialogue in self.dialogues
        ]
        if not any(available_mask):
            return None

        current_question_embedding: np.ndarray = embedding_model.encode(
            question, convert_to_numpy=True
        )

        # Calculate cosine similarity for available dialogues
        cos_sim = np.zeros(len(available_mask))
        for i, mask in enumerate(available_mask):
            if mask:
                cos_sim[i] = np.dot(
                    current_question_embedding, self.embedded_questions[i]
                ) / (
                    np.linalg.norm(current_question_embedding)
                    * np.linalg.norm(self.embedded_questions[i])
                )
            else:
                cos_sim[i] = 0

        logger.debug(f"Cosine similarity for {question}: {cos_sim}")

        # Find all dialogues above threshold
        candidates: list[tuple[int, float, int]] = (
            []
        )  # (index, similarity, require_count)
        for i, sim in enumerate(cos_sim):
            if sim > THRESHOLD:
                require_count = len(self.dialogues[i]["response"]["require"])
                candidates.append((i, sim, require_count))

        if not candidates:
            return None

        # Sort by: similarity (desc), then require_count (desc)
        # Among dialogues with similar questions (high similarity), prefer more specific ones (more require)
        candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)

        return candidates[0][0]

    def chat(self, content: str) -> str:
        """Call LLM API to chat"""
        llm_response: str = chat_with_LLM(self.sys_prompt, content)
        response_body: dict[str, str] = json.loads(llm_response)
        return response_body.get("reply") or (_ for _ in ()).throw(
            ValueError("Invalid NPC response format!")
        )
