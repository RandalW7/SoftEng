from . import prompts
import json
from .npc import NPC
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

npc_names = [
    "FanMinMin",
    "DengDaLing",
    "CuiAnYan",
    "BaiJingTing",
    "XiaoDingAng",
    "XiaoDingGang",
    "YeWenXiao",
]


def build_npc(name: str, dest: dict[str, NPC]) -> None:
    """Read NPC data from json, and build a new NPC to destination dict"""
    with open(f"./data/{name}.json", "r") as npc_data:
        npc_json: dict = json.loads(npc_data.read())
    npc_promts = prompts.base_prompt.format(
        settings=prompts.settings,
        character=npc_json["character"],
    )
    dest[name] = NPC(
        name, npc_promts, npc_json["dialogues"], npc_json["character"]["ifHidden"]
    )
    dest[name]._embed_questions()


NPCs: dict[str, NPC] = {}
for name in npc_names:
    build_npc(name, NPCs)

NPCs["catgirl"] = NPC(
    "catgirl",
    prompts.base_prompt.format(settings="你是玩家的猫娘", character="你是一个猫娘"),
    [],
    False,
)

logger.info(f"Built {len(NPCs)}/7 NPCs successfully")
