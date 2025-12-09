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
- POST /api/chat
  - body: {'chat': 'chat content', 'npc': npc_name, 'evidences': [evidences]}
  - response: {'response': 'chat response'}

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
 