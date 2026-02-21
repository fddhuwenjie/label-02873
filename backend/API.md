# 学生成绩管理系统 - API 文档

## 基础信息

- Base URL: `http://localhost:5001/api`
- 认证方式: JWT Bearer Token
- Content-Type: `application/json`

## 认证说明

除登录接口外，所有 API 都需要在请求头中携带 JWT Token：

```
Authorization: Bearer <token>
```

Token 通过登录接口获取，有效期 24 小时。

---

## 响应格式

### 成功响应

```json
{
  "code": 200,
  "message": "操作成功",
  "data": { ... }
}
```

### 分页响应

```json
{
  "code": 200,
  "data": {
    "items": [...],
    "total": 100,
    "page": 1,
    "per_page": 10
  }
}
```

### 错误响应

```json
{
  "code": 400,
  "message": "错误描述"
}
```

### HTTP 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证或 Token 无效 |
| 403 | 权限不足 |
| 404 | 资源不存在 |

---

## 1. 认证接口 `/api/auth`

### 1.1 用户登录

**POST** `/api/auth/login`

**权限**: 公开

**请求体**:
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "role": "admin",
      "real_name": "系统管理员",
      "email": "admin@school.edu",
      "created_at": "2024-01-01T00:00:00"
    }
  }
}
```

**curl 示例**:
```bash
curl -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 1.2 获取当前用户信息

**GET** `/api/auth/profile`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "real_name": "系统管理员",
    "email": "admin@school.edu",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### 1.3 修改密码

**PUT** `/api/auth/password`

**权限**: 登录用户

**请求体**:
```json
{
  "old_password": "admin123",
  "new_password": "newpassword123"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "密码修改成功"
}
```

### 1.4 获取用户列表

**GET** `/api/auth/users`

**权限**: 管理员

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| per_page | int | 否 | 每页数量，默认 10 |
| role | string | 否 | 角色筛选（admin/teacher/student） |

**响应**:
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1,
        "username": "admin",
        "role": "admin",
        "real_name": "系统管理员",
        "email": "admin@school.edu",
        "created_at": "2024-01-01T00:00:00"
      }
    ],
    "total": 4,
    "page": 1,
    "per_page": 10
  }
}
```

### 1.5 创建用户

**POST** `/api/auth/users`

**权限**: 管理员

**请求体**:
```json
{
  "username": "newuser",
  "password": "password123",
  "role": "teacher",
  "real_name": "新用户",
  "email": "newuser@school.edu"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "用户创建成功",
  "data": {
    "id": 5,
    "username": "newuser",
    "role": "teacher",
    "real_name": "新用户",
    "email": "newuser@school.edu",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

---

## 2. 学生管理 `/api/students`

### 2.1 获取学生列表

**GET** `/api/students`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| per_page | int | 否 | 每页数量，默认 10 |
| keyword | string | 否 | 搜索关键词（姓名/学号） |
| class_name | string | 否 | 班级筛选 |
| status | string | 否 | 状态筛选（在读/休学/毕业/退学） |

**响应**:
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1,
        "student_no": "2021001",
        "name": "张三",
        "gender": "男",
        "birth_date": "2003-05-15",
        "class_name": "计算机2101班",
        "major": "计算机科学与技术",
        "phone": "13800138001",
        "email": "zhangsan@student.edu",
        "address": null,
        "enrollment_date": "2021-09-01",
        "status": "在读",
        "created_at": "2024-01-01T00:00:00"
      }
    ],
    "total": 10,
    "page": 1,
    "per_page": 10
  }
}
```

**curl 示例**:
```bash
curl -X GET "http://localhost:5001/api/students?page=1&per_page=10&keyword=张" \
  -H "Authorization: Bearer <token>"
