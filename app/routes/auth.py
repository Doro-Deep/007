# -*- coding: utf-8 -*-
"""
认证路由模块
处理用户登录、注册、登出等认证相关功能
"""

from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Student, SystemLog
from app.forms import LoginForm, RegistrationForm, ChangePasswordForm

auth = Blueprint('auth', __name__)


@auth.route('/login', methods=['GET', 'POST'])
def login():
    """
    登录页面
    处理用户登录请求
    """
    # 如果用户已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    
    # 处理表单提交
    if form.validate_on_submit():
        # 根据用户名查询用户
        user = User.query.filter_by(username=form.username.data).first()
        
        # 验证用户和密码
        if user is None:
            flash('用户不存在，请检查用户名', 'danger')
            return render_template('auth/login.html', form=form)
        
        if not user.verify_password(form.password.data):
            flash('密码错误，请重新输入', 'danger')
            return render_template('auth/login.html', form=form)
        
        if not user.is_active():
            flash('该账号已被禁用，请联系管理员', 'danger')
            return render_template('auth/login.html', form=form)
        
        # 登录成功
        login_user(user)
        flash(f'欢迎回来，{user.username}！', 'success')
        
        # 记录登录日志
        SystemLog.create_log(
            user=user,
            operation='用户登录',
            module='认证模块',
            detail=f'用户 {user.username} 登录系统',
            ip_address=request.remote_addr
        )
        
        # 重定向到登录前请求的页面或首页
        next_page = request.args.get('next')
        if next_page and next_page.startswith('/'):
            return redirect(next_page)
        return redirect(url_for('main.index'))
    
    # GET 请求，显示登录表单
    return render_template('auth/login.html', form=form)


@auth.route('/register', methods=['GET', 'POST'])
def register():
    """
    注册页面
    处理学生注册请求
    """
    # 如果用户已登录，重定向到首页
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    
    # 处理表单提交
    if form.validate_on_submit():
        try:
            # 创建用户
            user = User(
                username=form.username.data,
                password=form.password.data,
                role='student'
            )
            db.session.add(user)
            db.session.flush()  # 刷新以获取用户ID
            
            # 创建学生信息
            student = Student(
                student_id=form.username.data,  # 学号作为用户名
                name=form.name.data,
                gender=form.gender.data,
                class_name=form.class_name.data,
                major=form.major.data,
                phone=form.phone.data,
                email=form.email.data,
                user_id=user.id
            )
            db.session.add(student)
            db.session.commit()
            
            flash('注册成功！请登录', 'success')
            
            # 记录注册日志
            SystemLog.create_log(
                user=user,
                operation='用户注册',
                module='认证模块',
                detail=f'学生 {form.name.data}（学号：{form.username.data}）注册成功',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('auth.login'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'注册失败：{str(e)}', 'danger')
    
    # GET 请求，显示注册表单
    return render_template('auth/register.html', form=form)


@auth.route('/logout')
@login_required
def logout():
    """
    登出功能
    """
    username = current_user.username
    
    # 记录登出日志
    SystemLog.create_log(
        user=current_user,
        operation='用户登出',
        module='认证模块',
        detail=f'用户 {username} 退出系统',
        ip_address=request.remote_addr
    )
    
    logout_user()
    flash('您已成功登出', 'info')
    
    return redirect(url_for('auth.login'))


@auth.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """
    修改密码页面
    """
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        # 验证原密码
        if current_user.verify_password(form.old_password.data):
            # 更新密码
            current_user.password = form.new_password.data
            db.session.commit()
            
            flash('密码修改成功！请重新登录', 'success')
            
            # 记录修改密码日志
            SystemLog.create_log(
                user=current_user,
                operation='修改密码',
                module='认证模块',
                detail=f'用户 {current_user.username} 修改了密码',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('auth.logout'))
        else:
            flash('原密码错误，请重新输入', 'danger')
    
    return render_template('auth/change_password.html', form=form)


@auth.route('/profile')
@login_required
def profile():
    """
    个人信息页面
    """
    # 管理员查看个人信息
    if current_user.is_admin():
        return render_template('auth/profile.html', user=current_user)
    
    # 学生查看个人信息
    student = Student.query.filter_by(user_id=current_user.id).first()
    return render_template('auth/profile.html', user=current_user, student=student)
