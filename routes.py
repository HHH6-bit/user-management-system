from flask import render_template, redirect, url_for, request, flash, session
from app import app, db
from app.models import Company, Task, User, Message, FriendRequest, Friendship, PrivateMessage
from app.forms import CompanyForm, TaskForm, RegisterForm, LoginForm, AddUserForm, MessageForm, FileForm, EditUserForm, AddFriendForm, PrivateMessageForm
from app.utils import hash_password, check_password, save_file

# 首页
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 获取统计数据
    companies = Company.query.all()
    tasks = Task.query.all()
    users = User.query.all()
    # 获取当前用户的好友
    friendships1 = Friendship.query.filter_by(user1_id=session['user_id']).all()
    friendships2 = Friendship.query.filter_by(user2_id=session['user_id']).all()
    friends = []
    for fs in friendships1:
        friends.append(User.query.get(fs.user2_id))
    for fs in friendships2:
        friends.append(User.query.get(fs.user1_id))
    return render_template('index.html', companies=companies, tasks=tasks, users=users, friends=friends)

# 注册
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('用户名已存在')
            return redirect(url_for('register'))
        hashed_password = hash_password(form.password.data)
        new_user = User(username=form.username.data, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        flash('注册成功，请登录')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

# 登录
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password(user.password, form.password.data):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('index'))
        flash('用户名或密码错误')
    return render_template('login.html', form=form)

# 登出
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('login'))

# 公司管理
@app.route('/company', methods=['GET', 'POST'])
def company():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    form = CompanyForm()
    if form.validate_on_submit():
        new_company = Company(name=form.name.data)
        db.session.add(new_company)
        db.session.commit()
        flash('公司创建成功')
        return redirect(url_for('company'))
    companies = Company.query.all()
    return render_template('company.html', form=form, companies=companies)

# 任务管理
@app.route('/task', methods=['GET', 'POST'])
def task():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    form = TaskForm()
    form.company_id.choices = [(c.id, c.name) for c in Company.query.all()]
    form.members.choices = [(u.id, u.username) for u in User.query.all()]
    if form.validate_on_submit():
        new_task = Task(name=form.name.data, company_id=form.company_id.data)
        # 添加任务成员
        for member_id in form.members.data:
            user = User.query.get(member_id)
            if user:
                new_task.users.append(user)
        db.session.add(new_task)
        db.session.commit()
        flash('任务创建成功')
        return redirect(url_for('task'))
    # 获取当前用户有权访问的任务（自己创建的或作为成员的）
    current_user = User.query.get(session['user_id'])
    tasks = Task.query.filter((Task.users.contains(current_user))).all()
    return render_template('task.html', form=form, tasks=tasks)

