# AgentBackend

## Setup
Platform: Linux x86-64  
Conda environment  
```bash
conda create -n agentbackend python==3.13
conda activate agentbackend
pip install -r requirements.txt
```

Database init
```bash
flask db init
flask db migrate
flask db upgrade
```

Database config:
- username: agent_user
- password: endbackagent
- database name: agentbackend
- host address: localhost

## Run
```bash
flask run --debug
```

## API
### 获取当前可见 NPC
- GET /api/npc
  - body: None
  - response: ["npc1", "npc2", ...]

### 向 NPC 对话
- POST /api/chat
  - body: {'chat': 'chat content', 'npc': npc_name, 'evidences': [evidences]}
  - response: {'response': 'chat response'}

### 提交最终答案
- POST /api/answer
  - body: {'murderer': 'npc name', 'motivation': 'description of motivation', 'method': 'description of murdering method'}
  - response: {'murderer': bool, 'motivation': bool, 'method': bool}

### 获取证言类线索，带分页
- GET /api/evidence/testimony
  - body: {'page': page_num, 'size': page_size}
  - response: 
    ```
    {
      "page": 1,
      "page_size": 10,
      "total": 32,
      "total_pages": 4,
      "items": [
        {"id": "101", "name": "...", "type": "证言", "content": "..."},
        {"id": "102", "name": "...", "type": "证言", "content": "..."}
      ]
    }
    ```

### 获取其他类线索，不带分页
- GET /api/evidence/others
  - body: None
  - response:
    ```
    {
      "evidences": [
        {"id": "301", "series": 3, "name": "evid_name", "type": "evid_type", "content": "evid_content"},
        {"id": "401", "series": 4, "name": "evid_name", "type": "evid_type", "content": "evid_content"}
      ]
    }
    ```

### 获取所有成就
- GET /api/evidence/achievement
  - body: None
  - response: 
    ```
    {
      "evidences": [
        {"id": "301", "series": 3, "name": "evid_name", "type": "evid_type", "content": "evid_content"},
        {"id": "401", "series": 4, "name": "evid_name", "type": "evid_type", "content": "evid_content"}
      ]
    }
    ```
 

### 获取当前 stage 
- GET /api/stage
  - body: None
  - response: {"stage": int}

### 获取当前 stage 的 NPC 问号情况
- GET /api/stage/marks
  - body: None
  - response: 
    ```
    {
      "npc name 1": bool,
      "npc name 2": bool,
    }
    ```