```

### 2.2 获取学生详情

**GET** `/api/students/<id>`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "student_no": "2021001",
    "name": "张三",
    "gender": "男",
    "birth_date": "2003-05-15",
    "class_name": "计算机2101班",
    "major": "计算机科学与技术",
    "phone": "13800138001",
    "email": "zhangsan@student.edu",
    "address": null,
    "enrollment_date": "2021-09-01",
    "status": "在读",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### 2.3 创建学生

**POST** `/api/students`

**权限**: 管理员/教师

**请求体**:
```json
{
  "student_no": "2024001",
  "name": "新同学",
  "gender": "男",
  "birth_date": "2005-01-15",
  "class_name": "计算机2401班",
  "major": "计算机科学与技术",
  "phone": "13900139001",
  "email": "newstudent@student.edu",
  "address": "北京市海淀区",
  "enrollment_date": "2024-09-01",
  "status": "在读"
}
```

**必填字段**: student_no, name

**响应**:
```json
{
  "code": 200,
  "message": "学生创建成功",
  "data": { ... }
}
```

### 2.4 更新学生信息

**PUT** `/api/students/<id>`

**权限**: 管理员/教师

**请求体**: 同创建，所有字段可选

**响应**:
```json
{
  "code": 200,
  "message": "学生信息更新成功",
  "data": { ... }
}
```

### 2.5 删除学生

**DELETE** `/api/students/<id>`

**权限**: 管理员

**响应**:
```json
{
  "code": 200,
  "message": "学生删除成功"
}
```

### 2.6 获取班级列表

**GET** `/api/students/classes`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": ["计算机2101班", "计算机2102班", "软件2101班", "软件2102班"]
}
```

---

## 3. 课程管理 `/api/courses`

### 3.1 获取课程列表（分页）

**GET** `/api/courses`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| per_page | int | 否 | 每页数量，默认 10 |
| keyword | string | 否 | 搜索关键词（课程名/编号） |
| course_type | string | 否 | 课程类型（必修/选修/公共） |

**响应**:
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1,
        "course_no": "CS101",
        "name": "程序设计基础",
        "credit": 4.0,
        "hours": 64,
        "course_type": "必修",
        "department": "计算机学院",
        "description": "C语言程序设计基础课程",
        "teacher_id": 2,
        "teacher_name": "张老师",
        "created_at": "2024-01-01T00:00:00"
      }
    ],
    "total": 10,
    "page": 1,
    "per_page": 10
  }
}
```

### 3.2 获取所有课程（下拉选择用）

**GET** `/api/courses/all`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "course_no": "CS101",
      "name": "程序设计基础",
      "credit": 4.0,
      "hours": 64,
      "course_type": "必修",
      "department": "计算机学院",
      "description": "C语言程序设计基础课程",
      "teacher_id": 2,
      "teacher_name": "张老师",
      "created_at": "2024-01-01T00:00:00"
    }
  ]
}
```

### 3.3 获取课程详情

**GET** `/api/courses/<id>`

**权限**: 登录用户

### 3.4 创建课程

**POST** `/api/courses`

**权限**: 管理员/教师

**请求体**:
```json
{
  "course_no": "CS301",
  "name": "人工智能导论",
  "credit": 3.0,
  "hours": 48,
  "course_type": "选修",
  "department": "计算机学院",
  "description": "人工智能基础课程",
  "teacher_id": 2
}
```

**必填字段**: course_no, name

### 3.5 更新课程信息

**PUT** `/api/courses/<id>`

**权限**: 管理员/教师

### 3.6 删除课程

**DELETE** `/api/courses/<id>`

**权限**: 管理员

---

## 4. 成绩管理 `/api/grades`

### 4.1 获取成绩列表

**GET** `/api/grades`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| per_page | int | 否 | 每页数量，默认 10 |
| student_id | int | 否 | 学生 ID |
| course_id | int | 否 | 课程 ID |
| semester | string | 否 | 学期 |
| keyword | string | 否 | 搜索关键词 |

**响应**:
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1,
        "student_id": 1,
        "student_no": "2021001",
        "student_name": "张三",
        "course_id": 1,
        "course_no": "CS101",
        "course_name": "程序设计基础",
        "score": 85.0,
        "semester": "2021-2022-1",
        "exam_type": "期末",
        "remark": null,
        "created_at": "2024-01-01T00:00:00"
      }
    ],
    "total": 50,
    "page": 1,
    "per_page": 10
  }
}
```

### 4.2 获取成绩详情

**GET** `/api/grades/<id>`

**权限**: 登录用户

### 4.3 录入成绩

**POST** `/api/grades`

**权限**: 管理员/教师

**请求体**:
```json
{
  "student_id": 1,
  "course_id": 1,
  "score": 85,
  "semester": "2024-2025-1",
  "exam_type": "期末",
  "remark": "表现良好"
}
```

**必填字段**: student_id, course_id

**exam_type 可选值**: 期末、期中、平时、补考

**响应**:
```json
{
  "code": 200,
  "message": "成绩录入成功",
  "data": { ... }
}
```

### 4.4 更新成绩

**PUT** `/api/grades/<id>`

**权限**: 管理员/教师

**请求体**:
```json
{
  "score": 90,
  "remark": "成绩更正"
}
```

### 4.5 删除成绩

**DELETE** `/api/grades/<id>`

**权限**: 管理员

### 4.6 获取学期列表

**GET** `/api/grades/semesters`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": ["2021-2022-1", "2021-2022-2", "2022-2023-1"]
}
```

