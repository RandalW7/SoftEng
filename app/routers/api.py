from flask import Blueprint, jsonify, request
from app.services.NPC import NPCs

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    return jsonify({"response": NPCs[data["npc"]].chat(data["chat"])})
