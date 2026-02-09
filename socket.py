from app import socketio, db
from flask_socketio import emit, join_room, leave_room
from flask import session
from app.models import PrivateMessage, User, Message
from datetime import datetime

@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('join_task')
def handle_join_task(data):
    task_id = data['task_id']
    join_room(task_id)
    print(f'User {session.get("username")} joined task {task_id}')

@socketio.on('leave_task')
def handle_leave_task(data):
    task_id = data['task_id']
    leave_room(task_id)
    print(f'User {session.get("username")} left task {task_id}')

@socketio.on('send_message')
def handle_send_message(data):
    task_id = data['task_id']
    message = data['message']
    username = session.get('username')
    
    # 保存消息到数据库
    new_message = Message(
        task_id=task_id,
        user_id=session['user_id'],
        content=message,
        message_type='text'
    )
    db.session.add(new_message)
    db.session.commit()
    
    # 广播消息给房间内所有用户
    emit('new_message', {
        'id': new_message.id,
        'username': username,
        'message': message,
        'create_time': new_message.create_time.strftime('%Y-%m-%d %H:%M:%S')
    }, room=task_id)

@socketio.on('join_private_chat')
def handle_join_private_chat(data):
    user_id = data['user_id']
    # 创建私人聊天房间，使用user_{min_id}_{max_id}格式确保唯一性
    min_id = min(session['user_id'], user_id)
    max_id = max(session['user_id'], user_id)
    room_name = f'user_{min_id}_{max_id}'
    join_room(room_name)
    print(f'User {session.get("username")} joined private chat with user {user_id}')

@socketio.on('leave_private_chat')
def handle_leave_private_chat(data):
    user_id = data['user_id']
    min_id = min(session['user_id'], user_id)
    max_id = max(session['user_id'], user_id)
    room_name = f'user_{min_id}_{max_id}'
    leave_room(room_name)
    print(f'User {session.get("username")} left private chat with user {user_id}')

@socketio.on('send_private_message')
def handle_send_private_message(data):
    receiver_id = data['receiver_id']
    message = data['message']
    message_type = data.get('message_type', 'text')
    
    # 保存消息到数据库
    new_message = PrivateMessage(
        sender_id=session['user_id'],
        receiver_id=receiver_id,
        content=message,
        message_type=message_type
    )
    db.session.add(new_message)
    db.session.commit()
    
    # 获取发送者信息
    sender = User.query.get(session['user_id'])
    
    # 创建私人聊天房间
    min_id = min(session['user_id'], receiver_id)
    max_id = max(session['user_id'], receiver_id)
    room_name = f'user_{min_id}_{max_id}'
    
    # 广播消息给房间内所有用户
    emit('new_private_message', {
        'id': new_message.id,
        'sender_id': session['user_id'],
        'sender_username': sender.username,
        'receiver_id': receiver_id,
        'content': message,
        'message_type': message_type,
        'create_time': new_message.create_time.strftime('%Y-%m-%d %H:%M:%S')
    }, room=room_name)

@socketio.on('delete_task_message')
def handle_delete_task_message(data):
    message_id = data['message_id']
    task_id = data['task_id']
    
    # 获取消息
    message = Message.query.get(message_id)
    if message and message.user_id == session['user_id']:
        # 删除消息
        db.session.delete(message)
        db.session.commit()
        
        # 广播消息删除通知
        emit('task_message_deleted', {
            'message_id': message_id
        }, room=task_id)

@socketio.on('clear_task_chat')
def handle_clear_task_chat(data):
    task_id = data['task_id']
    
    # 删除任务的所有消息
    messages = Message.query.filter_by(task_id=task_id).all()
    for message in messages:
        db.session.delete(message)
    db.session.commit()
    
    # 广播聊天记录清空通知
    emit('task_chat_cleared', {}, room=task_id)

@socketio.on('delete_message')
def handle_delete_message(data):
    message_id = data['message_id']
    user_id = data['user_id']
    
    # 删除消息
    message = PrivateMessage.query.get(message_id)
    if message and message.sender_id == session['user_id']:
        db.session.delete(message)
        db.session.commit()
        
        # 通知对方
        min_id = min(session['user_id'], user_id)
        max_id = max(session['user_id'], user_id)
        room_name = f'user_{min_id}_{max_id}'
        
        emit('message_deleted', {
            'message_id': message_id
        }, room=room_name)

@socketio.on('clear_chat_history')
def handle_clear_chat_history(data):
    user_id = data['user_id']
    
    # 删除聊天记录
    messages = PrivateMessage.query.filter(
        ((PrivateMessage.sender_id == session['user_id']) & (PrivateMessage.receiver_id == user_id)) |
        ((PrivateMessage.sender_id == user_id) & (PrivateMessage.receiver_id == session['user_id']))
    ).all()
    for msg in messages:
        db.session.delete(msg)
    db.session.commit()
    
    # 通知对方
    min_id = min(session['user_id'], user_id)
    max_id = max(session['user_id'], user_id)
    room_name = f'user_{min_id}_{max_id}'
    
    emit('chat_history_cleared', {}, room=room_name)
