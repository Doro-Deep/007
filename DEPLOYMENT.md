# 高校宿舍管理系统 - 运行部署教程

## 📚 项目概述

本项目是一个基于 Python Flask + MySQL 开发的高校宿舍管理系统，适用于课程设计和毕业设计。系统实现了学生入住登记、宿舍调换、宿舍欠费统计、报修申请、管理员后台审核、楼栋信息管理等完整功能。

### 技术栈

- **后端框架**: Python Flask 3.0
- **前端技术**: HTML5 + CSS3 + Bootstrap 5 + Font Awesome
- **数据库**: MySQL 5.7+
- **ORM**: SQLAlchemy
- **用户认证**: Flask-Login
- **表单验证**: Flask-WTF

### 主要功能模块

| 模块 | 功能描述 |
|------|----------|
| 用户认证 | 登录、注册、修改密码、权限控制 |
| 楼栋管理 | 楼栋增删改查、楼栋类型管理 |
| 宿舍管理 | 宿舍增删改查、床位管理、房间类型 |
| 学生管理 | 学生信息管理、入住登记、退房 |
| 宿舍调换 | 调换申请、管理员审核 |
| 报修管理 | 报修申请、处理、完成流程 |
| 费用管理 | 费用录入、缴费管理、欠费统计 |
| 系统日志 | 操作日志记录、查询 |

---

## 📁 项目结构

```
dormitory_management/
├── app/                          # 应用主目录
│   ├── __init__.py              # Flask 应用初始化
│   ├── models.py                # 数据库模型定义
│   ├── forms.py                 # 表单类定义
│   ├── routes/                  # 路由模块
│   │   ├── __init__.py
│   │   ├── main.py              # 主路由
│   │   ├── auth.py              # 认证路由
│   │   ├── admin.py             # 管理员路由
│   │   └── student.py           # 学生路由
│   ├── templates/               # 模板文件
│   │   ├── base.html            # 基础模板
│   │   ├── auth/                # 认证页面
│   │   │   ├── login.html
│   │   │   ├── register.html
│   │   │   ├── change_password.html
│   │   │   └── profile.html
│   │   ├── admin/               # 管理员页面
│   │   │   ├── dashboard.html
│   │   │   ├── buildings.html
│   │   │   ├── building_form.html
│   │   │   ├── dormitories.html
│   │   │   └── ...
│   │   ├── student/             # 学生页面
│   │   │   ├── dashboard.html
│   │   │   ├── dormitory.html
│   │   │   ├── room_changes.html
│   │   │   ├── room_change_apply.html
│   │   │   ├── repairs.html
│   │   │   ├── repair_apply.html
│   │   │   └── fees.html
│   │   ├── errors/              # 错误页面
│   │   │   ├── 403.html
│   │   │   ├── 404.html
│   │   │   └── 500.html
│   │   └── main/                # 通用页面
│   │       ├── about.html
│   │       └── contact.html
│   └── static/                  # 静态文件
│       └── css/
│           └── style.css        # 自定义样式
├── database/                    # 数据库目录
│   └── init.sql                 # 数据库初始化脚本
├── config.py                    # 配置文件
├── requirements.txt             # 依赖包列表
├── run.py                       # 应用入口文件
└── DEPLOYMENT.md                # 部署教程
```

---

## 🔧 环境准备

### 1. 安装 Python

系统要求：Python 3.8 或更高版本

下载地址：https://www.python.org/downloads/

验证安装：
```bash
python --version
pip --version
```

### 2. 安装 MySQL

系统要求：MySQL 5.7 或 MySQL 8.0+

下载地址：https://dev.mysql.com/downloads/mysql/

安装时记住 root 用户密码。

验证安装：
```bash
mysql --version
```

### 3. 安装虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# Windows 激活虚拟环境
venv\Scripts\activate

