# -*- coding: utf-8 -*-
"""
主路由模块
处理系统首页、仪表盘等页面
"""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import Building, Dormitory, Student, Repair, Fee, RoomChange
from app import db

main = Blueprint('main', __name__)


@main.route('/')
def index():
    """
    系统首页
    根据用户角色重定向到不同的首页
    """
    if current_user.is_authenticated:
        # 已登录用户，根据角色重定向
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('student.dashboard'))
    # 未登录用户，重定向到登录页面
    return redirect(url_for('auth.login'))


@main.route('/dashboard')
@login_required
def dashboard():
    """
    仪表盘页面
    根据用户角色显示不同的仪表盘
    """
    if current_user.is_admin():
        return redirect(url_for('admin.dashboard'))
    else:
        return redirect(url_for('student.dashboard'))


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
