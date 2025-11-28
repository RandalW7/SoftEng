from flask import Blueprint, jsonify, request, Response
from app.services.NPC import NPCs
import logging

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger(__name__)


@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    npc_name: str = data["npc"]
    evidences: list[str] = data["evidences"]
    question: str = data["chat"]
    matched_response: int | None = NPCs[npc_name].match_builtin_response(
        question, evidences
    )
    if matched_response is not None:
        logger.info(
            f"Matched response {matched_response} for {npc_name} with {evidences}"
        )
        response = NPCs[npc_name].dialogues[matched_response]["response"]["reply"]
        # user add evidence NPCs[npc_name].dialogues[matched_response]["responses"]["unlock"]
        return jsonify({"response": response})

    logger.info(f"No matched response for {npc_name} with {evidences}")
    max_try = 3
    response = None
    for i in range(max_try):
        try:
            response = jsonify({"response": NPCs[npc_name].chat(question)})
        except Exception:
            logger.warning(f"Parsing api response error. Retrying {i+1}/{max_try}...")
        if response is not None:
            break
    return response or Response()