# 任务详情
@app.route('/task/<int:task_id>', methods=['GET', 'POST'])
def task_detail(task_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    task = Task.query.get_or_404(task_id)
    
    # 检查用户是否是任务成员
    current_user = User.query.get(session['user_id'])
    if current_user not in task.users:
        flash('只有任务成员才能访问聊天功能')
        return redirect(url_for('task'))
    
    add_user_form = AddUserForm()
    message_form = MessageForm()
    file_form = FileForm()
    
    # 添加用户
    if add_user_form.validate_on_submit():
        user = User.query.filter_by(username=add_user_form.username.data).first()
        if user:
            if user not in task.users:
                task.users.append(user)
                db.session.commit()
                flash('用户添加成功')
            else:
                flash('用户已在任务中')
        else:
            flash('用户不存在')
        return redirect(url_for('task_detail', task_id=task_id))
    
    # 发送消息
    if message_form.validate_on_submit():
        new_message = Message(
            task_id=task_id,
            user_id=session['user_id'],
            content=message_form.content.data,
            message_type='text'
        )
        db.session.add(new_message)
        db.session.commit()
        return redirect(url_for('task_detail', task_id=task_id))
    
    # 上传文件
    if file_form.validate_on_submit():
        file = request.files['file']
        filename = save_file(file)
        if filename:
            new_message = Message(
                task_id=task_id,
                user_id=session['user_id'],
                content=filename,
                message_type='file',
                file_path=filename
            )
            db.session.add(new_message)
            db.session.commit()
            flash('文件上传成功')
        else:
            flash('文件上传失败')
        return redirect(url_for('task_detail', task_id=task_id))
    
    messages = Message.query.filter_by(task_id=task_id).order_by(Message.create_time).all()
    return render_template('chat.html', task=task, add_user_form=add_user_form, message_form=message_form, file_form=file_form, messages=messages)

# 删除公司
@app.route('/company/delete/<int:company_id>')
def delete_company(company_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    company = Company.query.get_or_404(company_id)
    db.session.delete(company)
    db.session.commit()
    flash('公司删除成功')
    return redirect(url_for('company'))

# 删除任务
@app.route('/task/delete/<int:task_id>')
def delete_task(task_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('任务删除成功')
    return redirect(url_for('task'))

# 用户管理
@app.route('/user')
def user_management():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    users = User.query.all()
    return render_template('user.html', users=users)

# 编辑用户
@app.route('/user/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get_or_404(user_id)
    form = EditUserForm()
    if form.validate_on_submit():
        # 检查用户名是否已存在
        if form.username.data != user.username:
            existing_user = User.query.filter_by(username=form.username.data).first()
            if existing_user:
                flash('用户名已存在')
                return redirect(url_for('edit_user', user_id=user_id))
        # 更新用户名
        user.username = form.username.data
        # 如果提供了新密码，更新密码
        if form.password.data:
            user.password = hash_password(form.password.data)
        db.session.commit()
        flash('用户信息更新成功')
        return redirect(url_for('user_management'))
    # 填充表单数据
    form.username.data = user.username
    return render_template('edit_user.html', form=form, user=user)

# 删除用户
@app.route('/user/delete/<int:user_id>')
def delete_user(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 不允许删除当前登录用户
    if user_id == session['user_id']:
        flash('不能删除当前登录用户')
        return redirect(url_for('user_management'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('用户删除成功')
    return redirect(url_for('user_management'))

# 好友管理
@app.route('/friends')
def friends():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 获取用户的好友请求
    received_requests = FriendRequest.query.filter_by(receiver_id=session['user_id'], status='pending').all()
    # 获取用户的好友列表
    friendships1 = Friendship.query.filter_by(user1_id=session['user_id']).all()
    friendships2 = Friendship.query.filter_by(user2_id=session['user_id']).all()
    friends = []
    for fs in friendships1:
        friends.append(User.query.get(fs.user2_id))
    for fs in friendships2:
        friends.append(User.query.get(fs.user1_id))
    add_friend_form = AddFriendForm()
    return render_template('friends.html', received_requests=received_requests, friends=friends, form=add_friend_form)

# 添加好友
@app.route('/friends/add', methods=['POST'])
def add_friend():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    form = AddFriendForm()
    if form.validate_on_submit():
        # 查找目标用户
        target_user = User.query.filter_by(username=form.username.data).first()
        if not target_user:
            flash('用户不存在')
            return redirect(url_for('friends'))
        # 不能添加自己
        if target_user.id == session['user_id']:
            flash('不能添加自己为好友')
            return redirect(url_for('friends'))
        # 检查是否已经是好友
        friendship1 = Friendship.query.filter_by(user1_id=session['user_id'], user2_id=target_user.id).first()
        friendship2 = Friendship.query.filter_by(user1_id=target_user.id, user2_id=session['user_id']).first()
        if friendship1 or friendship2:
            flash('已经是好友了')
            return redirect(url_for('friends'))
        # 检查是否已经发送过请求
        existing_request = FriendRequest.query.filter_by(
            sender_id=session['user_id'], 
            receiver_id=target_user.id, 
            status='pending'
        ).first()
        if existing_request:
            flash('已经发送过好友请求')
            return redirect(url_for('friends'))
        # 发送好友请求
        new_request = FriendRequest(
            sender_id=session['user_id'],
            receiver_id=target_user.id,
            status='pending'
        )
        db.session.add(new_request)
        db.session.commit()
        flash('好友请求已发送')
        return redirect(url_for('friends'))
    return redirect(url_for('friends'))

# 处理好友请求
@app.route('/friends/request/<int:request_id>/<action>')
def handle_friend_request(request_id, action):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    friend_request = FriendRequest.query.get_or_404(request_id)
    # 确保只能处理自己收到的请求
    if friend_request.receiver_id != session['user_id']:
        flash('无权处理此请求')
        return redirect(url_for('friends'))
    if action == 'accept':
        # 接受请求，创建好友关系
        friend_request.status = 'accepted'
        # 创建好友关系，确保user1_id < user2_id，避免重复
        if session['user_id'] < friend_request.sender_id:
            new_friendship = Friendship(
                user1_id=session['user_id'],
                user2_id=friend_request.sender_id
            )
        else:
            new_friendship = Friendship(
                user1_id=friend_request.sender_id,
                user2_id=session['user_id']
            )
        db.session.add(new_friendship)
        flash('好友请求已接受')
    elif action == 'reject':
        # 拒绝请求
        friend_request.status = 'rejected'
        flash('好友请求已拒绝')
    else:
        flash('无效操作')
        return redirect(url_for('friends'))
    db.session.commit()
    return redirect(url_for('friends'))

# 删除好友
@app.route('/friends/delete/<int:friend_id>')
def delete_friend(friend_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 查找好友关系
    friendship1 = Friendship.query.filter_by(user1_id=session['user_id'], user2_id=friend_id).first()
    friendship2 = Friendship.query.filter_by(user1_id=friend_id, user2_id=session['user_id']).first()
    if friendship1:
        db.session.delete(friendship1)
    elif friendship2:
        db.session.delete(friendship2)
    else:
        flash('好友关系不存在')
        return redirect(url_for('friends'))
    db.session.commit()
    flash('好友已删除')
    return redirect(url_for('friends'))

# 一对一聊天
@app.route('/chat/<int:user_id>')
def private_chat(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 检查是否是好友
    friendship1 = Friendship.query.filter_by(user1_id=session['user_id'], user2_id=user_id).first()
    friendship2 = Friendship.query.filter_by(user1_id=user_id, user2_id=session['user_id']).first()
    if not friendship1 and not friendship2:
        flash('只能与好友聊天')
        return redirect(url_for('friends'))
    # 获取聊天对象信息
    chat_user = User.query.get_or_404(user_id)
    # 获取聊天记录
    messages = PrivateMessage.query.filter(
        ((PrivateMessage.sender_id == session['user_id']) & (PrivateMessage.receiver_id == user_id)) |
        ((PrivateMessage.sender_id == user_id) & (PrivateMessage.receiver_id == session['user_id']))
    ).order_by(PrivateMessage.create_time).all()
    # 获取好友列表
    friendships1 = Friendship.query.filter_by(user1_id=session['user_id']).all()
    friendships2 = Friendship.query.filter_by(user2_id=session['user_id']).all()
    friends = []
    for fs in friendships1:
        friends.append(User.query.get(fs.user2_id))
    for fs in friendships2:
        friends.append(User.query.get(fs.user1_id))
    form = PrivateMessageForm()
    return render_template('private_chat.html', chat_user=chat_user, messages=messages, form=form, friends=friends)

# 删除私人消息
@app.route('/chat/message/delete/<int:message_id>')
def delete_private_message(message_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    message = PrivateMessage.query.get_or_404(message_id)
    # 只能删除自己发送的消息
    if message.sender_id != session['user_id']:
        flash('无权删除此消息')
        return redirect(request.referrer or url_for('friends'))
    db.session.delete(message)
    db.session.commit()
    flash('消息已删除')
    return redirect(request.referrer or url_for('friends'))

# 清空聊天记录
@app.route('/chat/clear/<int:user_id>')
def clear_chat_history(user_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # 删除双方的聊天记录
    messages = PrivateMessage.query.filter(
        ((PrivateMessage.sender_id == session['user_id']) & (PrivateMessage.receiver_id == user_id)) |
        ((PrivateMessage.sender_id == user_id) & (PrivateMessage.receiver_id == session['user_id']))
    ).all()
    for msg in messages:
        db.session.delete(msg)
    db.session.commit()
    flash('聊天记录已清空')
    return redirect(url_for('private_chat', user_id=user_id))
