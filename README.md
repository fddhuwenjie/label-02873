# 学生成绩管理系统

基于 Python Flask 的学生成绩管理系统，提供完整的后端 API 服务。

## 功能特性

- 用户认证（JWT Token）
- 学生信息管理（增删改查）
- 课程信息管理
- 成绩录入与查询
- 统计分析（成绩分布、班级排名、学生排名等）
- 批量成绩导入
- 完善的日志系统
- 输入校验与异常处理

## 快速开始

### 环境要求

- Python 3.9+
- MySQL 8.0+ 或 MariaDB 10.5+

### 安装步骤

```bash
# 1. 进入后端目录
cd backend

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置数据库（见下方数据库配置）

# 5. 初始化数据库
mysql -u student -pstudent123 student_grade < sql/01_schema.sql
mysql -u student -pstudent123 student_grade < sql/02_init_data.sql
python init_db.py

# 6. 启动服务
python run.py
```

服务启动后访问：http://localhost:5001

### 数据库配置

#### 方式 A：本地 MySQL

```sql
-- 登录 MySQL 后执行
CREATE DATABASE student_grade DEFAULT CHARACTER SET utf8mb4;
CREATE USER 'student'@'localhost' IDENTIFIED BY 'student123';
GRANT ALL PRIVILEGES ON student_grade.* TO 'student'@'localhost';
FLUSH PRIVILEGES;
```

#### 方式 B：Docker MySQL

```bash
docker run -d --name student-mysql \
  -e MYSQL_ROOT_PASSWORD=root123456 \
  -e MYSQL_DATABASE=student_grade \
  -e MYSQL_USER=student \
  -e MYSQL_PASSWORD=student123 \
  -p 3306:3306 mysql:8.0
```

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接 | mysql+pymysql://student:student123@localhost:3306/student_grade |
| SECRET_KEY | Flask 密钥 | dev-secret-key |
| JWT_SECRET_KEY | JWT 密钥 | jwt-secret-key |

可通过 `.env` 文件或环境变量设置：

```bash
export DATABASE_URL="mysql+pymysql://user:pass@host:3306/dbname"
```

## 测试账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 教师 | teacher | teacher123 |
| 学生 | student | student123 |

## API 快速测试

```bash
# 登录
curl -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 获取学生列表（需要 token）
curl -X GET http://localhost:5001/api/students \
  -H "Authorization: Bearer <token>"

# 健康检查
curl http://localhost:5001/health
```

## 文档

- [Python 开发说明](backend/DEVELOPMENT.md) - 详细的本地环境搭建指南
- [API 文档](backend/API.md) - 完整的 API 接口文档

## 项目结构

```
├── backend/                    # Python 后端
│   ├── app/
│   │   ├── __init__.py        # Flask 应用工厂
│   │   ├── models.py          # 数据库模型
│   │   ├── logger.py          # 日志配置
│   │   ├── validators.py      # 输入校验
│   │   └── routes/            # API 路由
│   ├── sql/                   # SQL 脚本
│   │   ├── 01_schema.sql      # 表结构
│   │   └── 02_init_data.sql   # 测试数据
│   ├── tests/                 # 测试代码
│   ├── logs/                  # 日志文件
│   ├── run.py                 # 启动脚本
│   ├── init_db.py             # 数据库初始化
│   ├── requirements.txt       # Python 依赖
│   ├── DEVELOPMENT.md         # 开发说明
│   └── API.md                 # API 文档
├── docker-compose.yml         # Docker 部署配置
└── README.md
```

## Docker 部署

```bash
# 一键部署
docker-compose up --build -d

# 查看日志
docker-compose logs -f backend
```

部署成功后访问地址：
- 前端界面：http://localhost:8081
- 后端 API：http://localhost:5001
- 健康检查：http://localhost:5001/health

## 运行测试

```bash
cd backend
python -m pytest tests/ -v
```

## 技术栈

- Python 3.11
- Flask 3.0
- Flask-SQLAlchemy
- Flask-JWT-Extended
- PyMySQL
- MySQL 8.0

## 常见问题

**Q: 页面一直 loading 或无法加载？**

Docker 部署时，前端通过 nginx 代理 `/api` 到后端，无需跨域。请确保三个容器（mysql、backend、frontend）均正常运行：`docker ps`。若修改了前端代码，需重新构建：`docker-compose up --build -d`。

**Q: 登录提示密码错误？**

确保执行了 `python init_db.py` 初始化用户密码。

**Q: 数据库连接失败？**

检查 MySQL 服务是否启动，连接参数是否正确。

**Q: 如何重置数据库？**

```bash
mysql -u root -p -e "DROP DATABASE student_grade; CREATE DATABASE student_grade;"
mysql -u student -pstudent123 student_grade < sql/01_schema.sql
mysql -u student -pstudent123 student_grade < sql/02_init_data.sql
python init_db.py
```

更多问题请查看 [开发说明](backend/DEVELOPMENT.md)。
