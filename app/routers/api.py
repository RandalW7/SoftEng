from flask import Blueprint, jsonify, request, Response
from app.services.NPC import NPCs, judge_answer
from app.services import GameManager
from app.services.Stage import Stage

# from app.services.NPC import judge_answer
import logging

from typing import List, Dict, Any

api_bp = Blueprint("api", __name__, url_prefix="/api")
evidence_bp = Blueprint("evidence", __name__, url_prefix="/api/evidence")
stage_bp = Blueprint("stage", __name__, url_prefix="/api/stage")

logger = logging.getLogger(__name__)

@api_bp.route("/chat", methods=["POST"])
def forward_chat():
    data: dict = request.get_json()
    if data is None:
        return jsonify({"error": "Invalid or missing JSON body"}), 400
        
    response = GameManager.chat(npc_name=data.get("npc", ""), question=data.get("question", ""), use_evidences=data.get("evidences", []))
    return jsonify(response)

# @api_bp.route("/chat", methods=["POST"])
# def forward_chat():
#     """Forward the chat request to NPC.
#     If the chat hits a builtin dialogue, use the corresponding reply to response.
#     Otherwise, call the LLM API to response"""
#     data: dict = request.get_json()
#     npc_name: str = data["npc"]
#     npc = NPCs[npc_name]
#     evidences: list[str] = data["evidences"]
#     question: str = data["chat"]
#     matched_response: int | None = npc._match_builtin_response(question, evidences)
#     if matched_response is not None:
#         logger.info(
#             f"Matched response {matched_response} for {npc_name} with {evidences}"
#         )
#         response = npc._dialogues[matched_response]["response"]["reply"]
#         # user add evidence npc.dialogues[matched_response]["response"]["unlock"]
#         GameManager.user.save(
#             new_evidence=npc._dialogues[matched_response]["response"]["unlock"]
#         )
#         return jsonify({"response": response})

#     logger.info(f"No matched response for {npc_name} with {evidences}")
#     max_try = 3
#     response = None
#     # response = jsonify({"response": npc.chat(question)})
#     for i in range(max_try):
#         try:
#             response = jsonify({"response": npc._call_api(question)})
#         except Exception as e:
#             logger.warning(
#                 f"Parsing api response error: {e}. Retrying {i+1}/{max_try}..."
#             )
#         if response is not None:
#             break
#     return response or Response()


@evidence_bp.route("/testimony", methods=["GET"])
def get_testimony():
    page = int(request.args.get("page", 1))
    size = int(request.args.get("page_size", 10))
    data = GameManager.user.get_testimony_page(page, size)
    return jsonify(data)


@evidence_bp.route("/others", methods=["GET"])
def get_others():
    return jsonify({"evidences": GameManager.user.get_other_evidences()})


@evidence_bp.route("/achievement", methods=["GET"])
def get_achievements():
    return jsonify({"evidences": GameManager.user.get_achievements_in_testimony()})


@stage_bp.route("", methods=["GET"])
def get_stage():
    """
    返回当前 stage。
    Stage.update_stage() 负责自动推进 stage。
    """
    stage_manager: Stage = GameManager.stage
    new_stage = stage_manager.update_stage()
    return jsonify({"stage": new_stage})


@stage_bp.route("/marks", methods=["GET"])
def get_question_marks():
    """
    获取所有 NPC 的 question_mark 状态
    """
    marks = {name: npc.question_mark for name, npc in NPCs.items()}
    return jsonify(marks)

@api_bp.route("/npc", methods=["GET"])
def get_visible_npcs():
    return jsonify(GameManager.show_npcs())

@api_bp.route("/stage", methods=["GET"])
def get_current_stage():
    return jsonify({"stage": GameManager.stage_ctl.stage})

@api_bp.route("/npc", methods=["GET"])
def get_visible_npcs():
    return jsonify(GameManager.show_npcs())

@api_bp.route("/stage", methods=["GET"])
def get_current_stage():
    return jsonify({"stage": GameManager.stage_ctl.stage})


# For testing only
# @api_bp.route("/answer", methods=["POST"])
# def forward_answer():
#     data: dict = request.get_json()
#     return jsonify({"response": judge_answer(**data)})
@api_bp.route("/answer", methods=["POST"])
def forward_answer():
    data: dict = request.get_json()
    if data is None:
        return jsonify({"error": "Invalid or missing JSON body"}), 400

    response = GameManager.end_game(murderer=data.get("murderer", ""), motivation=data.get("motivation", ""), method=data.get("method", ""))
    return jsonify(response)
