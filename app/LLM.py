import os
from openai import OpenAI

endpoint: str = os.getenv("ENDPOINT", default="https://madmodel.cs.tsinghua.edu.cn/v1")
LLM_name: str = os.getenv("LLM_NAME", default="DeepSeek-R1-671B")
temperature = float(os.getenv("TEMPERATURE", default="0.6"))
repetition_penalty = float(os.getenv("REPETITION_PENALTY", default="1.2"))
stream = bool(os.getenv("STREAM", default="True"))
api_key = os.getenv("API_KEY")

client = OpenAI(base_url=endpoint, api_key=api_key)


def chat_with_LLM(chat: str) -> str:
    return (
        client.chat.completions.create(
            model=LLM_name,
            temperature=temperature,
            presence_penalty=repetition_penalty,
            # stream=stream,
            messages=[
                {"role": "system", "content": "你是一个猫娘。你要回答用户的问题。"},
                {"role": "user", "content": chat},
            ],
        )
        .choices[0]
        .message.content
    ) or (_ for _ in ()).throw(ValueError("LLM response is None."))
