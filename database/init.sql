-- =============================================
-- 高校宿舍管理系统数据库初始化脚本
-- 数据库名称：dormitory_management
-- 字符集：utf8mb4
-- =============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS dormitory_management DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE dormitory_management;

-- =============================================
-- 1. 用户表（存储系统用户信息，包括管理员和学生）
-- =============================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID，主键',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名，唯一',
    password VARCHAR(255) NOT NULL COMMENT '密码，加密存储',
    role ENUM('admin', 'student') NOT NULL DEFAULT 'student' COMMENT '用户角色：admin-管理员，student-学生',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态：1-正常，0-禁用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- =============================================
-- 2. 学生信息表（存储学生详细信息）
-- =============================================
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '学生ID，主键',
    student_id VARCHAR(20) NOT NULL UNIQUE COMMENT '学号，唯一',
    name VARCHAR(50) NOT NULL COMMENT '学生姓名',
    gender ENUM('男', '女') NOT NULL COMMENT '性别',
    class VARCHAR(50) NOT NULL COMMENT '班级',
    major VARCHAR(100) NOT NULL COMMENT '专业',
    phone VARCHAR(20) COMMENT '联系电话',
    email VARCHAR(100) COMMENT '邮箱',
    user_id INT COMMENT '关联的用户ID',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态：1-在校，0-已离校',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_student_id (student_id),
    INDEX idx_name (name),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- =============================================
