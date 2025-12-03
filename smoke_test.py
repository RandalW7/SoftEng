"""简单 Flask 冒烟测试脚本

运行方式：
    cd /home/wander/SoftEng/agentbackend
    # 确保已经设置好环境变量（尤其是 API_KEY）, 并安装依赖
    # pip install -r requirements.txt
    python smoke_test.py

测试内容：
1. 导入 Flask 应用（app/__init__.py）
2. 使用 Flask 自带的 test_client 调用：
   - GET  /          —— 检查项目能启动
   - POST /api/chat  —— 检查对话接口能正常返回 JSON
"""

from __future__ import annotations

import json
import os

from app import app


def main() -> None:
    # 可选：提示一下关键环境变量，尤其是 LLM/数据库相关
    print("[smoke] FLASK_ENV: ", os.getenv("FLASK_ENV"))
    print("[smoke] API_KEY is set: ", bool(os.getenv("API_KEY")))

    # 使用 Flask 的测试客户端，不需要真的启动 http 服务器
    with app.test_client() as client:
        # 1. 测试根路由
        print("[smoke] Requesting GET /")
        resp_root = client.get("/")
        assert resp_root.status_code == 200, f"GET / status != 200, got {resp_root.status_code}"
        print("[smoke] GET / OK, response:", resp_root.data.decode("utf-8", errors="ignore"))

        # 2. 测试 /api/chat
        #    这里用一个应该命中内置对话的请求，避免必然走 LLM（网络依赖）
        payload = {
            "npc": "FanMinMin",          # 确保在 NPC 列表中存在
            "evidences": [],
            "chat": "Rose是个怎样的人？",  # FanMinMin.json 里已有的内置问句
        }
        print("[smoke] Requesting POST /api/chat with:", payload)
        resp_chat = client.post("/api/chat", json=payload)
        assert resp_chat.status_code == 200, f"POST /api/chat status != 200, got {resp_chat.status_code}"

        try:
            data = resp_chat.get_json()
        except Exception:
            # 兜底解析
            data = json.loads(resp_chat.data.decode("utf-8", errors="ignore"))

        assert isinstance(data, dict), "Response JSON is not an object"
        assert "response" in data, "Response JSON has no 'response' field"

        print("[smoke] POST /api/chat OK, NPC response:", data["response"])

    print("[smoke] ✅ Flask 应用可以正常导入，并且 / 与 /api/chat 都工作正常。")


if __name__ == "__main__":
    main()
