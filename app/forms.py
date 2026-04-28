# -*- coding: utf-8 -*-
"""
高校宿舍管理系统表单类
定义所有表单的 WTForms 类
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms import IntegerField, DecimalField, DateField, DateTimeField
from wtforms.validators import DataRequired, Length, Email, EqualTo, NumberRange
from wtforms.validators import Optional, InputRequired
from app.models import User, Student


class LoginForm(FlaskForm):
    """
    登录表单
    """
    username = StringField(
        '用户名',
        validators=[DataRequired(message='请输入用户名'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '请输入用户名/学号'}
    )
    password = PasswordField(
        '密码',
        validators=[DataRequired(message='请输入密码')],
        render_kw={'class': 'form-control', 'placeholder': '请输入密码'}
    )
    submit = SubmitField('登录', render_kw={'class': 'btn btn-primary btn-block'})


class RegistrationForm(FlaskForm):
    """
    注册表单（学生注册）
    """
    username = StringField(
        '学号',
        validators=[DataRequired(message='请输入学号'), Length(1, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入学号'}
    )
    password = PasswordField(
        '密码',
        validators=[
            DataRequired(message='请输入密码'),
            Length(min=6, max=20, message='密码长度应为6-20位')
        ],
        render_kw={'class': 'form-control', 'placeholder': '请输入密码'}
    )
    password2 = PasswordField(
        '确认密码',
        validators=[
            DataRequired(message='请确认密码'),
            EqualTo('password', message='两次输入的密码不一致')
        ],
        render_kw={'class': 'form-control', 'placeholder': '请再次输入密码'}
    )
    name = StringField(
        '姓名',
        validators=[DataRequired(message='请输入姓名'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '请输入姓名'}
    )
    gender = SelectField(
        '性别',
        choices=[('男', '男'), ('女', '女')],
        validators=[DataRequired(message='请选择性别')],
        render_kw={'class': 'form-control'}
    )
    class_name = StringField(
        '班级',
        validators=[DataRequired(message='请输入班级'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '如：计算机2101班'}
    )
    major = StringField(
        '专业',
        validators=[DataRequired(message='请输入专业'), Length(1, 100)],
        render_kw={'class': 'form-control', 'placeholder': '如：计算机科学与技术'}
    )
    phone = StringField(
        '联系电话',
        validators=[Length(0, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入联系电话（选填）'}
    )
    email = StringField(
        '邮箱',
        validators=[Optional(), Email(message='请输入有效的邮箱地址')],
        render_kw={'class': 'form-control', 'placeholder': '请输入邮箱（选填）'}
    )
    submit = SubmitField('注册', render_kw={'class': 'btn btn-primary btn-block'})
    
    def validate_username(self, field):
        """验证用户名（学号）是否已存在"""
        user = User.query.filter_by(username=field.data).first()
        if user:
            raise ValueError('该学号已被注册')
    
    def validate_student_id(self, field):
        """验证学号是否已存在于学生表"""
        student = Student.query.filter_by(student_id=field.data).first()
        if student:
            raise ValueError('该学号已存在')


class ChangePasswordForm(FlaskForm):
    """
    修改密码表单
    """
    old_password = PasswordField(
        '原密码',
        validators=[DataRequired(message='请输入原密码')],
        render_kw={'class': 'form-control', 'placeholder': '请输入原密码'}
    )
    new_password = PasswordField(
        '新密码',
        validators=[
            DataRequired(message='请输入新密码'),
            Length(min=6, max=20, message='密码长度应为6-20位')
        ],
        render_kw={'class': 'form-control', 'placeholder': '请输入新密码'}
    )
    new_password2 = PasswordField(
        '确认新密码',
        validators=[
            DataRequired(message='请确认新密码'),
            EqualTo('new_password', message='两次输入的新密码不一致')
        ],
        render_kw={'class': 'form-control', 'placeholder': '请再次输入新密码'}
    )
    submit = SubmitField('修改密码', render_kw={'class': 'btn btn-primary'})


class BuildingForm(FlaskForm):
    """
    楼栋信息表单
    """
    building_name = StringField(
        '楼栋名称',
        validators=[DataRequired(message='请输入楼栋名称'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '如：1号楼'}
    )
    building_type = SelectField(
        '楼栋类型',
        choices=[('男生宿舍', '男生宿舍'), ('女生宿舍', '女生宿舍'), ('混合宿舍', '混合宿舍')],
        validators=[DataRequired(message='请选择楼栋类型')],
        render_kw={'class': 'form-control'}
    )
    total_floors = IntegerField(
        '总楼层数',
        validators=[
            DataRequired(message='请输入总楼层数'),
            NumberRange(min=1, max=20, message='楼层数应在1-20之间')
        ],
        render_kw={'class': 'form-control', 'placeholder': '如：6'}
    )
    rooms_per_floor = IntegerField(
        '每层房间数',
        validators=[
            DataRequired(message='请输入每层房间数'),
            NumberRange(min=1, max=50, message='每层房间数应在1-50之间')
        ],
        render_kw={'class': 'form-control', 'placeholder': '如：20'}
    )
    description = TextAreaField(
        '楼栋描述',
        validators=[Length(0, 500)],
        render_kw={'class': 'form-control', 'rows': 3, 'placeholder': '请输入楼栋描述（选填）'}
    )
    manager_name = StringField(
        '楼管姓名',
        validators=[Length(0, 50)],
        render_kw={'class': 'form-control', 'placeholder': '请输入楼管姓名（选填）'}
    )
    manager_phone = StringField(
        '楼管电话',
        validators=[Length(0, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入楼管电话（选填）'}
    )
    submit = SubmitField('保存', render_kw={'class': 'btn btn-primary'})


class DormitoryForm(FlaskForm):
    """
    宿舍信息表单
    """
    dormitory_no = StringField(
        '宿舍编号',
        validators=[DataRequired(message='请输入宿舍编号'), Length(1, 20)],
        render_kw={'class': 'form-control', 'placeholder': '如：101、203'}
    )
    building_id = SelectField(
        '所属楼栋',
        coerce=int,
        validators=[DataRequired(message='请选择所属楼栋')],
        render_kw={'class': 'form-control'}
    )
    floor = IntegerField(
        '所在楼层',
        validators=[
            DataRequired(message='请输入所在楼层'),
            NumberRange(min=1, max=20, message='楼层应在1-20之间')
        ],
        render_kw={'class': 'form-control', 'placeholder': '如：1'}
    )
    room_type = SelectField(
        '房间类型',
        choices=[('2人间', '2人间'), ('4人间', '4人间'), ('6人间', '6人间'), ('8人间', '8人间')],
        validators=[DataRequired(message='请选择房间类型')],
        render_kw={'class': 'form-control'}
    )
    total_beds = IntegerField(
        '总床位数',
        validators=[
            DataRequired(message='请输入总床位数'),
            NumberRange(min=1, max=8, message='床位数应在1-8之间')
        ],
        render_kw={'class': 'form-control', 'placeholder': '如：4'}
    )
    price_per_month = DecimalField(
        '每月住宿费（元）',
        validators=[
            DataRequired(message='请输入每月住宿费'),
            NumberRange(min=0, message='住宿费不能为负数')
        ],
        places=2,
        render_kw={'class': 'form-control', 'placeholder': '如：800.00'}
    )
    facilities = TextAreaField(
        '房间设施',
        validators=[Length(0, 500)],
        render_kw={'class': 'form-control', 'rows': 3, 'placeholder': '请输入房间设施描述（选填）'}
    )
    submit = SubmitField('保存', render_kw={'class': 'btn btn-primary'})


class StudentForm(FlaskForm):
    """
    学生信息表单
    """
    student_id = StringField(
        '学号',
        validators=[DataRequired(message='请输入学号'), Length(1, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入学号'}
    )
    name = StringField(
        '姓名',
        validators=[DataRequired(message='请输入姓名'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '请输入姓名'}
    )
    gender = SelectField(
        '性别',
        choices=[('男', '男'), ('女', '女')],
        validators=[DataRequired(message='请选择性别')],
        render_kw={'class': 'form-control'}
    )
    class_name = StringField(
        '班级',
        validators=[DataRequired(message='请输入班级'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '如：计算机2101班'}
    )
    major = StringField(
        '专业',
        validators=[DataRequired(message='请输入专业'), Length(1, 100)],
        render_kw={'class': 'form-control', 'placeholder': '如：计算机科学与技术'}
    )
    phone = StringField(
        '联系电话',
        validators=[Length(0, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入联系电话（选填）'}
    )
    email = StringField(
        '邮箱',
        validators=[Optional(), Email(message='请输入有效的邮箱地址')],
        render_kw={'class': 'form-control', 'placeholder': '请输入邮箱（选填）'}
    )
    submit = SubmitField('保存', render_kw={'class': 'btn btn-primary'})


class CheckInForm(FlaskForm):
    """
    入住登记表单
    """
    student_id = SelectField(
        '选择学生',
        coerce=int,
        validators=[DataRequired(message='请选择学生')],
        render_kw={'class': 'form-control'}
    )
    dormitory_id = SelectField(
        '选择宿舍',
        coerce=int,
        validators=[DataRequired(message='请选择宿舍')],
        render_kw={'class': 'form-control'}
    )
    bed_no = IntegerField(
        '床位号',
        validators=[
            DataRequired(message='请输入床位号'),
            NumberRange(min=1, max=8, message='床位号应在1-8之间')
        ],
        render_kw={'class': 'form-control', 'placeholder': '如：1'}
    )
    check_in_date = DateField(
        '入住日期',
        validators=[DataRequired(message='请选择入住日期')],
        format='%Y-%m-%d',
        render_kw={'class': 'form-control', 'type': 'date'}
    )
    submit = SubmitField('确认入住', render_kw={'class': 'btn btn-primary'})


class RoomChangeForm(FlaskForm):
    """
    宿舍调换申请表单
    """
    target_dormitory_id = SelectField(
        '目标宿舍',
        coerce=int,
        validators=[DataRequired(message='请选择目标宿舍')],
        render_kw={'class': 'form-control'}
    )
    reason = TextAreaField(
        '调换原因',
        validators=[
            DataRequired(message='请输入调换原因'),
            Length(1, 500, message='原因描述应在1-500字之间')
        ],
        render_kw={'class': 'form-control', 'rows': 4, 'placeholder': '请详细说明调换原因'}
    )
    submit = SubmitField('提交申请', render_kw={'class': 'btn btn-primary'})


class RepairForm(FlaskForm):
    """
    报修申请表单
    """
    repair_type = SelectField(
        '报修类型',
        choices=[
            ('水电维修', '水电维修'),
            ('家具维修', '家具维修'),
            ('门窗维修', '门窗维修'),
            ('网络维修', '网络维修'),
            ('其他', '其他')
        ],
        validators=[DataRequired(message='请选择报修类型')],
        render_kw={'class': 'form-control'}
    )
    description = TextAreaField(
        '问题描述',
        validators=[
            DataRequired(message='请输入问题描述'),
            Length(1, 500, message='问题描述应在1-500字之间')
        ],
        render_kw={'class': 'form-control', 'rows': 4, 'placeholder': '请详细描述需要维修的问题'}
    )
    contact_phone = StringField(
        '联系电话',
        validators=[DataRequired(message='请输入联系电话'), Length(1, 20)],
        render_kw={'class': 'form-control', 'placeholder': '请输入联系电话'}
    )
    submit = SubmitField('提交报修', render_kw={'class': 'btn btn-primary'})


class FeeForm(FlaskForm):
    """
    费用记录表单
    """
    student_id = SelectField(
        '选择学生',
        coerce=int,
        validators=[DataRequired(message='请选择学生')],
        render_kw={'class': 'form-control'}
    )
    fee_type = SelectField(
        '费用类型',
        choices=[('住宿费', '住宿费'), ('水电费', '水电费'), ('维修费', '维修费')],
        validators=[DataRequired(message='请选择费用类型')],
        render_kw={'class': 'form-control'}
    )
    amount = DecimalField(
        '金额（元）',
        validators=[
            DataRequired(message='请输入金额'),
            NumberRange(min=0, message='金额不能为负数')
        ],
        places=2,
        render_kw={'class': 'form-control', 'placeholder': '如：800.00'}
    )
    billing_month = DateField(
        '计费月份',
        validators=[DataRequired(message='请选择计费月份')],
        format='%Y-%m-%d',
        render_kw={'class': 'form-control', 'type': 'date'}
    )
    due_date = DateField(
        '缴费截止日期',
        validators=[DataRequired(message='请选择缴费截止日期')],
        format='%Y-%m-%d',
        render_kw={'class': 'form-control', 'type': 'date'}
    )
    remark = TextAreaField(
        '备注',
        validators=[Length(0, 200)],
        render_kw={'class': 'form-control', 'rows': 2, 'placeholder': '备注（选填）'}
    )
    submit = SubmitField('保存', render_kw={'class': 'btn btn-primary'})


class AuditForm(FlaskForm):
    """
    审核表单
    """
    status = SelectField(
        '审核结果',
        choices=[('已同意', '同意'), ('已拒绝', '拒绝')],
        validators=[DataRequired(message='请选择审核结果')],
        render_kw={'class': 'form-control'}
    )
    comment = TextAreaField(
        '审核意见',
        validators=[Length(0, 500)],
        render_kw={'class': 'form-control', 'rows': 3, 'placeholder': '请输入审核意见（选填）'}
    )
    submit = SubmitField('确认审核', render_kw={'class': 'btn btn-primary'})


class RepairHandleForm(FlaskForm):
    """
    报修处理表单
    """
    handler_name = StringField(
        '维修人员姓名',
        validators=[DataRequired(message='请输入维修人员姓名'), Length(1, 50)],
        render_kw={'class': 'form-control', 'placeholder': '请输入维修人员姓名'}
    )
    submit_start = SubmitField('开始处理', render_kw={'class': 'btn btn-warning'})


class RepairCompleteForm(FlaskForm):
    """
    报修完成表单
    """
    handler_comment = TextAreaField(
        '维修备注',
        validators=[Length(0, 500)],
        render_kw={'class': 'form-control', 'rows': 3, 'placeholder': '请输入维修备注（选填）'}
    )
    cost = DecimalField(
        '维修费用（元）',
        validators=[NumberRange(min=0, message='维修费用不能为负数')],
        places=2,
        default=0.00,
        render_kw={'class': 'form-control', 'placeholder': '如：50.00'}
    )
    submit_complete = SubmitField('完成维修', render_kw={'class': 'btn btn-success'})
