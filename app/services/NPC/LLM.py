import os
from openai import OpenAI
import logging
from dotenv import load_dotenv
from .prompts import judge_prompt, answer_template
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()

endpoint: str = os.getenv("ENDPOINT", default="https://madmodel.cs.tsinghua.edu.cn/v1")
LLM_name: str = os.getenv("LLM_NAME", default="DeepSeek-R1-671B")
temperature = float(os.getenv("TEMPERATURE", default="0.6"))
repetition_penalty = float(os.getenv("REPETITION_PENALTY", default="1.2"))
stream = bool(os.getenv("STREAM", default="True"))
api_key = os.getenv("API_KEY")

client = OpenAI(base_url=endpoint, api_key=api_key)


def chat_with_LLM(system_prompt: str, chat: str) -> str:
    response = (
        client.chat.completions.create(
            model=LLM_name,
            temperature=temperature,
            presence_penalty=repetition_penalty,
            # stream=stream,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": chat},
            ],
        )
        .choices[0]
        .message.content
    ) or (_ for _ in ()).throw(ValueError("LLM response is None."))
    logger.info(response)
    left = response.find("{")
    right = response.rfind("}")
    response = response[left : right + 1]
    return response


def judge_answer(**kwargs) -> tuple[bool, bool, bool]:
    """judge the final answer of player

    Args:
        murderer (str) : the murderer
        motivation (str) : the motivation of murderer
        method (str) : the method of murdering

    Returns:
        tuple[bool,bool,bool] : judge result of 3 fields
    """
    response = client.chat.completions.create(
        model=LLM_name,
        temperature=temperature,
        presence_penalty=repetition_penalty,
        messages=[
            {"role": "system", "content": judge_prompt},
            {"role": "user", "content": answer_template.format(**kwargs)},
        ],
    ).choices[0].message.content or (_ for _ in ()).throw(
        ValueError("Judge result is None.")
    )
    logger.info(response)
    left = response.find("{")
    right = response.rfind("}")
    response = response[left : right + 1]
    body = json.loads(response)
    return body["murderer"], body["motivation"], body["method"]
