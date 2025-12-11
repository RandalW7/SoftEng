from flask import Flask
from .extensions import db, migrate
from .routers import main_bp, api_bp, evidence_bp, stage_bp
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S",
)

load_dotenv()
app = Flask(__name__)

# app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://用户名:密码@主机地址/数据库名'
# Use MySQL in development
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://agent_user:endbackagent@localhost/agentbackend"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
migrate.init_app(app, db)

app.register_blueprint(main_bp)
app.register_blueprint(api_bp)
app.register_blueprint(evidence_bp)
app.register_blueprint(stage_bp)
