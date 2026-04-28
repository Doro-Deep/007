# -*- coding: utf-8 -*-
"""
高校宿舍管理系统数据库模型
定义所有数据表的 ORM 模型
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db


class User(db.Model, UserMixin):
    """
    用户模型
    对应数据库表：users
    存储系统用户信息，包括管理员和学生
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True, comment='用户ID，主键')
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名，唯一')
    password_hash = db.Column(db.String(255), nullable=False, comment='密码哈希值')
    role = db.Column(db.Enum('admin', 'student'), default='student', nullable=False, 
                     comment='用户角色：admin-管理员，student-学生')
    status = db.Column(db.SmallInteger, default=1, nullable=False, 
                       comment='状态：1-正常，0-禁用')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    # 关联关系
    student = db.relationship('Student', backref='user', uselist=False, lazy=True)
    system_logs = db.relationship('SystemLog', backref='user', lazy='dynamic')
    
    @property
    def password(self):
        """密码属性不可读"""
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        """设置密码时自动加密"""
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """判断是否是管理员"""
        return self.role == 'admin'
    
    def is_student(self):
        """判断是否是学生"""
        return self.role == 'student'
    
    def is_active(self):
        """判断用户是否激活"""
        return self.status == 1
    
    def __repr__(self):
        return f'<User {self.username}>'


class Student(db.Model):
    """
    学生信息模型
    对应数据库表：students
    存储学生详细信息
    """
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True, comment='学生ID，主键')
    student_id = db.Column(db.String(20), unique=True, nullable=False, comment='学号，唯一')
    name = db.Column(db.String(50), nullable=False, comment='学生姓名')
    gender = db.Column(db.Enum('男', '女'), nullable=False, comment='性别')
    class_name = db.Column('class', db.String(50), nullable=False, comment='班级')
    major = db.Column(db.String(100), nullable=False, comment='专业')
    phone = db.Column(db.String(20), comment='联系电话')
    email = db.Column(db.String(100), comment='邮箱')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), comment='关联的用户ID')
    status = db.Column(db.SmallInteger, default=1, nullable=False, 
                       comment='状态：1-在校，0-已离校')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    # 关联关系
    check_ins = db.relationship('CheckIn', backref='student', lazy='dynamic')
    room_changes = db.relationship('RoomChange', backref='student', lazy='dynamic')
    fees = db.relationship('Fee', backref='student', lazy='dynamic')
    repairs = db.relationship('Repair', backref='student', lazy='dynamic')
    
    def get_current_dormitory(self):
        """获取当前入住的宿舍"""
        check_in = CheckIn.query.filter_by(
            student_id=self.id, 
            status='入住中'
        ).first()
        if check_in:
            return check_in.dormitory
        return None
    
    def __repr__(self):
        return f'<Student {self.student_id} - {self.name}>'


class Building(db.Model):
    """
    楼栋信息模型
    对应数据库表：buildings
    存储宿舍楼栋信息
    """
    __tablename__ = 'buildings'
    
    id = db.Column(db.Integer, primary_key=True, comment='楼栋ID，主键')
    building_name = db.Column(db.String(50), unique=True, nullable=False, comment='楼栋名称')
    building_type = db.Column(db.Enum('男生宿舍', '女生宿舍', '混合宿舍'), nullable=False, 
                               comment='楼栋类型')
    total_floors = db.Column(db.Integer, nullable=False, comment='总楼层数')
    rooms_per_floor = db.Column(db.Integer, nullable=False, comment='每层房间数')
    description = db.Column(db.Text, comment='楼栋描述')
    manager_name = db.Column(db.String(50), comment='楼管姓名')
    manager_phone = db.Column(db.String(20), comment='楼管电话')
    status = db.Column(db.SmallInteger, default=1, nullable=False, 
                       comment='状态：1-使用中，0-停用')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    # 关联关系
    dormitories = db.relationship('Dormitory', backref='building', lazy='dynamic')
    
    def get_available_rooms_count(self):
        """获取可用宿舍数量"""
        return self.dormitories.filter_by(status=1).count()
    
    def get_total_students(self):
        """获取楼栋入住学生总数"""
        total = 0
        for dorm in self.dormitories:
            total += dorm.occupied_beds
        return total
    
    def __repr__(self):
        return f'<Building {self.building_name}>'