# Linux/Mac 激活虚拟环境
source venv/bin/activate
```

---

## 🗄️ 数据库配置

### 1. 创建数据库

方法一：使用 MySQL 命令行

```bash
# 登录 MySQL
mysql -u root -p

# 执行初始化脚本（需要先切换到项目 database 目录）
source d:/ai_code/007/database/init.sql
```

方法二：使用图形化工具（如 Navicat、MySQL Workbench）

1. 打开图形化工具，连接 MySQL
2. 创建新数据库 `dormitory_management`（字符集 utf8mb4）
3. 打开 `database/init.sql` 文件并执行

### 2. 数据库表说明

初始化脚本会创建以下 9 个核心数据表：

| 表名 | 说明 |
|------|------|
| users | 用户表（管理员和学生） |
| students | 学生信息表 |
| buildings | 楼栋信息表 |
| dormitories | 宿舍表 |
| check_ins | 入住登记表 |
| room_changes | 宿舍调换申请表 |
| fees | 宿舍费用表 |
| repairs | 报修申请表 |
| system_logs | 系统日志表 |

### 3. 初始测试数据

初始化脚本会插入以下测试数据：

**管理员账户：**
- 用户名：`admin`
- 密码：`admin123`

**学生账户：**
- 用户名：`2021001` - `2021006`
- 密码：`123456`

---

## 📦 安装依赖

### 1. 安装项目依赖

```bash
# 确保虚拟环境已激活
pip install -r requirements.txt
```

### 2. 依赖包说明

| 包名 | 版本 | 说明 |
|------|------|------|
| Flask | 3.0.0 | Web 框架核心 |
| Flask-SQLAlchemy | 3.1.1 | ORM 框架 |
| Flask-Login | 0.6.3 | 用户认证 |
| Flask-WTF | 1.2.1 | 表单处理 |
| Flask-Migrate | 4.0.5 | 数据库迁移 |
| PyMySQL | 1.1.0 | MySQL 驱动 |
| cryptography | 41.0.7 | 加密库 |
| Werkzeug | 3.0.1 | WSGI 工具库 |
| WTForms | 3.1.1 | 表单验证 |

---

## ⚙️ 配置修改

### 1. 数据库连接配置

打开 `config.py` 文件，修改数据库连接字符串：

```python
# 默认为：
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/dormitory_management'

# 根据实际情况修改：
# 格式：mysql+pymysql://用户名:密码@主机:端口/数据库名
```

修改说明：
- `root`：MySQL 用户名
- `123456`：MySQL 密码（请修改为您的实际密码）
- `localhost`：MySQL 主机地址
- `3306`：MySQL 端口号
- `dormitory_management`：数据库名称

### 2. 其他配置（可选）

```python
# 应用密钥（生产环境请修改）
SECRET_KEY = 'dormitory-management-system-secret-key-2024'

# 页面每页显示记录数
PER_PAGE = 10
```

---

## 🚀 运行项目

### 1. 启动开发服务器

```bash
# Windows
python run.py

