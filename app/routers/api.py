from flask import Blueprint, jsonify, request
from app.extensions import db
from app.LLM import chat_with_LLM

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    return jsonify({"response": chat_with_LLM(data["chat"])})
