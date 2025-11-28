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