# 或使用 Flask CLI
set FLASK_APP=run.py
set FLASK_ENV=development
flask run
```

### 2. 访问系统

启动成功后，在浏览器中访问：

```
http://localhost:5000
```

### 3. 测试账号

**管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

**学生账号（示例）：**
- 用户名：`2021001`
- 密码：`123456`

---

## 📋 功能使用指南

### 管理员功能

#### 1. 仪表盘
- 查看系统统计数据（学生数、楼栋数、入住率等）
- 查看待处理事项（调换申请、报修、欠费）
- 查看最近操作日志和报修记录

#### 2. 楼栋管理
- **添加楼栋**：填写楼栋名称、类型、总楼层、每层房间数等信息
- **编辑楼栋**：修改楼栋信息
- **停用楼栋**：软删除楼栋（仅空楼栋可停用）
- **查看宿舍**：点击楼栋名称查看该楼栋所有宿舍

#### 3. 宿舍管理
- **添加宿舍**：填写宿舍编号、所属楼栋、楼层、房间类型、床位数、月租等
- **编辑宿舍**：修改宿舍信息
- **停用宿舍**：软删除宿舍（仅空宿舍可停用）
- **宿舍详情**：查看宿舍入住学生、报修记录、费用记录

#### 4. 学生管理
- **添加学生**：填写学号、姓名、班级、专业等信息，自动创建用户账户（默认密码 123456）
- **编辑学生**：修改学生信息
- **学生离校**：软删除学生（需先退房）
- **重置密码**：将学生密码重置为 123456
- **学生详情**：查看入住记录、费用记录、报修记录、调换记录

#### 5. 入住管理
- **办理入住**：选择学生、宿舍、床位号、入住日期
- **办理退房**：将学生从宿舍迁出，更新入住人数
- **入住记录查询**：按状态、楼栋筛选查看入住记录

#### 6. 调换审核
- **查看申请**：查看所有调换申请
- **审核申请**：同意或拒绝调换申请
  - 同意：自动办理原宿舍退房，办理新宿舍入住
  - 拒绝：需填写拒绝理由

#### 7. 报修管理
- **查看报修**：按状态、类型筛选查看报修记录
- **开始处理**：分配维修人员，开始处理报修
- **完成处理**：填写维修备注、维修费用，标记完成
- **取消报修**：取消待处理的报修

#### 8. 费用管理
- **添加费用**：录入住宿费、水电费、维修费等
- **确认缴费**：标记费用为已缴费状态
- **费用统计**：按学生、楼栋统计欠费情况
  - 欠费学生排行
  - 各楼栋欠费统计
  - 总体欠费金额

#### 9. 系统日志
- **查看日志**：按模块、操作、用户筛选查看系统日志
- **日志记录**：记录所有关键操作（登录、增删改等）

### 学生功能

#### 1. 仪表盘
- 查看个人信息和宿舍信息
- 查看待处理事项（调换申请、报修进度、未缴费用）
- 查看最近的报修记录和费用记录

#### 2. 我的宿舍
- 查看当前宿舍信息（楼栋、宿舍号、类型、设施、月租）
- 查看室友信息
- 快捷操作：申请调换宿舍、提交报修

#### 3. 调换申请
- **查看记录**：查看所有调换申请记录及审核状态
- **提交申请**：
  - 选择目标宿舍（仅显示有空床位且符合性别要求的宿舍）
  - 填写调换原因
  - 等待管理员审核

#### 4. 报修管理
- **查看记录**：查看所有报修记录及处理进度
- **提交报修**：
  - 选择报修类型（水电、家具、门窗、网络、其他）
  - 详细描述问题
  - 填写联系电话
- **取消报修**：可取消待处理的报修

#### 5. 费用查询
- **查看费用**：按类型、状态筛选查看费用记录
- **费用详情**：查看费用详细信息
- **欠费提醒**：系统自动提醒未缴和逾期费用

#### 6. 个人中心
- **个人信息**：查看个人基本信息
- **修改密码**：修改登录密码
- **查看宿舍**：快速跳转至宿舍信息页面

---

## 📊 业务流程说明

### 1. 学生入住流程

```
学生注册 → 管理员添加学生 → 管理员办理入住 → 分配宿舍和床位
              ↓
      自动创建用户账户（默认密码 123456）
              ↓
      学生可登录系统查看个人信息
```

### 2. 宿舍调换流程

```
学生提交调换申请 → 管理员审核
         ↓                    ↓
    审核通过            审核拒绝
         ↓                    ↓
  自动办理退房          通知学生
  自动办理入住
         ↓
    更新宿舍入住人数
```

### 3. 报修处理流程

```
学生提交报修 → 管理员分配维修人员 → 维修人员上门维修
      ↓                ↓                    ↓
  状态：待处理    状态：处理中         状态：已完成
                                         ↓
                                    记录维修费用
