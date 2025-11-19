from flask import Blueprint, jsonify, request, Response
from app.services.NPC import NPCs
import logging

api_bp = Blueprint("api", __name__, url_prefix="/api")
logger = logging.getLogger(__name__)


@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    max_try = 3
    response = None
    for i in range(max_try):
        try:
            response = jsonify({"response": NPCs[data["npc"]].chat(data["chat"])})
        except Exception:
            logger.warning(f"Parsing api response error. Retrying {i+1}/{max_try}...")
        if response is not None:
            break
    return response or Response()
