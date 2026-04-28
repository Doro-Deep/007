# -*- coding: utf-8 -*-
"""
高校宿舍管理系统配置文件
包含数据库配置、应用配置等
"""

import os


class Config:
    """基础配置类"""
    
    # 应用密钥，用于 session 加密
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dormitory-management-system-secret-key-2024'
    
    # 数据库配置
    # MySQL 连接格式：mysql+pymysql://用户名:密码@主机:端口/数据库名
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:123456@localhost:3306/dormitory_management'
    
    # 关闭 SQLAlchemy 的修改追踪（节省内存）
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 开启 SQLAlchemy 的查询记录（开发环境使用）
    SQLALCHEMY_ECHO = False
    
    # 页面每页显示的记录数
    PER_PAGE = 10
    
    # 上传文件配置
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传文件 16MB
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}


class DevelopmentConfig(Config):
    """开发环境配置"""
    
    # 开启调试模式
    DEBUG = True
    
    # 开启 SQLAlchemy 的查询记录
    SQLALCHEMY_ECHO = True


class TestingConfig(Config):
    """测试环境配置"""
    
    # 使用测试数据库
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/dormitory_management_test'
    
    # 开启测试模式
    TESTING = True


class ProductionConfig(Config):
    """生产环境配置"""
    
    # 关闭调试模式
    DEBUG = False
    
    # 使用环境变量中的密钥
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    # 使用环境变量中的数据库连接
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


# 配置字典，便于根据环境选择配置
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
