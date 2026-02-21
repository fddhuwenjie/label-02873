# 学生成绩管理系统 - Python 开发说明

本文档详细说明如何在本地环境搭建和运行纯 Python 后端服务。

## 目录

- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [详细安装步骤](#详细安装步骤)
- [数据库配置](#数据库配置)
- [运行服务](#运行服务)
- [运行测试](#运行测试)
- [API 测试](#api-测试)
- [常见问题](#常见问题)

---

## 环境要求

- Python 3.9 或更高版本
- MySQL 8.0+ 或 MariaDB 10.5+
- pip（Python 包管理器）

### 检查环境

```bash
# 检查 Python 版本
python3 --version  # 应显示 Python 3.9+

# 检查 pip
pip3 --version

# 检查 MySQL（如果已安装）
mysql --version
```

---

## 快速开始

如果你已经有 MySQL 数据库，可以按以下步骤快速启动：

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境并激活
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置数据库连接（修改为你的数据库信息）
export DATABASE_URL="mysql+pymysql://用户名:密码@localhost:3306/student_grade"

# 5. 初始化数据库（首次运行）
mysql -u 用户名 -p密码 < sql/01_schema.sql
mysql -u 用户名 -p密码 student_grade < sql/02_init_data.sql
python init_db.py

# 6. 启动服务
python run.py
```

服务启动后访问：http://localhost:5001

---

## 详细安装步骤

### 步骤 1：克隆或下载项目

```bash
# 进入后端目录
cd backend
```

### 步骤 2：创建 Python 虚拟环境

虚拟环境可以隔离项目依赖，避免与系统 Python 包冲突。

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate

# Windows CMD:
venv\Scripts\activate.bat

# Windows PowerShell:
venv\Scripts\Activate.ps1
```

激活后，命令行提示符前会显示 `(venv)`。

### 步骤 3：安装 Python 依赖

```bash
# 确保在虚拟环境中
pip install -r requirements.txt
```

依赖包说明：

| 包名 | 版本 | 说明 |
|------|------|------|
| Flask | 3.0.0 | Web 框架 |
| Flask-SQLAlchemy | 3.1.1 | ORM 数据库操作 |
| Flask-CORS | 4.0.0 | 跨域支持 |
| Flask-JWT-Extended | 4.6.0 | JWT 认证 |
| PyMySQL | 1.1.0 | MySQL 驱动 |
| cryptography | 41.0.7 | 加密支持 |
| gunicorn | 21.2.0 | 生产级 WSGI 服务器 |
| python-dotenv | 1.0.0 | 环境变量管理 |
| Werkzeug | 3.0.1 | WSGI 工具库 |

### 步骤 4：配置环境变量

复制环境变量模板并修改：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```bash
# 数据库连接字符串
# 格式: mysql+pymysql://用户名:密码@主机:端口/数据库名
DATABASE_URL=mysql+pymysql://student:student123@localhost:3306/student_grade

# Flask 密钥（生产环境请使用随机字符串）
SECRET_KEY=your-secret-key-here

# JWT 签名密钥（生产环境请使用随机字符串）
JWT_SECRET_KEY=your-jwt-secret-here

# 运行环境
FLASK_ENV=development
```

也可以直接设置环境变量（不使用 .env 文件）：

```bash
# macOS/Linux
export DATABASE_URL="mysql+pymysql://student:student123@localhost:3306/student_grade"
export SECRET_KEY="your-secret-key"
export JWT_SECRET_KEY="your-jwt-secret"

# Windows CMD
set DATABASE_URL=mysql+pymysql://student:student123@localhost:3306/student_grade
set SECRET_KEY=your-secret-key
set JWT_SECRET_KEY=your-jwt-secret

# Windows PowerShell
$env:DATABASE_URL="mysql+pymysql://student:student123@localhost:3306/student_grade"
$env:SECRET_KEY="your-secret-key"
$env:JWT_SECRET_KEY="your-jwt-secret"
```

---

## 数据库配置

### 方式 A：使用本地 MySQL

#### 1. 安装 MySQL

```bash
# macOS (Homebrew)
brew install mysql
brew services start mysql

# Ubuntu/Debian
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql

# Windows
# 下载安装包: https://dev.mysql.com/downloads/mysql/
```

#### 2. 创建数据库和用户

```bash
# 登录 MySQL（root 用户）
mysql -u root -p

# 执行以下 SQL
CREATE DATABASE student_grade DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'student'@'localhost' IDENTIFIED BY 'student123';
GRANT ALL PRIVILEGES ON student_grade.* TO 'student'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

#### 3. 导入表结构和数据

```bash
# 导入表结构
mysql -u student -pstudent123 student_grade < sql/01_schema.sql

# 导入测试数据
mysql -u student -pstudent123 student_grade < sql/02_init_data.sql
```

#### 4. 初始化用户密码

```bash
# 生成正确的密码哈希
python init_db.py
```

### 方式 B：使用 Docker 运行 MySQL

如果不想在本地安装 MySQL，可以使用 Docker：

```bash
# 启动 MySQL 容器
docker run -d \
  --name student-mysql \
  -e MYSQL_ROOT_PASSWORD=root123456 \
  -e MYSQL_DATABASE=student_grade \
  -e MYSQL_USER=student \
  -e MYSQL_PASSWORD=student123 \
  -p 3306:3306 \
  mysql:8.0 --default-authentication-plugin=mysql_native_password

# 等待 MySQL 启动（约 30 秒）
sleep 30

# 导入表结构和数据
docker exec -i student-mysql mysql -ustudent -pstudent123 student_grade < sql/01_schema.sql
docker exec -i student-mysql mysql -ustudent -pstudent123 student_grade < sql/02_init_data.sql

# 初始化用户
python init_db.py
```

### 数据库表结构

系统包含 4 张核心表：

```
┌─────────────┐     ┌─────────────┐
│   users     │     │  students   │
├─────────────┤     ├─────────────┤
│ id          │     │ id          │
│ username    │     │ student_no  │
│ password    │     │ name        │
│ role        │◄────│ user_id     │
│ real_name   │     │ class_name  │
│ email       │     │ major       │
└─────────────┘     └─────────────┘
       │                   │
       │                   │
       ▼                   ▼
┌─────────────┐     ┌─────────────┐
│  courses    │     │   grades    │
├─────────────┤     ├─────────────┤
│ id          │     │ id          │
│ course_no   │     │ student_id  │◄──┐
│ name        │◄────│ course_id   │   │
│ credit      │     │ score       │   │
│ teacher_id  │     │ semester    │   │
└─────────────┘     └─────────────┘   │
                           │          │
                           └──────────┘
```

---

## 运行服务

### 开发模式

```bash
# 方式 1：使用启动脚本（推荐）
python run.py

# 指定端口
python run.py --port 8000

# 启用调试模式（代码修改自动重载）
python run.py --debug

# 方式 2：使用 Flask 命令
flask run --host=0.0.0.0 --port=5000

# 调试模式
flask run --host=0.0.0.0 --port=5000 --debug
```

### 生产模式

```bash
# 使用 Gunicorn（推荐）
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"

# 参数说明：
# -w 4: 4 个工作进程
# -b 0.0.0.0:5000: 绑定地址和端口
```

### 验证服务

```bash
# 健康检查
curl http://localhost:5001/health
# 响应: {"status": "healthy"}
```

---

## 运行测试

项目包含完整的单元测试，使用 pytest 框架。

### 安装测试依赖

```bash
pip install pytest pytest-cov
```

### 运行所有测试

```bash
# 在 backend 目录下
python -m pytest tests/ -v
```

### 运行特定测试

```bash
# 运行认证测试
python -m pytest tests/test_auth.py -v

# 运行学生模块测试
python -m pytest tests/test_students.py -v

# 运行校验器测试
python -m pytest tests/test_validators.py -v
```

### 生成覆盖率报告

```bash
python -m pytest tests/ --cov=app --cov-report=html
# 报告生成在 htmlcov/ 目录
```

### 测试文件说明

| 文件 | 说明 |
|------|------|
| tests/conftest.py | 测试配置和 fixtures |
| tests/test_auth.py | 认证模块测试 |
| tests/test_students.py | 学生管理测试 |
| tests/test_courses.py | 课程管理测试 |
| tests/test_grades.py | 成绩管理测试 |
| tests/test_validators.py | 输入校验测试 |

---

## API 测试

### 使用 curl 测试

```bash
# 1. 登录获取 Token
curl -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 保存返回的 token

# 2. 获取学生列表
curl -X GET "http://localhost:5001/api/students?page=1&per_page=10" \
  -H "Authorization: Bearer <你的token>"

# 3. 获取课程列表
curl -X GET "http://localhost:5001/api/courses?page=1" \
  -H "Authorization: Bearer <你的token>"

# 4. 获取统计数据
curl -X GET http://localhost:5001/api/statistics/overview \
  -H "Authorization: Bearer <你的token>"
```

### 使用 Python 测试

```python
import requests

BASE_URL = "http://localhost:5001/api"

# 登录
response = requests.post(f"{BASE_URL}/auth/login", json={
    "username": "admin",
    "password": "admin123"
})
token = response.json()["data"]["token"]

# 设置请求头
headers = {"Authorization": f"Bearer {token}"}

# 获取学生列表
students = requests.get(f"{BASE_URL}/students", headers=headers)
print(students.json())

# 获取统计数据
stats = requests.get(f"{BASE_URL}/statistics/overview", headers=headers)
print(stats.json())
```

### 测试账号

| 角色 | 用户名 | 密码 | 权限 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 全部权限 |
| 教师 | teacher | teacher123 | 学生/课程/成绩管理 |
| 学生 | student | student123 | 查看权限 |

---

## 常见问题

### Q1: ModuleNotFoundError: No module named 'xxx'

确保已激活虚拟环境并安装依赖：

```bash
source venv/bin/activate  # 激活虚拟环境
pip install -r requirements.txt  # 安装依赖
```

### Q2: 数据库连接失败

1. 检查 MySQL 服务是否启动：
```bash
# macOS
brew services list | grep mysql

# Linux
systemctl status mysql
```

2. 检查连接参数：
```bash
mysql -u student -pstudent123 -h localhost student_grade
```

3. 检查环境变量：
```bash
echo $DATABASE_URL
```

### Q3: 登录时提示密码错误

确保执行了 `python init_db.py` 初始化用户密码。SQL 脚本中的密码是明文，需要通过 Python 脚本生成正确的哈希值。

### Q4: 端口被占用

```bash
# 查看端口占用
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# 使用其他端口
python run.py --port 8000
```

### Q5: 如何重置数据库

```bash
# 删除并重建数据库
mysql -u root -p -e "DROP DATABASE IF EXISTS student_grade; CREATE DATABASE student_grade DEFAULT CHARACTER SET utf8mb4;"

# 重新初始化
mysql -u student -pstudent123 student_grade < sql/01_schema.sql
mysql -u student -pstudent123 student_grade < sql/02_init_data.sql
python init_db.py
```

### Q6: 如何查看 API 日志

```bash
# 调试模式会显示详细日志
python run.py --debug
```

---

## 项目文件说明

```
backend/
├── app/
│   ├── __init__.py        # Flask 应用工厂，配置初始化
│   ├── models.py          # SQLAlchemy 数据库模型
│   ├── logger.py          # 日志配置模块
│   ├── validators.py      # 输入校验模块
│   └── routes/            # API 路由模块
│       ├── __init__.py
│       ├── auth.py        # 认证接口（登录、用户管理）
│       ├── students.py    # 学生管理接口
│       ├── courses.py     # 课程管理接口
│       ├── grades.py      # 成绩管理接口
│       └── statistics.py  # 统计分析接口
├── tests/                 # 测试代码
│   ├── conftest.py        # 测试配置
│   ├── test_auth.py       # 认证测试
│   ├── test_students.py   # 学生测试
│   ├── test_courses.py    # 课程测试
│   ├── test_grades.py     # 成绩测试
│   └── test_validators.py # 校验器测试
├── logs/                  # 日志文件目录
├── sql/
│   ├── 01_schema.sql      # 数据库表结构定义
│   └── 02_init_data.sql   # 测试数据
├── run.py                 # 本地开发启动脚本
├── init_db.py             # 数据库用户初始化脚本
├── requirements.txt       # Python 依赖列表
├── .env.example           # 环境变量模板
├── Dockerfile             # Docker 镜像配置
├── start.sh               # Docker 启动脚本
└── DEVELOPMENT.md         # 本文档
```