class Dormitory(db.Model):
    """
    宿舍模型
    对应数据库表：dormitories
    存储宿舍房间信息
    """
    __tablename__ = 'dormitories'
    
    id = db.Column(db.Integer, primary_key=True, comment='宿舍ID，主键')
    dormitory_no = db.Column(db.String(20), unique=True, nullable=False, comment='宿舍编号')
    building_id = db.Column(db.Integer, db.ForeignKey('buildings.id'), nullable=False, 
                            comment='所属楼栋ID')
    floor = db.Column(db.Integer, nullable=False, comment='所在楼层')
    room_type = db.Column(db.Enum('2人间', '4人间', '6人间', '8人间'), nullable=False, 
                          comment='房间类型')
    total_beds = db.Column(db.Integer, nullable=False, comment='总床位数')
    occupied_beds = db.Column(db.Integer, default=0, nullable=False, comment='已入住床位数')
    price_per_month = db.Column(db.Numeric(10, 2), nullable=False, comment='每月住宿费')
    facilities = db.Column(db.Text, comment='房间设施描述')
    status = db.Column(db.SmallInteger, default=1, nullable=False, 
                       comment='状态：1-可用，0-不可用')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    # 关联关系
    check_ins = db.relationship('CheckIn', backref='dormitory', lazy='dynamic')
    room_changes_original = db.relationship(
        'RoomChange', 
        foreign_keys='RoomChange.original_dormitory_id',
        backref='original_dormitory',
        lazy='dynamic'
    )
    room_changes_target = db.relationship(
        'RoomChange', 
        foreign_keys='RoomChange.target_dormitory_id',
        backref='target_dormitory',
        lazy='dynamic'
    )
    fees = db.relationship('Fee', backref='dormitory', lazy='dynamic')
    repairs = db.relationship('Repair', backref='dormitory', lazy='dynamic')
    
    def get_available_beds(self):
        """获取剩余床位数"""
        return self.total_beds - self.occupied_beds
    
    def is_available(self):
        """判断宿舍是否可用"""
        return self.status == 1 and self.get_available_beds() > 0
    
    def get_current_students(self):
        """获取当前入住的学生列表"""
        return CheckIn.query.filter_by(
            dormitory_id=self.id,
            status='入住中'
        ).all()
    
    def __repr__(self):
        return f'<Dormitory {self.dormitory_no}>'


class CheckIn(db.Model):
    """
    入住登记模型
    对应数据库表：check_ins
    存储学生入住记录
    """
    __tablename__ = 'check_ins'
    
    id = db.Column(db.Integer, primary_key=True, comment='入住登记ID，主键')
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, 
                            comment='学生ID')
    dormitory_id = db.Column(db.Integer, db.ForeignKey('dormitories.id'), nullable=False, 
                              comment='宿舍ID')
    bed_no = db.Column(db.Integer, nullable=False, comment='床位号')
    check_in_date = db.Column(db.Date, nullable=False, comment='入住日期')
    check_out_date = db.Column(db.Date, comment='退房日期')
    status = db.Column(db.Enum('入住中', '已退房'), default='入住中', nullable=False, 
                       comment='状态')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    def check_out(self):
        """退房处理"""
        from datetime import date
        self.status = '已退房'
        self.check_out_date = date.today()
        # 更新宿舍入住人数
        self.dormitory.occupied_beds -= 1
        db.session.commit()
    
    def __repr__(self):
        return f'<CheckIn student_id={self.student_id} dorm_id={self.dormitory_id}>'


class RoomChange(db.Model):
    """
    宿舍调换申请模型
    对应数据库表：room_changes
    存储宿舍调换申请记录
    """
    __tablename__ = 'room_changes'
    
    id = db.Column(db.Integer, primary_key=True, comment='调换申请ID，主键')
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, 
                            comment='学生ID')
    original_dormitory_id = db.Column(db.Integer, db.ForeignKey('dormitories.id'), 
                                       nullable=False, comment='原宿舍ID')
    target_dormitory_id = db.Column(db.Integer, db.ForeignKey('dormitories.id'), 
                                     nullable=False, comment='目标宿舍ID')
    reason = db.Column(db.Text, nullable=False, comment='调换原因')
    status = db.Column(db.Enum('待审核', '已同意', '已拒绝'), default='待审核', 
                       nullable=False, comment='审核状态')
    admin_comment = db.Column(db.Text, comment='管理员审核意见')
    apply_date = db.Column(db.Date, nullable=False, comment='申请日期')
    approve_date = db.Column(db.Date, comment='审核日期')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    def approve(self, comment=''):
        """同意调换申请"""
        from datetime import date
        self.status = '已同意'
        self.admin_comment = comment
        self.approve_date = date.today()
        db.session.commit()
    
    def reject(self, comment=''):
        """拒绝调换申请"""
        from datetime import date
        self.status = '已拒绝'
        self.admin_comment = comment
        self.approve_date = date.today()
        db.session.commit()
    
    def is_pending(self):
        """判断是否为待审核状态"""
        return self.status == '待审核'
    
    def __repr__(self):
        return f'<RoomChange id={self.id} status={self.status}>'


