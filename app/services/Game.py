from .User import User
from .Guardian import Guardian
from .Stage import Stage
from .Scene import Scene
from .NPC import NPCs
from typing import List, Dict, Any

import json
import struct
import sys
import logging

logger = logging.getLogger(__name__)

# 发送数据包给 Judger
def send_to_judger(data, target=-1):
    length = len(data)
    header = struct.pack(">Ii", length, target)
    sys.stdout.buffer.write(header)
    sys.stdout.buffer.write(data)
    sys.stdout.flush()


# 接收judger发来的数据包
def receive_from_judger():
    header = sys.stdin.buffer.read(4)
    length = struct.unpack(">I", header)[0]
    data = sys.stdin.buffer.read(length)
    sys.stdin.buffer.flush()
    return data


# judger 向逻辑发送初始化信息
def receive_init_info():
    # 接收来自 Judger 的字节流数据
    init_info_bytes = receive_from_judger()
    # 将字节流解码成字符串
    init_info_str = init_info_bytes.decode("utf-8")
    # 将JSON格式的字符串解析为 python 数据类型
    init_info = json.loads(init_info_str)
    return init_info


# 逻辑向judger发送回合配置信息 default: 3s/2048bytes
def send_round_config(time: int = 3, length: int = 2048):
    round_config = {"state": 0, "time": time, "length": length}
    round_config_str = json.dumps(round_config)
    round_config_bytes = round_config_str.encode("utf-8")
    send_to_judger(round_config_bytes)


# 逻辑向 judger 发送正常回合消息 Only one player, player id = 0
def send_round_info(state: int, content: list[str]):
    round_info = {
        "state": state,
        "listen": 0,
        "player": 0,
        "content": content,
    }

    round_info_bytes = json.dumps(round_info).encode("utf-8")
    send_to_judger(round_info_bytes)


# judger 向逻辑发送 AI 正常或异常消息
def receive_ai_info():
    ai_info_bytes = receive_from_judger()
    ai_info_str = ai_info_bytes.decode("utf-8")
    ai_info = json.loads(ai_info_str)
    return ai_info


# 逻辑表示对局已结束，向 judger 请求 AI 结束状态
def request_ai_end_state():
    request_end = {"action": "request_end_state"}
    request_end_bytes = json.dumps(request_end).encode("utf-8")
    send_to_judger(request_end_bytes)


# judger 向逻辑回复 AI 结束状态
def receive_ai_end_state():
    ai_end_state_bytes = receive_from_judger()
    ai_end_state_str = ai_end_state_bytes.decode("utf-8")
    ai_end_state = json.loads(ai_end_state_str)
    return ai_end_state


# 逻辑向judger发送游戏结束信息
def send_game_end_info(end_info, end_state):
    game_end_info = {"state": -1, "end_info": end_info, "end_state": end_state}
    game_end_info_bytes = json.dumps(game_end_info).encode("utf-8")
    send_to_judger(game_end_info_bytes)



class Manager:
    def __init__(self, user_name: str = "福尔摩斯"):
        self.user = User(user_name)  # 用 evidence.json 初始化
        self.npclist = NPCs  # 用 FanMinMiN.json等初始化
        self.guardian = Guardian()
        self.stage_ctl = Stage()
        self.scene_ctl = Scene()  # 用 scene.json 初始化

    def chat(self, npc_name: str, question: str, use_evidences: List[str]) -> Dict[str, Any]:
        """使用指定证据与指定的NPC对话，返回NPC的回答，按需更新已有线索。
            会验证玩家是否拥有使用的证据；
            会调用Guardian验证输入合法性。
            - use_evidences: 使用的证据ID列表，int类型
        """
        # Validate: NPC name, eveidence availability, question legality
        if npc_name not in self.npclist:
            return {'response': "NPC不存在", 'evidence': []}
        if not self.user.check(use_evidences):
            return {'response': "所选证据不存在或未获得", 'evidence': []}
        if not self.guardian.safe(question):
            return {'response': "输入不合法", 'evidence': []}
        
        npc = self.npclist[npc_name]

        matched_response: int | None = npc.match_builtin_response(question, use_evidences)
        if matched_response is not None:
            logger.info(
                f"Matched response {matched_response} for {npc_name} with {use_evidences}"
            )
            response = npc.dialogues[matched_response]["response"]["reply"]
            # user add evidence npc.dialogues[matched_response]["response"]["unlock"]
            self.user.save(
                new_evidence=npc.dialogues[matched_response]["response"]["unlock"]
            )

            return {"response": response, "evidence": npc.dialogues[matched_response]["response"]["unlock"]}

        logger.info(f"No matched response for {npc_name} with {use_evidences}")
        max_try = 3
        response = None
        # response = jsonify({"response": npc.chat(question)})
        for i in range(max_try):
            try:
                response = {"response": npc.chat(question)}
            except Exception as e:
                logger.warning(
                    f"Parsing api response error: {e}. Retrying {i+1}/{max_try}..."
                )
            if response is not None:
                break
        return response or {}
    

    def save_asking(self, question: str, answer: str, evidence: list[int]) -> bool:
        pass

    def save_enter_scene(self, scene_num: int) -> bool:
        pass

    def save_get_item(self, item_id: str) -> bool:
        pass

    def visit_scene(self, scene_num: int) -> list:
        # Change param to scene id?
        return self.scene_ctl.object(scene_num)

    def get_item(self, item_id: str) -> str:
        pass

    def replay(self) -> list[dict]:
        pass


GameManager = Manager()
