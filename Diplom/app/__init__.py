from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

app = Flask(__name__)

# Настройки
app.config['SECRET_KEY'] = 'мой-секретный-ключ-диплом-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'

# Создаем объекты
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите чтобы продолжить'
login_manager.login_message_category = 'info'

from app import routes