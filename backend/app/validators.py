"""
输入校验模块
"""
import re
from functools import wraps
from flask import request, jsonify


class ValidationError(Exception):
    """校验错误"""
    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(message)


def validate_required(data, fields):
    """校验必填字段"""
    missing = [f for f in fields if not data.get(f)]
    if missing:
        raise ValidationError(f'缺少必填字段: {", ".join(missing)}')


def validate_length(value, field_name, min_len=None, max_len=None):
    """校验字符串长度"""
    if value is None:
        return
    if min_len and len(value) < min_len:
        raise ValidationError(f'{field_name}长度不能少于{min_len}个字符', field_name)
    if max_len and len(value) > max_len:
        raise ValidationError(f'{field_name}长度不能超过{max_len}个字符', field_name)


def validate_phone(phone):
    """校验手机号"""
    if phone and not re.match(r'^1[3-9]\d{9}$', phone):
        raise ValidationError('手机号格式不正确', 'phone')


def validate_email(email):
    """校验邮箱"""
    if email and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
        raise ValidationError('邮箱格式不正确', 'email')


def validate_score(score):
    """校验成绩"""
    if score is not None:
        try:
            score = float(score)
            if score < 0 or score > 100:
                raise ValidationError('成绩必须在0-100之间', 'score')
        except (TypeError, ValueError):
            raise ValidationError('成绩必须是数字', 'score')


def validate_enum(value, field_name, allowed_values):
    """校验枚举值"""
    if value and value not in allowed_values:
        raise ValidationError(
            f'{field_name}必须是以下值之一: {", ".join(allowed_values)}',
            field_name
        )


def validate_date(date_str, field_name):
    """校验日期格式"""
    if not date_str:
        return None
    # 处理 ISO 格式
    if isinstance(date_str, str) and len(date_str) > 10:
        date_str = date_str[:10]
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', str(date_str)):
        raise ValidationError(f'{field_name}格式不正确，应为YYYY-MM-DD', field_name)
    return date_str


def validate_student_data(data, is_update=False):
    """校验学生数据"""
    if not is_update:
        validate_required(data, ['student_no', 'name', 'class_name'])
    
    if data.get('student_no'):
        validate_length(data['student_no'], '学号', 4, 20)
    if data.get('name'):
        validate_length(data['name'], '姓名', 2, 50)
    if data.get('phone'):
        validate_phone(data['phone'])
    if data.get('email'):
        validate_email(data['email'])
    if data.get('gender'):
        validate_enum(data['gender'], '性别', ['男', '女'])
    if data.get('status'):
        validate_enum(data['status'], '状态', ['在读', '休学', '毕业', '退学'])
    
    # 处理日期
    data['birth_date'] = validate_date(data.get('birth_date'), '出生日期')
    data['enrollment_date'] = validate_date(data.get('enrollment_date'), '入学日期')
    
    return data


def validate_course_data(data, is_update=False):
    """校验课程数据"""
    if not is_update:
        validate_required(data, ['course_no', 'name'])
    
    if data.get('course_no'):
        validate_length(data['course_no'], '课程编号', 2, 20)
    if data.get('name'):
        validate_length(data['name'], '课程名称', 2, 100)
    if data.get('course_type'):
        validate_enum(data['course_type'], '课程类型', ['必修', '选修', '公共'])
    if data.get('credit'):
        try:
            credit = float(data['credit'])
            if credit < 0 or credit > 20:
                raise ValidationError('学分必须在0-20之间', 'credit')
        except (TypeError, ValueError):
            raise ValidationError('学分必须是数字', 'credit')
    
    return data


def validate_grade_data(data, is_update=False):
    """校验成绩数据"""
    if not is_update:
        validate_required(data, ['student_id', 'course_id'])
    
    if data.get('score') is not None:
        validate_score(data['score'])
    if data.get('exam_type'):
        validate_enum(data['exam_type'], '考试类型', ['期末', '期中', '平时', '补考'])
    if data.get('semester'):
        validate_length(data['semester'], '学期', 5, 20)
    
    return data


def validate_login_data(data):
    """校验登录数据"""
    validate_required(data, ['username', 'password'])
    validate_length(data['username'], '用户名', 2, 50)
    validate_length(data['password'], '密码', 4, 100)
    return data
