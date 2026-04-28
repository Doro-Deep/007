# -*- coding: utf-8 -*-
"""
学生路由模块
处理学生端的所有功能
包括：仪表盘、个人信息、宿舍信息、宿舍调换申请、
      报修申请、费用查询等
"""

from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import (
    Student, CheckIn, Dormitory, RoomChange, Repair, Fee, SystemLog
)
from app.forms import RoomChangeForm, RepairForm

student = Blueprint('student', __name__)


def student_required(f):
    """
    学生权限装饰器
    确保只有学生可以访问被装饰的路由
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_admin():
            flash('此页面仅供学生访问', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@student.before_request
@login_required
@student_required
def before_request():
    """
    学生模块的请求前处理
    确保所有学生路由都需要登录且是学生角色
    """
    pass


def get_current_student():
    """
    获取当前登录学生的信息
    """
    return Student.query.filter_by(user_id=current_user.id).first()


@student.route('/dashboard')
def dashboard():
    """
    学生仪表盘
    显示学生个人信息、宿舍信息、待处理事项等
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取当前入住信息
    current_check_in = CheckIn.query.filter_by(
        student_id=student.id,
        status='入住中'
    ).first()
    
    # 获取待审核的调换申请
    pending_room_changes = RoomChange.query.filter_by(
        student_id=student.id,
        status='待审核'
    ).count()
    
    # 获取待处理的报修
    pending_repairs = Repair.query.filter(
        Repair.student_id == student.id,
        Repair.status.in_(['待处理', '处理中'])
    ).count()
    
    # 获取未缴费的费用
    unpaid_fees = Fee.query.filter(
        Fee.student_id == student.id,
        Fee.status.in_(['未缴费', '已逾期'])
    ).count()
    
    # 获取最近的5条报修记录
    recent_repairs = Repair.query.filter_by(
        student_id=student.id
    ).order_by(Repair.apply_time.desc()).limit(5).all()
    
    # 获取最近的5条费用记录
    recent_fees = Fee.query.filter_by(
        student_id=student.id
    ).order_by(Fee.billing_month.desc()).limit(5).all()
    
    return render_template(
        'student/dashboard.html',
        student=student,
        current_check_in=current_check_in,
        pending_room_changes=pending_room_changes,
        pending_repairs=pending_repairs,
        unpaid_fees=unpaid_fees,
        recent_repairs=recent_repairs,
        recent_fees=recent_fees
    )


# ==================== 个人信息管理 ====================

@student.route('/profile')
def profile():
    """
    个人信息页面
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取当前入住信息
    current_check_in = CheckIn.query.filter_by(
        student_id=student.id,
        status='入住中'
    ).first()
    
    return render_template(
        'student/profile.html',
        student=student,
        current_check_in=current_check_in
    )


# ==================== 宿舍信息管理 ====================

@student.route('/dormitory')
def dormitory():
    """
    我的宿舍信息
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取当前入住信息
    current_check_in = CheckIn.query.filter_by(
        student_id=student.id,
        status='入住中'
    ).first()
    
    if not current_check_in:
        flash('您还未办理入住', 'info')
        return render_template('student/dormitory.html', 
                              student=student, 
                              current_check_in=None)
    
    # 获取室友信息
    roommates = CheckIn.query.filter(
        CheckIn.dormitory_id == current_check_in.dormitory_id,
        CheckIn.status == '入住中',
        CheckIn.student_id != student.id
    ).all()
    
    # 获取该宿舍的报修记录
    repairs = Repair.query.filter_by(
        dormitory_id=current_check_in.dormitory_id
    ).order_by(Repair.apply_time.desc()).limit(10).all()
    
    return render_template(
        'student/dormitory.html',
        student=student,
        current_check_in=current_check_in,
        roommates=roommates,
        repairs=repairs
    )


# ==================== 宿舍调换管理 ====================

