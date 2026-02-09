from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, FileField
from wtforms.validators import DataRequired, Length, EqualTo

class CompanyForm(FlaskForm):
    name = StringField('公司名称', validators=[DataRequired(), Length(min=2, max=100)])
    submit = SubmitField('创建')

from wtforms import SelectMultipleField, widgets

class TaskForm(FlaskForm):
    name = StringField('任务名称', validators=[DataRequired(), Length(min=2, max=100)])
    company_id = SelectField('所属公司', coerce=int, validators=[DataRequired()])
    members = SelectMultipleField('任务成员', coerce=int, validators=[], widget=widgets.ListWidget(prefix_label=False), option_widget=widgets.CheckboxInput())
    submit = SubmitField('创建')

class RegisterForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(min=2, max=50)])
    password = PasswordField('密码', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('确认密码', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('注册')

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired()])
    password = PasswordField('密码', validators=[DataRequired()])
    submit = SubmitField('登录')

class AddUserForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired()])
    submit = SubmitField('添加')

class MessageForm(FlaskForm):
    content = StringField('消息内容', validators=[DataRequired()])
    submit = SubmitField('发送')

class FileForm(FlaskForm):
    file = FileField('选择文件', validators=[DataRequired()])
    submit = SubmitField('上传')

class EditUserForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(min=2, max=50)])
    password = PasswordField('密码', validators=[Length(min=6)])
    confirm_password = PasswordField('确认密码', validators=[EqualTo('password')])
    submit = SubmitField('更新')

class AddFriendForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(min=2, max=50)])
    submit = SubmitField('添加好友')

class PrivateMessageForm(FlaskForm):
    content = StringField('消息内容', validators=[DataRequired()])
    submit = SubmitField('发送')
