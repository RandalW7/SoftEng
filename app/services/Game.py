from .User import User
from .Guardian import Guardian
from .Scene import Scene
from .Stage import Stage
from .NPC import NPCs, judge_answer
from typing import List, Dict, Any
from pathlib import Path

import json
import struct
import sys
import logging

logging.basicConfig(level=logging.INFO)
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
        self.scene_ctl = Scene()  # 用 scene.json 初始化

        self.stage_ctl = Stage(self.user)

        with open(Path("./data/evidences.json"), "r", encoding="utf-8") as f:
            data: dict = json.load(f)
        self.all_other_evidences = {
            eid for eid, info in data["evidences"].items() 
            if info.get("type") != "证言"
        }

    def chat(self, npc_name: str, question: str, use_evidences: List[str]) -> Dict[str, Any]:
        """使用指定证据与指定的NPC对话，返回NPC的回答，按需更新已有线索。若所得线索触发“系列线索”或解锁npc，则一并更新。
            会验证玩家是否拥有使用的证据；
            - use_evidences: 使用的证据ID列表 (List[str])
        """
        # Validate: NPC name & availability, evidence availability, //question legality
        if npc_name not in self.npclist:
            return {'response': "NPC不存在"}
        npc = self.npclist[npc_name]

        if npc.is_hidden:
            return {'response': "NPC未解锁"}
        if not set(use_evidences).issubset(self.all_other_evidences):
            return {'response': "所选证言证据不存在或者非证言"}
        
        logger.info(self.user.check(use_evidences))
        if self.user.check(use_evidences):
            return {'response': "所选证据未获得"}        

        new_evidences, response = npc.chat(use_evidences + self.user.has_evidence_testimony, question)

        new_other_evidences = [e for e in new_evidences if e in self.all_other_evidences]
        new_testimony_evidences = [e for e in new_evidences if e not in self.all_other_evidences]

        self.user.save(new_evidence_testimony=new_testimony_evidences, 
                       new_evidence_others=new_other_evidences, 
                       npc=npc_name, 
                       text_ques=question, 
                       text_answ=response)
        
        if("600" in new_evidences):
            self.npclist["萧定刚"].reveal()

        self.user.check_and_unlock(self.user)

        self.stage_ctl.update_stage()
            
        return {'response': response}
    
    def end_game(self, _murderer: str, _motivation: str, _method: str) -> Dict[str, Any]:
        correct = judge_answer(murderer=_murderer, motivation=_motivation, method=_method)

        #TODO: Save replay to given file path
        #TODO: score calculation
        pre_score:int = 100
        score:int = pre_score

        if(correct[0] and correct[2]):
            if(not correct[1]):
                score = int(pre_score * 0.6)
        else: 
            score = 0

        return {"murderer": correct[0], "motivation": correct[1], "method": correct[2]}
        
    def show_npcs(self):
        return [npcname for npcname, npc in self.npclist.items() if npc.is_hidden is False]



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
