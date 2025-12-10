from .LLM import chat_with_LLM
import json
import logging
from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer("BAAI/bge-base-zh-v1.5")
THRESHOLD: float = 0.825

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NPC:
    def __init__(
        self,
        _name: str,
        _sys_prompt: str,
        _dialogues: list[dict],
        _is_hidden: bool = False,
    ) -> None:
        self.name = _name
        self._sys_prompt: str = _sys_prompt
        self._dialogues: list[dict] = _dialogues
        self.is_hidden: bool = _is_hidden
        self.question_mark: bool = True

    def _embed_questions(self) -> None:
        """Embed builtin dialogue questions"""
        questions = [dialogue["question"] for dialogue in self._dialogues]
        embeddings: np.ndarray = embedding_model.encode(
            questions, convert_to_numpy=True
        )
        self.embedded_questions = embeddings

    def _match_builtin_response(
        self, question: str, used_evidences: list[str]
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
            set(dialogue["response"]["require"]).issubset(set(used_evidences))
            for dialogue in self._dialogues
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

        logger.info(f"Cosine similarity for {question}: {cos_sim}")

        # Find all dialogues above threshold
        candidates: list[tuple[int, float, int]] = (
            []
        )  # (index, similarity, require_count)
        for i, sim in enumerate(cos_sim):
            if sim > THRESHOLD:
                require_count = len(self._dialogues[i]["response"]["require"])
                candidates.append((i, sim, require_count))

        if not candidates:
            return None

        # Sort by: similarity (desc), then require_count (desc)
        # Among dialogues with similar questions (high similarity), prefer more specific ones (more require)
        candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)

        return candidates[0][0]

    def _call_api(self, content: str) -> str:
        """Call LLM API to chat"""
        llm_response: str = chat_with_LLM(self._sys_prompt, content)
        response_body: dict[str, str] = json.loads(llm_response)
        return response_body.get("reply") or (_ for _ in ()).throw(
            ValueError("Invalid NPC response format!")
        )

    def chat(self, used_evidences: list[str], content: str) -> tuple[list[str], str]:
        """Chat with NPC.\n

        Args:
            used_evidences (list[str]): the list of the id of evidences to use
            content (str ): the chat content

        Returns:
            tuple[list[str],str]: a tuple of unlocked evidences and response

        If the chat hits a builtin dialogue, use the corresponding reply to response.
        Otherwise, call the LLM API to response"""
        matched_response: int | None = self._match_builtin_response(
            content, used_evidences
        )
        if matched_response is not None:
            logger.info(
                f"Matched response {matched_response} for {self.name} with {used_evidences}"
            )
            response = self._dialogues[matched_response]["response"]["reply"]
            return (
                self._dialogues[matched_response]["response"]["unlock"],
                self._dialogues[matched_response]["response"]["reply"],
            )

        logger.info(f"No matched response for {self.name} with {used_evidences}")
        max_try = 3
        response = None
        # response = jsonify({"response": npc.chat(question)})
        for i in range(max_try):
            try:
                response = self._call_api(content)
            except Exception as e:
                logger.warning(
                    f"Parsing api response error: {e}. Retrying {i+1}/{max_try}..."
                )
            if response is not None:
                break

        if response is None:
            response = "API调用失败，请检查网络。"
            logger.error(f"API call failed after {max_try} tries!")
        return [], response

    def reveal(self) -> None:
        self.is_hidden = False