-- 3. 楼栋信息表（存储宿舍楼栋信息）
-- =============================================
CREATE TABLE IF NOT EXISTS buildings (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '楼栋ID，主键',
    building_name VARCHAR(50) NOT NULL UNIQUE COMMENT '楼栋名称，如：1号楼、2号楼',
    building_type ENUM('男生宿舍', '女生宿舍', '混合宿舍') NOT NULL COMMENT '楼栋类型',
    total_floors INT NOT NULL COMMENT '总楼层数',
    rooms_per_floor INT NOT NULL COMMENT '每层房间数',
    description TEXT COMMENT '楼栋描述',
    manager_name VARCHAR(50) COMMENT '楼管姓名',
    manager_phone VARCHAR(20) COMMENT '楼管电话',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态：1-使用中，0-停用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_building_name (building_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='楼栋信息表';

-- =============================================
-- 4. 宿舍表（存储宿舍房间信息）
-- =============================================
CREATE TABLE IF NOT EXISTS dormitories (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '宿舍ID，主键',
    dormitory_no VARCHAR(20) NOT NULL UNIQUE COMMENT '宿舍编号，如：101、203',
    building_id INT NOT NULL COMMENT '所属楼栋ID',
    floor INT NOT NULL COMMENT '所在楼层',
    room_type ENUM('2人间', '4人间', '6人间', '8人间') NOT NULL COMMENT '房间类型',
    total_beds INT NOT NULL COMMENT '总床位数',
    occupied_beds INT NOT NULL DEFAULT 0 COMMENT '已入住床位数',
    price_per_month DECIMAL(10, 2) NOT NULL COMMENT '每月住宿费',
    facilities TEXT COMMENT '房间设施描述',
    status TINYINT(1) NOT NULL DEFAULT 1 COMMENT '状态：1-可用，0-不可用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_dormitory_no (dormitory_no),
    INDEX idx_building_id (building_id),
    INDEX idx_floor (floor),
    FOREIGN KEY (building_id) REFERENCES buildings(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宿舍表';

-- =============================================
-- 5. 入住登记表（存储学生入住记录）
-- =============================================
CREATE TABLE IF NOT EXISTS check_ins (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '入住登记ID，主键',
    student_id INT NOT NULL COMMENT '学生ID',
    dormitory_id INT NOT NULL COMMENT '宿舍ID',
    bed_no INT NOT NULL COMMENT '床位号',
    check_in_date DATE NOT NULL COMMENT '入住日期',
    check_out_date DATE COMMENT '退房日期',
    status ENUM('入住中', '已退房') NOT NULL DEFAULT '入住中' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_student_id (student_id),
    INDEX idx_dormitory_id (dormitory_id),
    INDEX idx_status (status),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (dormitory_id) REFERENCES dormitories(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='入住登记表';

-- =============================================
-- 6. 宿舍调换申请表（存储宿舍调换申请记录）
-- =============================================
CREATE TABLE IF NOT EXISTS room_changes (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '调换申请ID，主键',
    student_id INT NOT NULL COMMENT '学生ID',
    original_dormitory_id INT NOT NULL COMMENT '原宿舍ID',
    target_dormitory_id INT NOT NULL COMMENT '目标宿舍ID',
    reason TEXT NOT NULL COMMENT '调换原因',
    status ENUM('待审核', '已同意', '已拒绝') NOT NULL DEFAULT '待审核' COMMENT '审核状态',
    admin_comment TEXT COMMENT '管理员审核意见',
    apply_date DATE NOT NULL COMMENT '申请日期',
    approve_date DATE COMMENT '审核日期',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_student_id (student_id),
    INDEX idx_status (status),
    INDEX idx_apply_date (apply_date),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (original_dormitory_id) REFERENCES dormitories(id) ON DELETE CASCADE,
    FOREIGN KEY (target_dormitory_id) REFERENCES dormitories(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宿舍调换申请表';

-- =============================================
-- 7. 宿舍费用表（存储宿舍费用和欠费信息）
-- =============================================
CREATE TABLE IF NOT EXISTS fees (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '费用记录ID，主键',
    student_id INT NOT NULL COMMENT '学生ID',
    dormitory_id INT NOT NULL COMMENT '宿舍ID',
    fee_type ENUM('住宿费', '水电费', '维修费') NOT NULL COMMENT '费用类型',
    amount DECIMAL(10, 2) NOT NULL COMMENT '费用金额',
    billing_month DATE NOT NULL COMMENT '计费月份',
    due_date DATE NOT NULL COMMENT '缴费截止日期',
    payment_date DATE COMMENT '实际缴费日期',
    status ENUM('未缴费', '已缴费', '已逾期') NOT NULL DEFAULT '未缴费' COMMENT '缴费状态',
    payment_method VARCHAR(50) COMMENT '缴费方式',
    remark TEXT COMMENT '备注',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_student_id (student_id),
    INDEX idx_dormitory_id (dormitory_id),
    INDEX idx_status (status),
    INDEX idx_billing_month (billing_month),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (dormitory_id) REFERENCES dormitories(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宿舍费用表';

-- =============================================
-- 8. 报修申请表（存储报修申请和处理记录）
-- =============================================
CREATE TABLE IF NOT EXISTS repairs (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '报修申请ID，主键',
    student_id INT NOT NULL COMMENT '申请学生ID',
    dormitory_id INT NOT NULL COMMENT '宿舍ID',
    repair_type ENUM('水电维修', '家具维修', '门窗维修', '网络维修', '其他') NOT NULL COMMENT '报修类型',
    description TEXT NOT NULL COMMENT '问题描述',
    contact_phone VARCHAR(20) COMMENT '联系电话',
    status ENUM('待处理', '处理中', '已完成', '已取消') NOT NULL DEFAULT '待处理' COMMENT '处理状态',
    apply_time DATETIME NOT NULL COMMENT '申请时间',
    handle_time DATETIME COMMENT '处理开始时间',
    complete_time DATETIME COMMENT '完成时间',
    handler_name VARCHAR(50) COMMENT '维修人员姓名',
    handler_comment TEXT COMMENT '维修备注',
    cost DECIMAL(10, 2) DEFAULT 0.00 COMMENT '维修费用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_student_id (student_id),
    INDEX idx_dormitory_id (dormitory_id),
    INDEX idx_status (status),
    INDEX idx_apply_time (apply_time),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (dormitory_id) REFERENCES dormitories(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报修申请表';

-- =============================================
-- 9. 系统日志表（存储系统操作日志）
-- =============================================
CREATE TABLE IF NOT EXISTS system_logs (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '日志ID，主键',
    user_id INT COMMENT '操作用户ID',
    username VARCHAR(50) COMMENT '操作用户名',
    operation VARCHAR(100) NOT NULL COMMENT '操作类型',
    module VARCHAR(50) NOT NULL COMMENT '操作模块',
    detail TEXT COMMENT '操作详情',
    ip_address VARCHAR(50) COMMENT 'IP地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_user_id (user_id),
    INDEX idx_module (module),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统日志表';

-- =============================================
-- 插入初始数据
-- =============================================

-- 插入默认管理员账户（密码：admin123，使用 MD5 加密）
INSERT INTO users (username, password, role, status) VALUES 
('admin', 'e10adc3949ba59abbe56e057f20f883e', 'admin', 1);

-- 插入示例楼栋数据
INSERT INTO buildings (building_name, building_type, total_floors, rooms_per_floor, description, manager_name, manager_phone, status) VALUES 
('1号楼', '男生宿舍', 6, 20, '新建男生宿舍楼，设施齐全', '张师傅', '13800138001', 1),
('2号楼', '女生宿舍', 6, 20, '新建女生宿舍楼，环境优美', '李阿姨', '13800138002', 1),
('3号楼', '混合宿舍', 5, 15, '研究生宿舍，条件较好', '王师傅', '13800138003', 1);

-- 插入示例宿舍数据
INSERT INTO dormitories (dormitory_no, building_id, floor, room_type, total_beds, occupied_beds, price_per_month, facilities, status) VALUES 
-- 1号楼（男生宿舍）
('101', 1, 1, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),
('102', 1, 1, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),
('103', 1, 1, '6人间', 6, 0, 600.00, '空调、热水器、公共卫生间', 1),
('104', 1, 1, '6人间', 6, 0, 600.00, '空调、热水器、公共卫生间', 1),
('201', 1, 2, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),
('202', 1, 2, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),

-- 2号楼（女生宿舍）
('101', 2, 1, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),
('102', 2, 1, '4人间', 4, 0, 800.00, '空调、热水器、独立卫生间、洗衣机', 1),
('103', 2, 1, '6人间', 6, 0, 600.00, '空调、热水器、公共卫生间', 1),
('104', 2, 1, '6人间', 6, 0, 600.00, '空调、热水器、公共卫生间', 1),

-- 3号楼（混合宿舍）
('101', 3, 1, '2人间', 2, 0, 1200.00, '空调、热水器、独立卫生间、洗衣机、书桌', 1),
('102', 3, 1, '2人间', 2, 0, 1200.00, '空调、热水器、独立卫生间、洗衣机、书桌', 1);

-- 插入示例学生数据
INSERT INTO students (student_id, name, gender, class, major, phone, email, status) VALUES 
('2021001', '张三', '男', '计算机2101班', '计算机科学与技术', '13900139001', 'zhangsan@example.com', 1),
('2021002', '李四', '男', '计算机2101班', '计算机科学与技术', '13900139002', 'lisi@example.com', 1),
('2021003', '王五', '男', '计算机2102班', '计算机科学与技术', '13900139003', 'wangwu@example.com', 1),
('2021004', '赵六', '女', '软件工程2101班', '软件工程', '13900139004', 'zhaoliu@example.com', 1),
('2021005', '钱七', '女', '软件工程2101班', '软件工程', '13900139005', 'qianqi@example.com', 1),
('2021006', '孙八', '男', '人工智能2101班', '人工智能', '13900139006', 'sunba@example.com', 1);

-- 插入示例学生用户账户（密码：123456，使用 MD5 加密）
INSERT INTO users (username, password, role, status) VALUES 
('2021001', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1),
('2021002', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1),
('2021003', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1),
('2021004', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1),
('2021005', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1),
('2021006', 'e10adc3949ba59abbe56e057f20f883e', 'student', 1);

-- 更新学生表与用户表的关联
UPDATE students SET user_id = (SELECT id FROM users WHERE username = student_id);

-- 插入示例入住登记
INSERT INTO check_ins (student_id, dormitory_id, bed_no, check_in_date, status) VALUES 
(1, 1, 1, '2021-09-01', '入住中'),
(2, 1, 2, '2021-09-01', '入住中'),
(3, 1, 3, '2021-09-01', '入住中'),
(4, 7, 1, '2021-09-01', '入住中'),
(5, 7, 2, '2021-09-01', '入住中'),
(6, 11, 1, '2021-09-01', '入住中');

-- 更新宿舍已入住床位数
UPDATE dormitories SET occupied_beds = 3 WHERE id = 1;
UPDATE dormitories SET occupied_beds = 2 WHERE id = 7;
UPDATE dormitories SET occupied_beds = 1 WHERE id = 11;

-- 插入示例费用记录
INSERT INTO fees (student_id, dormitory_id, fee_type, amount, billing_month, due_date, status, remark) VALUES 
(1, 1, '住宿费', 800.00, '2026-04-01', '2026-04-30', '已缴费', '2026年4月住宿费'),
(1, 1, '水电费', 120.50, '2026-04-01', '2026-04-30', '未缴费', '2026年4月水电费'),
(2, 1, '住宿费', 800.00, '2026-04-01', '2026-04-30', '已缴费', '2026年4月住宿费'),
(2, 1, '水电费', 120.50, '2026-04-01', '2026-04-30', '已逾期', '2026年4月水电费'),
(3, 1, '住宿费', 800.00, '2026-04-01', '2026-04-30', '未缴费', '2026年4月住宿费'),
(4, 7, '住宿费', 800.00, '2026-04-01', '2026-04-30', '已缴费', '2026年4月住宿费'),
(5, 7, '住宿费', 800.00, '2026-04-01', '2026-04-30', '未缴费', '2026年4月住宿费'),
(6, 11, '住宿费', 1200.00, '2026-04-01', '2026-04-30', '已缴费', '2026年4月住宿费');

-- 插入示例报修申请
INSERT INTO repairs (student_id, dormitory_id, repair_type, description, contact_phone, status, apply_time) VALUES 
(1, 1, '水电维修', '宿舍卫生间水龙头漏水', '13900139001', '待处理', '2026-04-20 10:30:00'),
(2, 1, '家具维修', '书桌抽屉损坏，无法关闭', '13900139002', '处理中', '2026-04-18 14:20:00'),
(4, 7, '网络维修', '宿舍网络无法连接，WiFi信号弱', '13900139004', '已完成', '2026-04-15 09:00:00');

-- 插入示例宿舍调换申请
INSERT INTO room_changes (student_id, original_dormitory_id, target_dormitory_id, reason, status, apply_date) VALUES 
(3, 1, 2, '想和同班同学住在一起，作息时间更一致', '待审核', '2026-04-25'),
(6, 11, 12, '房间朝向不好，想换到向阳的房间', '已同意', '2026-04-10');