### 4.7 批量录入成绩

**POST** `/api/grades/batch`

**权限**: 管理员/教师

**请求体**:
```json
{
  "grades": [
    {
      "student_id": 1,
      "course_id": 1,
      "score": 85,
      "semester": "2024-2025-1",
      "exam_type": "期末"
    },
    {
      "student_id": 2,
      "course_id": 1,
      "score": 90,
      "semester": "2024-2025-1",
      "exam_type": "期末"
    }
  ]
}
```

**响应**:
```json
{
  "code": 200,
  "message": "批量录入完成，成功 2 条，失败 0 条",
  "data": {
    "success_count": 2,
    "fail_count": 0,
    "errors": []
  }
}
```

---

## 5. 统计分析 `/api/statistics`

### 5.1 获取总览数据

**GET** `/api/statistics/overview`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": {
    "student_count": 10,
    "course_count": 10,
    "grade_count": 50,
    "avg_score": 79.5
  }
}
```

### 5.2 获取成绩分布

**GET** `/api/statistics/score-distribution`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| course_id | int | 否 | 课程 ID |
| semester | string | 否 | 学期 |

**响应**:
```json
{
  "code": 200,
  "data": {
    "优秀(90-100)": 8,
    "良好(80-89)": 15,
    "中等(70-79)": 12,
    "及格(60-69)": 10,
    "不及格(<60)": 5
  }
}
```

### 5.3 获取班级排名

**GET** `/api/statistics/class-ranking`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| semester | string | 否 | 学期 |

**响应**:
```json
{
  "code": 200,
  "data": [
    {
      "class_name": "计算机2101班",
      "avg_score": 85.5,
      "grade_count": 21
    },
    {
      "class_name": "软件2101班",
      "avg_score": 80.2,
      "grade_count": 15
    }
  ]
}
```

### 5.4 获取学生排名

**GET** `/api/statistics/student-ranking`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| semester | string | 否 | 学期 |
| class_name | string | 否 | 班级 |
| limit | int | 否 | 返回数量，默认 10 |

**响应**:
```json
{
  "code": 200,
  "data": [
    {
      "rank": 1,
      "student_id": 6,
      "student_no": "2021006",
      "name": "孙八",
      "class_name": "计算机2102班",
      "avg_score": 94.2,
      "total_score": 471.0,
      "course_count": 5
    }
  ]
}
```

### 5.5 获取课程统计

**GET** `/api/statistics/course-statistics`

**权限**: 登录用户

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| semester | string | 否 | 学期 |

**响应**:
```json
{
  "code": 200,
  "data": [
    {
      "course_id": 1,
      "course_no": "CS101",
      "course_name": "程序设计基础",
      "avg_score": 81.0,
      "max_score": 95.0,
      "min_score": 58.0,
      "student_count": 10
    }
  ]
}
```

### 5.6 获取学生成绩详情

**GET** `/api/statistics/student-detail/<student_id>`

**权限**: 登录用户

**响应**:
```json
{
  "code": 200,
  "data": {
    "student": {
      "id": 1,
      "student_no": "2021001",
      "name": "张三",
      "class_name": "计算机2101班",
      "major": "计算机科学与技术"
    },
    "semester_grades": {
      "2021-2022-1": [
        {
          "id": 1,
          "course_name": "程序设计基础",
          "score": 85.0,
          "exam_type": "期末"
        }
      ],
      "2021-2022-2": [...]
    },
    "statistics": {
      "total_courses": 7,
      "total_credits": 27.0,
      "avg_score": 83.43,
      "max_score": 90.0,
      "min_score": 75.0
    }
  }
}
```

---

## 6. 健康检查

**GET** `/health`

**权限**: 公开

**响应**:
```json
{
  "status": "healthy"
}
```
