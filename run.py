# -*- coding: utf-8 -*-
"""
高校宿舍管理系统启动文件
使用 Flask 开发服务器运行应用
"""

import os
from app import create_app, db
from app.models import User, Student, Building, Dormitory, CheckIn, RoomChange, Fee, Repair, SystemLog

# 创建应用实例
app = create_app(os.getenv('FLASK_CONFIG') or 'default')


@app.shell_context_processor
def make_shell_context():
    """
    Flask shell 上下文
    使常用对象在 shell 中自动可用
    """
    return {
        'db': db,
        'User': User,
        'Student': Student,
        'Building': Building,
        'Dormitory': Dormitory,
        'CheckIn': CheckIn,
        'RoomChange': RoomChange,
        'Fee': Fee,
        'Repair': Repair,
        'SystemLog': SystemLog
    }


@app.cli.command()
def init_db():
    """
    初始化数据库命令
    使用方法：flask init-db
    """
    db.create_all()
    print('数据库初始化完成！')
    
    # 创建默认管理员账户
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            password='admin123',
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print('默认管理员账户已创建！')
        print('用户名：admin')
        print('密码：admin123')


@app.cli.command()
def test():
    """
    运行测试命令
    """
    import unittest
    tests = unittest.TestLoader().discover('tests')
    unittest.TextTestRunner(verbosity=2).run(tests)


if __name__ == '__main__':
    # 运行 Flask 开发服务器
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,         # 端口号
        debug=True         # 开启调试模式（生产环境请设置为 False）
    )
