# -*- coding: utf-8 -*-
"""
高校宿舍管理系统 Flask 应用初始化
创建 Flask 应用实例，配置扩展，注册蓝图
"""

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config


# 初始化扩展
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()


def create_app(config_name='default'):
    """
    应用工厂函数
    :param config_name: 配置名称
    :return: Flask 应用实例
    """
    # 创建 Flask 应用实例
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # 配置 LoginManager
    login_manager.login_view = 'auth.login'  # 未登录时重定向的视图
    login_manager.login_message = '请先登录后再访问此页面'
    login_manager.session_protection = 'strong'  # 会话保护
    
    # 注册蓝图
    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from app.routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    
    from app.routes.student import student as student_blueprint
    app.register_blueprint(student_blueprint, url_prefix='/student')
    
    # 注册 404 错误处理
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404
    
    # 注册 500 错误处理
    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500
    
    # 注册 403 错误处理
    @app.errorhandler(403)
    def forbidden_error(e):
        return render_template('errors/403.html'), 403
    
    return app


# 导入 User 模型供 login_manager 使用
from app.models import User


@login_manager.user_loader
def load_user(user_id):
    """
    用户加载回调函数
    Flask-Login 使用此函数从 session 中加载用户
    :param user_id: 用户 ID
    :return: 用户对象
    """
    return User.query.get(int(user_id))
