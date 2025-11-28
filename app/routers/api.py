from flask import Blueprint, jsonify, request, Response
from app.services.NPC import NPCs
import logging

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger(__name__)


@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    npc_name: str = data["npc"]
    evidence: list[str] = data["evidence"]
    question: str = data["chat"]
    matched_response: int | None = NPCs[npc_name].match_builtin_response(
        question, evidence
    )
    if matched_response is not None:
        response = NPCs[npc_name].dialogues[matched_response]["responses"]["reply"]
        # user add evidence NPCs[npc_name].dialogues[matched_response]["responses"]["unlock"]
        return jsonify({"response": response})

    max_try = 3
    response = None
    for i in range(max_try):
        try:
            response = jsonify(
                {"response": NPCs[npc_name].chat(data["chat"], evidence)}
            )
        except Exception:
            logger.warning(f"Parsing api response error. Retrying {i+1}/{max_try}...")
        if response is not None:
            break
    return response or Response()