```

### 4. 费用管理流程

```
管理员录入费用 → 学生查看费用 → 学生缴费 → 管理员确认缴费
      ↓
  系统自动检查逾期
      ↓
  逾期标记为"已逾期"
```

---

## 🛠️ 常见问题

### 1. 数据库连接失败

**问题描述：** 启动时提示 `pymysql.err.OperationalError`

**解决方案：**
1. 确认 MySQL 服务是否启动
2. 检查 `config.py` 中的数据库连接配置
3. 确认数据库 `dormitory_management` 是否存在
4. 检查用户名和密码是否正确

### 2. 模块导入错误

**问题描述：** 提示 `ModuleNotFoundError: No module named 'xxx'`

**解决方案：**
```bash
# 重新安装依赖
pip install -r requirements.txt

# 或手动安装缺失的包
pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF PyMySQL
```

### 3. 虚拟环境问题

**问题描述：** Windows 下无法激活虚拟环境

**解决方案：**
```bash
# 以管理员身份运行 PowerShell，执行：
Set-ExecutionPolicy RemoteSigned

# 然后重新激活虚拟环境
venv\Scripts\activate
```

### 4. 中文乱码问题

**问题描述：** 数据库中文字段显示乱码

**解决方案：**
1. 确保数据库使用 `utf8mb4` 字符集
2. 检查 MySQL 配置文件（my.ini）：
```ini
[mysqld]
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci

[client]
default-character-set=utf8mb4
```

### 5. 端口占用问题

**问题描述：** 端口 5000 被占用

**解决方案：**
```bash
# 方法1：使用其他端口
flask run --port 8080

# 方法2：在 run.py 中修改端口
app.run(host='0.0.0.0', port=8080, debug=True)
```

---

## 🔒 安全建议

### 生产环境部署

1. **修改默认密码**
   - 修改管理员账户密码
   - 修改学生账户默认密码

2. **修改密钥**
   ```python
   # config.py
   SECRET_KEY = '你的新密钥（复杂随机字符串）'
   ```

3. **关闭调试模式**
   ```python
   # run.py
   app.run(host='0.0.0.0', port=5000, debug=False)
   ```

4. **使用生产级 WSGI 服务器**
   ```bash
   # 安装 Gunicorn
   pip install gunicorn
   
   # 启动
   gunicorn -w 4 -b 0.0.0.0:5000 run:app
   ```

5. **配置 HTTPS**
   - 使用 Nginx 反向代理
   - 配置 SSL 证书

### 数据库安全

1. **使用专用数据库用户**
   - 不要使用 root 用户连接应用
   - 创建仅拥有必要权限的用户

2. **定期备份**
   ```bash
   # 备份数据库
   mysqldump -u root -p dormitory_management > backup.sql
   ```

---

## 📝 扩展开发建议

### 功能扩展

1. **Excel 导入导出**
   - 学生信息批量导入
   - 费用报表导出

2. **图片上传**
   - 学生照片上传
   - 报修图片上传

3. **消息通知**
   - 审核结果通知
   - 欠费提醒
   - 维修进度通知

4. **数据统计图表**
   - 使用 ECharts 或 Chart.js
   - 入住率统计图表
   - 欠费统计图表

### 技术升级

1. **前端框架升级**
   - 使用 Vue.js 或 React
   - 前后端分离架构

2. **缓存优化**
   - 使用 Redis 缓存
   - 减少数据库查询

3. **接口文档**
   - 使用 Flask-RESTful
   - 自动生成 API 文档

---

## 📞 技术支持

如有问题，请检查：
1. Python 版本是否符合要求
2. 依赖包是否正确安装
3. 数据库配置是否正确
4. 数据库是否已初始化

---

## 📄 开源协议

本项目仅供学习交流使用，请勿用于商业用途。

---

**祝您使用愉快！** 🎉
