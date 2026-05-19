from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)

    # Связи
    tests_created = db.relationship('Test', backref='creator', lazy=True)
    attempts = db.relationship('Attempt', backref='user', lazy=True)

    def __repr__(self):
        return f"User('{self.username}', '{self.email}')"


class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    code = db.Column(db.String(20), unique=True, nullable=False)  # код-пароль
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    deadline = db.Column(db.DateTime, nullable=True)  # Дедлайн (может быть пустым = бессрочный)

    # Связи
    questions = db.relationship('Question', backref='test', lazy=True, cascade='all, delete-orphan')
    attempts = db.relationship('Attempt', backref='test', lazy=True, cascade='all, delete-orphan')


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(300), nullable=False)
    option1 = db.Column(db.String(100), nullable=False)
    option2 = db.Column(db.String(100), nullable=False)
    option3 = db.Column(db.String(100), nullable=False)
    option4 = db.Column(db.String(100), nullable=False)
    correct = db.Column(db.Integer, nullable=False)  # 1, 2, 3 или 4
    explanation = db.Column(db.Text, nullable=True)  # объяснение правильного ответа
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'))


class Attempt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'))
    score = db.Column(db.Integer)  # количество правильных ответов
    total = db.Column(db.Integer)  # всего вопросов
    date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Attempt(user={self.user_id}, test={self.test_id}, score={self.score}/{self.total})"