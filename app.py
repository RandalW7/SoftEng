from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)


@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"


# app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql+psycopg2://用户名:密码@主机地址/数据库名'
# Use MySQL in development
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://agent_user:endbackagent@localhost/agentbackend"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)