@student.route('/room_changes')
def room_changes():
    """
    我的宿舍调换申请记录
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取所有调换申请
    room_changes = RoomChange.query.filter_by(
        student_id=student.id
    ).order_by(RoomChange.apply_date.desc()).all()
    
    return render_template(
        'student/room_changes.html',
        student=student,
        room_changes=room_changes
    )


@student.route('/room_changes/apply', methods=['GET', 'POST'])
def room_change_apply():
    """
    申请宿舍调换
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 检查是否已入住
    current_check_in = CheckIn.query.filter_by(
        student_id=student.id,
        status='入住中'
    ).first()
    
    if not current_check_in:
        flash('您还未办理入住，无法申请调换宿舍', 'danger')
        return redirect(url_for('student.dormitory'))
    
    # 检查是否有待审核的申请
    pending_application = RoomChange.query.filter_by(
        student_id=student.id,
        status='待审核'
    ).first()
    
    if pending_application:
        flash('您已有一个待审核的调换申请，请等待审核结果', 'warning')
        return redirect(url_for('student.room_changes'))
    
    form = RoomChangeForm()
    
    # 动态设置目标宿舍选项（根据学生性别）
    # 获取学生性别
    gender = student.gender
    
    # 查询可用的宿舍
    # 规则：男生只能申请男生宿舍或混合宿舍；女生只能申请女生宿舍或混合宿舍
    query = Dormitory.query.filter(
        Dormitory.status == 1,
        Dormitory.occupied_beds < Dormitory.total_beds,
        Dormitory.id != current_check_in.dormitory_id
    ).join(Dormitory.building)
    
    if gender == '男':
        query = query.filter(
            db.or_(
                Building.building_type == '男生宿舍',
                Building.building_type == '混合宿舍'
            )
        )
    else:
        query = query.filter(
            db.or_(
                Building.building_type == '女生宿舍',
                Building.building_type == '混合宿舍'
            )
        )
    
    available_dormitories = query.order_by(Dormitory.dormitory_no).all()
    
    form.target_dormitory_id.choices = [
        (d.id, f"{d.building.building_name} - {d.dormitory_no} ({d.room_type}, 剩余{d.get_available_beds()}个床位) - ￥{d.price_per_month}/月")
        for d in available_dormitories
    ]
    
    if form.validate_on_submit():
        try:
            # 检查目标宿舍是否还有空位
            target_dorm = Dormitory.query.get(form.target_dormitory_id.data)
            if not target_dorm or not target_dorm.is_available():
                flash('所选宿舍已满，请重新选择', 'danger')
                return redirect(url_for('student.room_change_apply'))
            
            # 创建调换申请
            room_change = RoomChange(
                student_id=student.id,
                original_dormitory_id=current_check_in.dormitory_id,
                target_dormitory_id=form.target_dormitory_id.data,
                reason=form.reason.data,
                apply_date=date.today()
            )
            db.session.add(room_change)
            db.session.commit()
            
            flash('宿舍调换申请已提交，请等待管理员审核', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='申请调换宿舍',
                module='学生端',
                detail=f'学生 {student.name} 申请调换宿舍：{current_check_in.dormitory.dormitory_no} → {target_dorm.dormitory_no}，原因：{form.reason.data[:50]}...',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('student.room_changes'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'申请失败：{str(e)}', 'danger')
    
    return render_template(
        'student/room_change_apply.html',
        form=form,
        student=student,
        current_check_in=current_check_in
    )


# ==================== 报修管理 ====================

@student.route('/repairs')
def repairs():
    """
    我的报修记录
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取筛选参数
    status = request.args.get('status')
    
    # 构建查询
    query = Repair.query.filter_by(student_id=student.id)
    
    if status:
        query = query.filter_by(status=status)
    
    repairs = query.order_by(Repair.apply_time.desc()).all()
    
    return render_template(
        'student/repairs.html',
        student=student,
        repairs=repairs,
        status=status
    )


@student.route('/repairs/apply', methods=['GET', 'POST'])
def repair_apply():
    """
    提交报修申请
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 检查是否已入住
    current_check_in = CheckIn.query.filter_by(
        student_id=student.id,
        status='入住中'
    ).first()
    
    if not current_check_in:
        flash('您还未办理入住，无法提交报修申请', 'danger')
        return redirect(url_for('student.dormitory'))
    
    form = RepairForm()
    
    if form.validate_on_submit():
        try:
            # 创建报修申请
            repair = Repair(
                student_id=student.id,
                dormitory_id=current_check_in.dormitory_id,
                repair_type=form.repair_type.data,
                description=form.description.data,
                contact_phone=form.contact_phone.data,
                apply_time=datetime.now()
            )
            db.session.add(repair)
            db.session.commit()
            
            flash('报修申请已提交，管理员会尽快处理', 'success')
            
            # 记录日志
            SystemLog.create_log(
                user=current_user,
                operation='提交报修',
                module='学生端',
                detail=f'学生 {student.name} 提交报修申请：{form.repair_type.data} - {form.description.data[:50]}...',
                ip_address=request.remote_addr
            )
            
            return redirect(url_for('student.repairs'))
        
        except Exception as e:
            db.session.rollback()
            flash(f'提交失败：{str(e)}', 'danger')
    
    # 预填联系电话
    form.contact_phone.data = student.phone
    
    return render_template(
        'student/repair_apply.html',
        form=form,
        student=student,
        current_check_in=current_check_in
    )


@student.route('/repairs/<int:id>')
def repair_detail(id):
    """
    报修详情
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    repair = Repair.query.get_or_404(id)
    
    # 检查是否是该学生的报修
    if repair.student_id != student.id:
        flash('您无权查看此报修记录', 'danger')
        return redirect(url_for('student.repairs'))
    
    return render_template(
        'student/repair_detail.html',
        student=student,
        repair=repair
    )


@student.route('/repairs/cancel/<int:id>')
def repair_cancel(id):
    """
    取消报修申请
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    repair = Repair.query.get_or_404(id)
    
    # 检查是否是该学生的报修
    if repair.student_id != student.id:
        flash('您无权操作此报修记录', 'danger')
        return redirect(url_for('student.repairs'))
    
    # 检查状态
    if repair.status not in ['待处理']:
        flash('该报修已开始处理或已完成，无法取消', 'danger')
        return redirect(url_for('student.repairs'))
    
    try:
        repair.cancel('学生主动取消')
        
        flash('报修申请已取消', 'success')
        
        # 记录日志
        SystemLog.create_log(
            user=current_user,
            operation='取消报修',
            module='学生端',
            detail=f'学生 {student.name} 取消了报修申请',
            ip_address=request.remote_addr
        )
    
    except Exception as e:
        db.session.rollback()
        flash(f'操作失败：{str(e)}', 'danger')
    
    return redirect(url_for('student.repair_detail', id=id))


# ==================== 费用查询 ====================

@student.route('/fees')
def fees():
    """
    我的费用记录
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    # 获取筛选参数
    status = request.args.get('status')
    fee_type = request.args.get('fee_type')
    
    # 构建查询
    query = Fee.query.filter_by(student_id=student.id)
    
    if status:
        query = query.filter_by(status=status)
    if fee_type:
        query = query.filter_by(fee_type=fee_type)
    
    fees = query.order_by(Fee.billing_month.desc()).all()
    
    # 统计欠费
    unpaid_count = Fee.query.filter(
        Fee.student_id == student.id,
        Fee.status.in_(['未缴费', '已逾期'])
    ).count()
    
    unpaid_amount = db.session.query(
        db.func.sum(Fee.amount)
    ).filter(
        Fee.student_id == student.id,
        Fee.status.in_(['未缴费', '已逾期'])
    ).scalar() or 0
    
    return render_template(
        'student/fees.html',
        student=student,
        fees=fees,
        status=status,
        fee_type=fee_type,
        unpaid_count=unpaid_count,
        unpaid_amount=unpaid_amount
    )


@student.route('/fees/<int:id>')
def fee_detail(id):
    """
    费用详情
    """
    student = get_current_student()
    
    if not student:
        flash('未找到您的学生信息，请联系管理员', 'danger')
        return redirect(url_for('auth.logout'))
    
    fee = Fee.query.get_or_404(id)
    
    # 检查是否是该学生的费用
    if fee.student_id != student.id:
        flash('您无权查看此费用记录', 'danger')
        return redirect(url_for('student.fees'))
    
    return render_template(
        'student/fee_detail.html',
        student=student,
        fee=fee
    )
