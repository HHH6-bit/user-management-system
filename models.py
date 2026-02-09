from datetime import datetime
from app import db

class Company(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联任务
    tasks = db.relationship('Task', backref='company', lazy=True)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联用户
    users = db.relationship('User', secondary='task_user', backref=db.backref('tasks', lazy='dynamic'))
    # 关联消息
    messages = db.relationship('Message', backref='task', lazy=True)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)

class TaskUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    join_time = db.Column(db.DateTime, default=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')  # text或file
    file_path = db.Column(db.String(255), nullable=True)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联用户
    user = db.relationship('User', backref='messages', lazy=True)

class FriendRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending/accepted/rejected
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联用户
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_requests', lazy=True)
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_requests', lazy=True)

class Friendship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user1_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user2_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联用户
    user1 = db.relationship('User', foreign_keys=[user1_id], backref='friendships_as_user1', lazy=True)
    user2 = db.relationship('User', foreign_keys=[user2_id], backref='friendships_as_user2', lazy=True)

class PrivateMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')  # text/emoji
    create_time = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关联用户
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_private_messages', lazy=True)
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_private_messages', lazy=True)