class Fee(db.Model):
    """
    宿舍费用模型
    对应数据库表：fees
    存储宿舍费用和欠费信息
    """
    __tablename__ = 'fees'
    
    id = db.Column(db.Integer, primary_key=True, comment='费用记录ID，主键')
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, 
                            comment='学生ID')
    dormitory_id = db.Column(db.Integer, db.ForeignKey('dormitories.id'), nullable=False, 
                              comment='宿舍ID')
    fee_type = db.Column(db.Enum('住宿费', '水电费', '维修费'), nullable=False, 
                         comment='费用类型')
    amount = db.Column(db.Numeric(10, 2), nullable=False, comment='费用金额')
    billing_month = db.Column(db.Date, nullable=False, comment='计费月份')
    due_date = db.Column(db.Date, nullable=False, comment='缴费截止日期')
    payment_date = db.Column(db.Date, comment='实际缴费日期')
    status = db.Column(db.Enum('未缴费', '已缴费', '已逾期'), default='未缴费', 
                       nullable=False, comment='缴费状态')
    payment_method = db.Column(db.String(50), comment='缴费方式')
    remark = db.Column(db.Text, comment='备注')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    def pay(self, payment_method='线下支付'):
        """缴费处理"""
        from datetime import date
        self.status = '已缴费'
        self.payment_date = date.today()
        self.payment_method = payment_method
        db.session.commit()
    
    def check_overdue(self):
        """检查是否逾期"""
        from datetime import date
        today = date.today()
        if self.status == '未缴费' and today > self.due_date:
            self.status = '已逾期'
            db.session.commit()
            return True
        return False
    
    def __repr__(self):
        return f'<Fee student_id={self.student_id} type={self.fee_type} amount={self.amount}>'


class Repair(db.Model):
    """
    报修申请模型
    对应数据库表：repairs
    存储报修申请和处理记录
    """
    __tablename__ = 'repairs'
    
    id = db.Column(db.Integer, primary_key=True, comment='报修申请ID，主键')
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False, 
                            comment='申请学生ID')
    dormitory_id = db.Column(db.Integer, db.ForeignKey('dormitories.id'), nullable=False, 
                              comment='宿舍ID')
    repair_type = db.Column(
        db.Enum('水电维修', '家具维修', '门窗维修', '网络维修', '其他'),
        nullable=False, comment='报修类型'
    )
    description = db.Column(db.Text, nullable=False, comment='问题描述')
    contact_phone = db.Column(db.String(20), comment='联系电话')
    status = db.Column(
        db.Enum('待处理', '处理中', '已完成', '已取消'),
        default='待处理', nullable=False, comment='处理状态'
    )
    apply_time = db.Column(db.DateTime, nullable=False, comment='申请时间')
    handle_time = db.Column(db.DateTime, comment='处理开始时间')
    complete_time = db.Column(db.DateTime, comment='完成时间')
    handler_name = db.Column(db.String(50), comment='维修人员姓名')
    handler_comment = db.Column(db.Text, comment='维修备注')
    cost = db.Column(db.Numeric(10, 2), default=0.00, comment='维修费用')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, 
                           comment='更新时间')
    
    def start_handle(self, handler_name):
        """开始处理"""
        from datetime import datetime
        self.status = '处理中'
        self.handle_time = datetime.now()
        self.handler_name = handler_name
        db.session.commit()
    
    def complete(self, comment='', cost=0.00):
        """完成处理"""
        from datetime import datetime
        self.status = '已完成'
        self.complete_time = datetime.now()
        self.handler_comment = comment
        self.cost = cost
        db.session.commit()
    
    def cancel(self, reason=''):
        """取消报修"""
        self.status = '已取消'
        self.handler_comment = reason
        db.session.commit()
    
    def __repr__(self):
        return f'<Repair id={self.id} type={self.repair_type} status={self.status}>'


class SystemLog(db.Model):
    """
    系统日志模型
    对应数据库表：system_logs
    存储系统操作日志
    """
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True, comment='日志ID，主键')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), comment='操作用户ID')
    username = db.Column(db.String(50), comment='操作用户名')
    operation = db.Column(db.String(100), nullable=False, comment='操作类型')
    module = db.Column(db.String(50), nullable=False, comment='操作模块')
    detail = db.Column(db.Text, comment='操作详情')
    ip_address = db.Column(db.String(50), comment='IP地址')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='操作时间')
    
    @staticmethod
    def create_log(user, operation, module, detail='', ip_address=''):
        """
        创建系统日志的静态方法
        :param user: 用户对象
        :param operation: 操作类型
        :param module: 操作模块
        :param detail: 操作详情
        :param ip_address: IP地址
        """
        log = SystemLog(
            user_id=user.id if user else None,
            username=user.username if user else '未登录',
            operation=operation,
            module=module,
            detail=detail,
            ip_address=ip_address
        )
        db.session.add(log)
        db.session.commit()
    
    def __repr__(self):
        return f'<SystemLog id={self.id} operation={self.operation}>'
