# -*- coding: utf-8 -*-
"""
管理员路由模块
处理管理员后台的所有功能
包括：仪表盘、学生管理、楼栋管理、宿舍管理、入住登记、
      宿舍调换审核、报修管理、费用管理、系统日志等
"""

from datetime import datetime, date
from decimal import Decimal
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import (
    User, Student, Building, Dormitory, CheckIn, RoomChange, 
    Fee, Repair, SystemLog
)
from app.forms import (
    BuildingForm, DormitoryForm, StudentForm, CheckInForm,
    FeeForm, AuditForm, RepairHandleForm, RepairCompleteForm
)

admin = Blueprint('admin', __name__)


def admin_required(f):
    """
    管理员权限装饰器
    确保只有管理员可以访问被装饰的路由
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('您没有权限访问此页面', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@admin.before_request
@login_required
@admin_required
def before_request():
    """
    管理员模块的请求前处理
    确保所有管理员路由都需要登录且是管理员
    """
    pass


@admin.route('/dashboard')
def dashboard():
    """
    管理员仪表盘
    显示系统统计信息
    """
    # 统计数据
    total_students = Student.query.filter_by(status=1).count()
    total_buildings = Building.query.filter_by(status=1).count()
    total_dormitories = Dormitory.query.filter_by(status=1).count()
    total_beds = db.session.query(db.func.sum(Dormitory.total_beds)).scalar() or 0
    occupied_beds = db.session.query(db.func.sum(Dormitory.occupied_beds)).scalar() or 0
    
    # 入住率
    occupancy_rate = round((occupied_beds / total_beds * 100), 2) if total_beds > 0 else 0
    
    # 待处理的申请
    pending_room_changes = RoomChange.query.filter_by(status='待审核').count()
    pending_repairs = Repair.query.filter_by(status='待处理').count()
    pending_fees = Fee.query.filter(Fee.status.in_(['未缴费', '已逾期'])).count()
    
    # 最近的操作日志（前10条）
    recent_logs = SystemLog.query.order_by(SystemLog.created_at.desc()).limit(10).all()
    
    # 最近的5条报修记录
    recent_repairs = Repair.query.order_by(Repair.apply_time.desc()).limit(5).all()
    
    # 最近的5条费用记录
    recent_fees = Fee.query.order_by(Fee.billing_month.desc()).limit(5).all()
    
    return render_template(
        'admin/dashboard.html',
        total_students=total_students,
        total_buildings=total_buildings,
        total_dormitories=total_dormitories,
        total_beds=total_beds,
        occupied_beds=occupied_beds,
        occupancy_rate=occupancy_rate,
        pending_room_changes=pending_room_changes,
        pending_repairs=pending_repairs,
        pending_fees=pending_fees,
        recent_logs=recent_logs,
        recent_repairs=recent_repairs,
        recent_fees=recent_fees
    )


# ==================== 楼栋管理 ====================

@admin.route('/buildings')
def buildings():
    """
    楼栋列表页面
    """
    buildings = Building.query.order_by(Building.building_name).all()
    return render_template('admin/buildings.html', buildings=buildings)


@admin.route('/buildings/add', methods=['GET', 'POST'])
def building_add():
    """
    添加楼栋
    """
    form = BuildingForm()
    
    if form.validate_on_submit():
        try:
            building = Building(
                building_name=form.building_name.data,
                building_type=form.building_type.data,
                total_floors=form.total_floors.data,
                rooms_per_floor=form.rooms_per_floor.data,
                description=form.description.data,
                manager_name=form.manager_name.data,
                manager_phone=form.manager_phone.data
            )
            db.session.add(building)
            db.session.commit()
            
            flash(f'楼栋 {building.building_name} 添加成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='添加楼栋',
                module='楼栋管理',
                detail=f'管理员添加了楼栋：{building.building_name}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.buildings'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'添加失败：{str(e)}', 'danger')
    
    return render_template('admin/building_form.html', form=form, title='添加楼栋')


@admin.route('/buildings/edit/<int:id>', methods=['GET', 'POST'])
def building_edit(id):
    """
    编辑楼栋
    """
    building = Building.query.get_or_404(id)
    form = BuildingForm(obj=building)
    
    if form.validate_on_submit():
        try:
            form.populate_obj(building)
            db.session.commit()
            
            flash(f'楼栋 {building.building_name} 编辑成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='编辑楼栋',
                module='楼栋管理',
                detail=f'管理员编辑了楼栋：{building.building_name}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.buildings'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'编辑失败：{str(e)}', 'danger')
    
    return render_template('admin/building_form.html', form=form, title='编辑楼栋')


@admin.route('/buildings/delete/<int:id>')
def building_delete(id):
    """
    删除楼栋（软删除，设置状态为停用）
    """
    building = Building.query.get_or_404(id)
    
    try:
        # 检查是否有宿舍
        dorm_count = building.dormitories.count()
        if dorm_count > 0:
            flash(f'该楼栋下有 {dorm_count} 个宿舍，无法删除', 'danger')
            return redirect(url_for('admin.buildings'))
        
        building.status = 0
        db.session.commit()
        
        flash(f'楼栋 {building.building_name} 已停用', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='停用楼栋',
            module='楼栋管理',
            detail=f'管理员停用了楼栋：{building.building_name}',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.buildings'))


# ==================== 宿舍管理 ====================

@admin.route('/dormitories')
def dormitories():
    """
    宿舍列表页面
    """
    # 获取筛选参数
    building_id = request.args.get('building_id', type=int)
    floor = request.args.get('floor', type=int)
    status = request.args.get('status')
    
    # 构建查询
    query = Dormitory.query
    
    if building_id:
        query = query.filter_by(building_id=building_id)
    if floor:
        query = query.filter_by(floor=floor)
    if status is not None and status != '':
        query = query.filter_by(status=int(status))
    
    dormitories = query.order_by(Dormitory.dormitory_no).all()
    
    # 获取所有楼栋用于筛选
    buildings = Building.query.filter_by(status=1).all()
    
    return render_template(
        'admin/dormitories.html',
        dormitories=dormitories,
        buildings=buildings,
        building_id=building_id,
        floor=floor,
        status=status
    )


@admin.route('/dormitories/add', methods=['GET', 'POST'])
def dormitory_add():
    """
    添加宿舍
    """
    form = DormitoryForm()
    
    # 动态设置楼栋选项
    form.building_id.choices = [
        (b.id, f"{b.building_name} - {b.building_type}")
        for b in Building.query.filter_by(status=1).order_by(Building.building_name).all()
    ]
    
    if form.validate_on_submit():
        try:
            dormitory = Dormitory(
                dormitory_no=form.dormitory_no.data,
                building_id=form.building_id.data,
                floor=form.floor.data,
                room_type=form.room_type.data,
                total_beds=form.total_beds.data,
                price_per_month=form.price_per_month.data,
                facilities=form.facilities.data
            )
            db.session.add(dormitory)
            db.session.commit()
            
            flash(f'宿舍 {dormitory.dormitory_no} 添加成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='添加宿舍',
                module='宿舍管理',
                detail=f'管理员添加了宿舍：{dormitory.dormitory_no}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.dormitories'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'添加失败：{str(e)}', 'danger')
    
    return render_template('admin/dormitory_form.html', form=form, title='添加宿舍')


@admin.route('/dormitories/edit/<int:id>', methods=['GET', 'POST'])
def dormitory_edit(id):
    """
    编辑宿舍
    """
    dormitory = Dormitory.query.get_or_404(id)
    form = DormitoryForm(obj=dormitory)
    
    # 动态设置楼栋选项
    form.building_id.choices = [
        (b.id, f"{b.building_name} - {b.building_type}")
        for b in Building.query.filter_by(status=1).order_by(Building.building_name).all()
    ]
    
    if form.validate_on_submit():
        try:
            form.populate_obj(dormitory)
            db.session.commit()
            
            flash(f'宿舍 {dormitory.dormitory_no} 编辑成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='编辑宿舍',
                module='宿舍管理',
                detail=f'管理员编辑了宿舍：{dormitory.dormitory_no}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.dormitories'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'编辑失败：{str(e)}', 'danger')
    
    return render_template('admin/dormitory_form.html', form=form, title='编辑宿舍')


@admin.route('/dormitories/delete/<int:id>')
def dormitory_delete(id):
    """
    删除宿舍（软删除，设置状态为不可用）
    """
    dormitory = Dormitory.query.get_or_404(id)
    
    try:
        # 检查是否有学生入住
        if dormitory.occupied_beds > 0:
            flash(f'该宿舍还有 {dormitory.occupied_beds} 人入住，无法停用', 'danger')
            return redirect(url_for('admin.dormitories'))
        
        dormitory.status = 0
        db.session.commit()
        
        flash(f'宿舍 {dormitory.dormitory_no} 已停用', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='停用宿舍',
            module='宿舍管理',
            detail=f'管理员停用了宿舍：{dormitory.dormitory_no}',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.dormitories'))


@admin.route('/dormitories/<int:id>')
def dormitory_detail(id):
    """
    宿舍详情页面
    """
    dormitory = Dormitory.query.get_or_404(id)
    
    # 获取当前入住的学生
    current_students = CheckIn.query.filter_by(
        dormitory_id=id,
        status='入住中'
    ).all()
    
    # 获取该宿舍的报修记录
    repairs = Repair.query.filter_by(dormitory_id=id).order_by(Repair.apply_time.desc()).all()
    
    # 获取该宿舍的费用记录
    fees = Fee.query.filter_by(dormitory_id=id).order_by(Fee.billing_month.desc()).all()
    
    return render_template(
        'admin/dormitory_detail.html',
        dormitory=dormitory,
        current_students=current_students,
        repairs=repairs,
        fees=fees
    )


# ==================== 学生管理 ====================

@admin.route('/students')
def students():
    """
    学生列表页面
    """
    # 获取筛选参数
    keyword = request.args.get('keyword', '')
    class_name = request.args.get('class_name', '')
    major = request.args.get('major', '')
    
    # 构建查询
    query = Student.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Student.student_id.contains(keyword),
                Student.name.contains(keyword)
            )
        )
    if class_name:
        query = query.filter(Student.class_name.contains(class_name))
    if major:
        query = query.filter(Student.major.contains(major))
    
    students = query.order_by(Student.student_id).all()
    
    return render_template(
        'admin/students.html',
        students=students,
        keyword=keyword,
        class_name=class_name,
        major=major
    )


@admin.route('/students/add', methods=['GET', 'POST'])
def student_add():
    """
    添加学生
    """
    form = StudentForm()
    
    if form.validate_on_submit():
        try:
            # 检查学号是否已存在
            existing = Student.query.filter_by(student_id=form.student_id.data).first()
            if existing:
                flash(f'学号 {form.student_id.data} 已存在', 'danger')
                return render_template('admin/student_form.html', form=form, title='添加学生')
            
            # 创建用户账户
            user = User(
                username=form.student_id.data,
                password='123456',  # 默认密码
                role='student'
            )
            db.session.add(user)
            db.session.flush()
            
            # 创建学生信息
            student = Student(
                student_id=form.student_id.data,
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
            
            flash(f'学生 {student.name} 添加成功，默认密码：123456', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='添加学生',
                module='学生管理',
                detail=f'管理员添加了学生：{student.name}（学号：{student.student_id}）',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.students'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'添加失败：{str(e)}', 'danger')
    
    return render_template('admin/student_form.html', form=form, title='添加学生')


@admin.route('/students/edit/<int:id>', methods=['GET', 'POST'])
def student_edit(id):
    """
    编辑学生
    """
    student = Student.query.get_or_404(id)
    form = StudentForm(obj=student)
    
    # 禁用学号字段
    form.student_id.render_kw['readonly'] = True
    
    if form.validate_on_submit():
        try:
            # 更新学生信息（不包括学号）
            student.name = form.name.data
            student.gender = form.gender.data
            student.class_name = form.class_name.data
            student.major = form.major.data
            student.phone = form.phone.data
            student.email = form.email.data
            db.session.commit()
            
            flash(f'学生 {student.name} 编辑成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='编辑学生',
                module='学生管理',
                detail=f'管理员编辑了学生：{student.name}（学号：{student.student_id}）',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.students'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'编辑失败：{str(e)}', 'danger')
    
    return render_template('admin/student_form.html', form=form, title='编辑学生')


@admin.route('/students/delete/<int:id>')
def student_delete(id):
    """
    删除学生（软删除，设置状态为已离校）
    """
    student = Student.query.get_or_404(id)
    
    try:
        # 检查是否有入住记录
        check_in = CheckIn.query.filter_by(
            student_id=student.id,
            status='入住中'
        ).first()
        
        if check_in:
            flash(f'该学生正在入住中，请先办理退房', 'danger')
            return redirect(url_for('admin.students'))
        
        student.status = 0
        db.session.commit()
        
        flash(f'学生 {student.name} 已标记为离校', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='学生离校',
            module='学生管理',
            detail=f'管理员将学生 {student.name}（学号：{student.student_id}）标记为离校',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.students'))


@admin.route('/students/<int:id>')
def student_detail(id):
    """
    学生详情页面
    """
    student = Student.query.get_or_404(id)
    
    # 获取当前入住记录
    current_check_in = CheckIn.query.filter_by(
        student_id=id,
        status='入住中'
    ).first()
    
    # 获取历史入住记录
    history_check_ins = CheckIn.query.filter_by(
        student_id=id,
        status='已退房'
    ).order_by(CheckIn.check_in_date.desc()).all()
    
    # 获取费用记录
    fees = Fee.query.filter_by(student_id=id).order_by(Fee.billing_month.desc()).all()
    
    # 获取报修记录
    repairs = Repair.query.filter_by(student_id=id).order_by(Repair.apply_time.desc()).all()
    
    # 获取宿舍调换记录
    room_changes = RoomChange.query.filter_by(student_id=id).order_by(RoomChange.apply_date.desc()).all()
    
    return render_template(
        'admin/student_detail.html',
        student=student,
        current_check_in=current_check_in,
        history_check_ins=history_check_ins,
        fees=fees,
        repairs=repairs,
        room_changes=room_changes
    )


@admin.route('/students/reset_password/<int:id>')
def student_reset_password(id):
    """
    重置学生密码
    """
    student = Student.query.get_or_404(id)
    
    try:
        if student.user:
            student.user.password = '123456'
            db.session.commit()
            
            flash(f'学生 {student.name} 密码已重置为：123456', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='重置密码',
                module='学生管理',
                detail=f'管理员重置了学生 {student.name} 的密码',
                ip_address=request.remote_addr
            )
        else:
            flash('该学生没有关联的用户账户', 'danger')
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.student_detail', id=id))


# ==================== 入住登记 ====================

@admin.route('/check_ins')
def check_ins():
    """
    入住记录列表页面
    """
    # 获取筛选参数
    status = request.args.get('status')
    building_id = request.args.get('building_id', type=int)
    
    # 构建查询
    query = CheckIn.query
    
    if status:
        query = query.filter_by(status=status)
    if building_id:
        query = query.join(Dormitory).filter(Dormitory.building_id == building_id)
    
    check_ins = query.order_by(CheckIn.check_in_date.desc()).all()
    
    # 获取所有楼栋用于筛选
    buildings = Building.query.filter_by(status=1).all()
    
    return render_template(
        'admin/check_ins.html',
        check_ins=check_ins,
        buildings=buildings,
        status=status,
        building_id=building_id
    )


@admin.route('/check_ins/add', methods=['GET', 'POST'])
def check_in_add():
    """
    办理入住
    """
    form = CheckInForm()
    
    # 动态设置学生选项（未入住的学生）
    # 先获取已入住的学生ID
    checked_in_student_ids = db.session.query(CheckIn.student_id).filter(
        CheckIn.status == '入住中'
    ).all()
    checked_in_student_ids = [id for (id,) in checked_in_student_ids]
    
    # 未入住的学生
    available_students = Student.query.filter(
        Student.status == 1,
        ~Student.id.in_(checked_in_student_ids)
    ).order_by(Student.student_id).all()
    
    form.student_id.choices = [
        (s.id, f"{s.student_id} - {s.name} ({s.class_name})")
        for s in available_students
    ]
    
    # 动态设置宿舍选项（有空位的宿舍）
    available_dormitories = Dormitory.query.filter(
        Dormitory.status == 1,
        Dormitory.occupied_beds < Dormitory.total_beds
    ).order_by(Dormitory.dormitory_no).all()
    
    form.dormitory_id.choices = [
        (d.id, f"{d.building.building_name} - {d.dormitory_no} ({d.room_type}, 剩余{d.get_available_beds()}个床位)")
        for d in available_dormitories
    ]
    
    if form.validate_on_submit():
        try:
            # 检查宿舍是否还有空位
            dormitory = Dormitory.query.get(form.dormitory_id.data)
            if not dormitory or not dormitory.is_available():
                flash('所选宿舍已满，无法入住', 'danger')
                return redirect(url_for('admin.check_in_add'))
            
            # 检查学生是否已入住
            student = Student.query.get(form.student_id.data)
            existing_check_in = CheckIn.query.filter_by(
                student_id=student.id,
                status='入住中'
            ).first()
            
            if existing_check_in:
                flash(f'学生 {student.name} 已入住 {existing_check_in.dormitory.dormitory_no}', 'danger')
                return redirect(url_for('admin.check_in_add'))
            
            # 创建入住记录
            check_in = CheckIn(
                student_id=form.student_id.data,
                dormitory_id=form.dormitory_id.data,
                bed_no=form.bed_no.data,
                check_in_date=form.check_in_date.data
            )
            db.session.add(check_in)
            
            # 更新宿舍入住人数
            dormitory.occupied_beds += 1
            
            db.session.commit()
            
            flash(f'学生 {student.name} 入住成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='办理入住',
                module='入住管理',
                detail=f'管理员为学生 {student.name} 办理了入住，宿舍：{dormitory.dormitory_no}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.check_ins'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'入住失败：{str(e)}', 'danger')
    
    # 设置默认入住日期为今天
    form.check_in_date.data = date.today()
    
    return render_template('admin/check_in_form.html', form=form, title='办理入住')


@admin.route('/check_ins/check_out/<int:id>')
def check_out(id):
    """
    办理退房
    """
    check_in = CheckIn.query.get_or_404(id)
    
    try:
        if check_in.status != '入住中':
            flash('该入住记录已退房', 'danger')
            return redirect(url_for('admin.check_ins'))
        
        # 办理退房
        check_in.check_out()
        
        flash(f'学生 {check_in.student.name} 退房成功', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='办理退房',
            module='入住管理',
            detail=f'管理员为学生 {check_in.student.name} 办理了退房，宿舍：{check_in.dormitory.dormitory_no}',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'退房失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.check_ins'))


# ==================== 宿舍调换审核 ====================

@admin.route('/room_changes')
def room_changes():
    """
    宿舍调换申请列表
    """
    # 获取筛选参数
    status = request.args.get('status')
    
    # 构建查询
    query = RoomChange.query
    
    if status:
        query = query.filter_by(status=status)
    
    room_changes = query.order_by(RoomChange.apply_date.desc()).all()
    
    return render_template(
        'admin/room_changes.html',
        room_changes=room_changes,
        status=status
    )


@admin.route('/room_changes/audit/<int:id>', methods=['GET', 'POST'])
def room_change_audit(id):
    """
    审核宿舍调换申请
    """
    room_change = RoomChange.query.get_or_404(id)
    
    # 检查是否已审核
    if room_change.status != '待审核':
        flash('该申请已审核，无法再次审核', 'danger')
        return redirect(url_for('admin.room_changes'))
    
    form = AuditForm()
    
    if form.validate_on_submit():
        try:
            if form.status.data == '已同意':
                # 同意调换
                # 检查目标宿舍是否有空位
                target_dorm = room_change.target_dormitory
                if not target_dorm.is_available():
                    flash('目标宿舍已满，无法同意调换', 'danger')
                    return redirect(url_for('admin.room_change_audit', id=id))
                
                # 先办理原宿舍退房
                check_in = CheckIn.query.filter_by(
                    student_id=room_change.student_id,
                    dormitory_id=room_change.original_dormitory_id,
                    status='入住中'
                ).first()
                
                if check_in:
                    check_in.check_out()
                
                # 办理新宿舍入住
                new_check_in = CheckIn(
                    student_id=room_change.student_id,
                    dormitory_id=room_change.target_dormitory_id,
                    bed_no=1,  # 默认床位号1，实际可分配
                    check_in_date=date.today()
                )
                db.session.add(new_check_in)
                
                # 更新目标宿舍入住人数
                target_dorm.occupied_beds += 1
                
                # 更新申请状态
                room_change.approve(form.comment.data)
                
                flash('宿舍调换申请已同意', 'success')
                
                # 记录日志
                SystemLog.create_log(
                    user=current_user,
                    operation='同意调换',
                    module='宿舍调换',
                    detail=f'管理员同意了学生 {room_change.student.name} 的宿舍调换申请：{room_change.original_dormitory.dormitory_no} → {room_change.target_dormitory.dormitory_no}',
                    ip_address=request.remote_addr
                )
            
            else:
                # 拒绝调换
                room_change.reject(form.comment.data)
                
                flash('宿舍调换申请已拒绝', 'success')
                
                # 记录日志
                SystemLog.create_log(
                    user=current_user,
                    operation='拒绝调换',
                    module='宿舍调换',
                    detail=f'管理员拒绝了学生 {room_change.student.name} 的宿舍调换申请',
                    ip_address=request.remote_addr
                )
            
            db.session.commit()
            return redirect(url_for('admin.room_changes'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'审核失败：{str(e)}', 'danger')
    
    return render_template(
        'admin/room_change_audit.html',
        room_change=room_change,
        form=form
    )


# ==================== 报修管理 ====================

@admin.route('/repairs')
def repairs():
    """
    报修列表页面
    """
    # 获取筛选参数
    status = request.args.get('status')
    repair_type = request.args.get('repair_type')
    
    # 构建查询
    query = Repair.query
    
    if status:
        query = query.filter_by(status=status)
    if repair_type:
        query = query.filter_by(repair_type=repair_type)
    
    repairs = query.order_by(Repair.apply_time.desc()).all()
    
    return render_template(
        'admin/repairs.html',
        repairs=repairs,
        status=status,
        repair_type=repair_type
    )


@admin.route('/repairs/<int:id>')
def repair_detail(id):
    """
    报修详情页面
    """
    repair = Repair.query.get_or_404(id)
    
    return render_template('admin/repair_detail.html', repair=repair)


@admin.route('/repairs/start/<int:id>', methods=['GET', 'POST'])
def repair_start(id):
    """
    开始处理报修
    """
    repair = Repair.query.get_or_404(id)
    
    # 检查状态
    if repair.status != '待处理':
        flash('该报修已开始处理或已完成', 'danger')
        return redirect(url_for('admin.repairs'))
    
    form = RepairHandleForm()
    
    if form.validate_on_submit():
        try:
            repair.start_handle(form.handler_name.data)
            
            flash('报修已开始处理', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='开始处理报修',
                module='报修管理',
                detail=f'管理员开始处理报修：{repair.repair_type} - {repair.description[:50]}...',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.repair_detail', id=id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    
    return render_template(
        'admin/repair_handle.html',
        repair=repair,
        form=form,
        action='start'
    )


@admin.route('/repairs/complete/<int:id>', methods=['GET', 'POST'])
def repair_complete(id):
    """
    完成报修处理
    """
    repair = Repair.query.get_or_404(id)
    
    # 检查状态
    if repair.status != '处理中':
        flash('该报修未处于处理中状态', 'danger')
        return redirect(url_for('admin.repairs'))
    
    form = RepairCompleteForm()
    
    if form.validate_on_submit():
        try:
            repair.complete(
                comment=form.handler_comment.data,
                cost=form.cost.data
            )
            
            # 如果有维修费用，创建费用记录
            if form.cost.data > 0:
                # 检查学生是否入住
                check_in = CheckIn.query.filter_by(
                    student_id=repair.student_id,
                    status='入住中'
                ).first()
                
                if check_in:
                    fee = Fee(
                        student_id=repair.student_id,
                        dormitory_id=repair.dormitory_id,
                        fee_type='维修费',
                        amount=form.cost.data,
                        billing_month=date.today(),
                        due_date=date.today(),
                        status='未缴费',
                        remark=f'维修费用：{repair.repair_type}'
                    )
                    db.session.add(fee)
                    db.session.commit()
            
            flash('报修已完成处理', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='完成报修',
                module='报修管理',
                detail=f'管理员完成了报修处理：{repair.repair_type} - {repair.description[:50]}...',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.repair_detail', id=id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'操作失败：{str(e)}', 'danger')
    
    return render_template(
        'admin/repair_handle.html',
        repair=repair,
        form=form,
        action='complete'
    )


@admin.route('/repairs/cancel/<int:id>')
def repair_cancel(id):
    """
    取消报修
    """
    repair = Repair.query.get_or_404(id)
    
    try:
        if repair.status in ['已完成', '已取消']:
            flash('该报修已完成或已取消', 'danger')
            return redirect(url_for('admin.repairs'))
        
        repair.cancel('管理员取消')
        
        flash('报修已取消', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='取消报修',
            module='报修管理',
            detail=f'管理员取消了报修：{repair.repair_type} - {repair.description[:50]}...',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.repair_detail', id=id))


# ==================== 费用管理 ====================

@admin.route('/fees')
def fees():
    """
    费用列表页面
    """
    # 获取筛选参数
    status = request.args.get('status')
    fee_type = request.args.get('fee_type')
    billing_month = request.args.get('billing_month')
    
    # 构建查询
    query = Fee.query
    
    if status:
        query = query.filter_by(status=status)
    if fee_type:
        query = query.filter_by(fee_type=fee_type)
    if billing_month:
        # 模糊匹配月份
        query = query.filter(Fee.billing_month.like(f'{billing_month}%'))
    
    fees = query.order_by(Fee.billing_month.desc()).all()
    
    # 欠费统计
    overdue_count = Fee.query.filter_by(status='已逾期').count()
    unpaid_count = Fee.query.filter_by(status='未缴费').count()
    total_overdue_amount = db.session.query(
        db.func.sum(Fee.amount)
    ).filter(Fee.status == '已逾期').scalar() or Decimal('0')
    
    return render_template(
        'admin/fees.html',
        fees=fees,
        status=status,
        fee_type=fee_type,
        billing_month=billing_month,
        overdue_count=overdue_count,
        unpaid_count=unpaid_count,
        total_overdue_amount=total_overdue_amount
    )


@admin.route('/fees/add', methods=['GET', 'POST'])
def fee_add():
    """
    添加费用记录
    """
    form = FeeForm()
    
    # 动态设置学生选项
    form.student_id.choices = [
        (s.id, f"{s.student_id} - {s.name}")
        for s in Student.query.filter_by(status=1).order_by(Student.student_id).all()
    ]
    
    if form.validate_on_submit():
        try:
            # 获取学生的当前宿舍
            student = Student.query.get(form.student_id.data)
            check_in = CheckIn.query.filter_by(
                student_id=student.id,
                status='入住中'
            ).first()
            
            dormitory_id = check_in.dormitory_id if check_in else None
            
            fee = Fee(
                student_id=form.student_id.data,
                dormitory_id=dormitory_id,
                fee_type=form.fee_type.data,
                amount=form.amount.data,
                billing_month=form.billing_month.data,
                due_date=form.due_date.data,
                remark=form.remark.data
            )
            db.session.add(fee)
            db.session.commit()
            
            flash(f'费用记录添加成功', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='添加费用',
                module='费用管理',
                detail=f'管理员添加了费用记录：{student.name} - {form.fee_type.data} - ￥{form.amount.data}',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('admin.fees'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'添加失败：{str(e)}', 'danger')
    
    # 设置默认日期
    form.billing_month.data = date.today().replace(day=1)
    # 截止日期默认下个月1号
    if date.today().month == 12:
        form.due_date.data = date(date.today().year + 1, 1, 1)
    else:
        form.due_date.data = date(date.today().year, date.today().month + 1, 1)
    
    return render_template('admin/fee_form.html', form=form, title='添加费用')


@admin.route('/fees/pay/<int:id>')
def fee_pay(id):
    """
    标记费用为已缴费
    """
    fee = Fee.query.get_or_404(id)
    
    try:
        if fee.status == '已缴费':
            flash('该费用已缴纳', 'danger')
            return redirect(url_for('admin.fees'))
        
        fee.pay('线下支付')
        
        flash(f'费用已标记为已缴费', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='确认缴费',
            module='费用管理',
            detail=f'管理员确认了费用：{fee.student.name} - {fee.fee_type} - ￥{fee.amount}',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('admin.fees'))


@admin.route('/fees/statistics')
def fee_statistics():
    """
    欠费统计页面
    """
    # 按学生统计欠费
    student_overdues = db.session.query(
        Student,
        db.func.sum(Fee.amount).label('total_amount'),
        db.func.count(Fee.id).label('fee_count')
    ).join(Fee).filter(
        Fee.status.in_(['未缴费', '已逾期'])
    ).group_by(Student.id).order_by(db.desc('total_amount')).all()
    
    # 按楼栋统计欠费
    building_overdues = db.session.query(
        Building,
        db.func.sum(Fee.amount).label('total_amount'),
        db.func.count(Fee.id).label('fee_count')
    ).join(Dormitory).join(Fee).filter(
        Fee.status.in_(['未缴费', '已逾期'])
    ).group_by(Building.id).order_by(db.desc('total_amount')).all()
    
    # 总体统计
    total_overdue = db.session.query(
        db.func.sum(Fee.amount)
    ).filter(Fee.status.in_(['未缴费', '已逾期'])).scalar() or Decimal('0')
    
    total_overdue_count = Fee.query.filter(
        Fee.status.in_(['未缴费', '已逾期'])
    ).count()
    
    return render_template(
        'admin/fee_statistics.html',
        student_overdues=student_overdues,
        building_overdues=building_overdues,
        total_overdue=total_overdue,
        total_overdue_count=total_overdue_count
    )


# ==================== 系统日志 ====================

@admin.route('/system_logs')
def system_logs():
    """
    系统日志页面
    """
    # 获取筛选参数
    module = request.args.get('module')
    operation = request.args.get('operation')
    username = request.args.get('username')
    
    # 构建查询
    query = SystemLog.query
    
    if module:
        query = query.filter_by(module=module)
    if operation:
        query = query.filter(SystemLog.operation.contains(operation))
    if username:
        query = query.filter(SystemLog.username.contains(username))
    
    logs = query.order_by(SystemLog.created_at.desc()).limit(500).all()
    
    # 获取所有模块
    modules = db.session.query(SystemLog.module).distinct().all()
    modules = [m[0] for m in modules]
    
    return render_template(
        'admin/system_logs.html',
        logs=logs,
        modules=modules,
        module=module,
        operation=operation,
        username=username
    )
