# -*- coding: utf-8 -*-
"""
主路由模块
处理系统首页、仪表盘等页面
"""

from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.routing import BuildError
from app.models import Building, Dormitory, Student, Repair, Fee, RoomChange, SystemLog
from app import db

main = Blueprint('main', __name__)


def safe_redirect(endpoint, default_endpoint='auth.login', **kwargs):
    """
    安全的重定向函数
    处理端点不存在的情况
    :param endpoint: 目标端点
    :param default_endpoint: 默认端点（失败时使用）
    :param kwargs: url_for 的参数
    :return: redirect 响应
    """
    try:
        # 尝试构建 URL
        url = url_for(endpoint, **kwargs)
        return redirect(url)
    except BuildError as e:
        # 端点不存在时的处理
        current_app.logger.error(f"路由端点 '{endpoint}' 不存在: {str(e)}")
        flash('系统路由配置错误，请联系管理员', 'danger')
        try:
            return redirect(url_for(default_endpoint))
        except BuildError:
            # 连默认端点都不存在，返回首页
            return redirect('/')


def get_user_dashboard_redirect():
    """
    根据用户角色获取对应的仪表盘重定向
    :return: redirect 响应
    """
    # 检查是否已登录
    if not current_user.is_authenticated:
        return safe_redirect('auth.login')
    
    # 检查用户状态
    if not current_user.is_active():
        flash('您的账户已被禁用，请联系管理员', 'danger')
        return safe_redirect('auth.login')
    
    # 检查角色是否是管理员
    if hasattr(current_user, 'is_admin') and callable(current_user.is_admin):
        if current_user.is_admin():
            return safe_redirect('admin.dashboard')
    
    # 检查角色是否是学生
    if hasattr(current_user, 'is_student') and callable(current_user.is_student):
        if current_user.is_student():
            return safe_redirect('student.dashboard')
    
    # 兜底处理：角色既不是管理员也不是学生
    current_app.logger.warning(
        f"用户 '{current_user.username}' 角色异常: role={getattr(current_user, 'role', 'None')}"
    )
    
    # 记录异常日志
    try:
        SystemLog.create_log(
            user=current_user,
            operation='角色异常',
            module='系统模块',
            detail=f"用户角色异常，既不是管理员也不是学生。当前角色: {getattr(current_user, 'role', '未知')}",
            ip_address=''
        )
    except Exception as e:
        current_app.logger.error(f"记录系统日志失败: {str(e)}")
    
    flash('您的账户角色配置异常，请联系管理员', 'danger')
    return safe_redirect('auth.login')


@main.route('/')
def index():
    """
    系统首页
    根据用户角色重定向到不同的首页
    """
    return get_user_dashboard_redirect()


@main.route('/dashboard')
@login_required
def dashboard():
    """
    仪表盘页面
    根据用户角色显示不同的仪表盘
    """
    return get_user_dashboard_redirect()


@main.route('/about')
def about():
    """
    关于页面
    """
    return render_template('main/about.html')


@main.route('/contact')
def contact():
    """
    联系页面
    """
    return render_template('main/contact.html')
