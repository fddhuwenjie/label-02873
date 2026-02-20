"""
校验模块测试
"""
import pytest
from app.validators import (
    ValidationError,
    validate_required,
    validate_phone,
    validate_email,
    validate_score,
    validate_enum,
    validate_date,
    validate_student_data,
    validate_course_data,
    validate_grade_data
)


class TestValidators:
    """校验器测试"""
    
    def test_validate_required(self):
        """测试必填字段校验"""
        data = {'name': '张三', 'age': 20}
        validate_required(data, ['name', 'age'])  # 应该通过
        
        with pytest.raises(ValidationError) as exc:
            validate_required(data, ['name', 'email'])
        assert '缺少必填字段' in str(exc.value)
    
    def test_validate_phone_valid(self):
        """测试有效手机号"""
        validate_phone('13800138000')
        validate_phone('15912345678')
        validate_phone(None)  # None 应该通过
    
    def test_validate_phone_invalid(self):
        """测试无效手机号"""
        with pytest.raises(ValidationError):
            validate_phone('12345')
        with pytest.raises(ValidationError):
            validate_phone('2380013800')
    
    def test_validate_email_valid(self):
        """测试有效邮箱"""
        validate_email('test@example.com')
        validate_email('user.name@domain.cn')
        validate_email(None)
    
    def test_validate_email_invalid(self):
        """测试无效邮箱"""
        with pytest.raises(ValidationError):
            validate_email('invalid-email')
        with pytest.raises(ValidationError):
            validate_email('test@')
    
    def test_validate_score_valid(self):
        """测试有效成绩"""
        validate_score(0)
        validate_score(100)
        validate_score(85.5)
        validate_score(None)
    
    def test_validate_score_invalid(self):
        """测试无效成绩"""
        with pytest.raises(ValidationError):
            validate_score(-1)
        with pytest.raises(ValidationError):
            validate_score(101)
        with pytest.raises(ValidationError):
            validate_score('abc')
    
    def test_validate_enum(self):
        """测试枚举值校验"""
        validate_enum('男', '性别', ['男', '女'])
        validate_enum(None, '性别', ['男', '女'])
        
        with pytest.raises(ValidationError):
            validate_enum('其他', '性别', ['男', '女'])
    
    def test_validate_date_valid(self):
        """测试有效日期"""
        assert validate_date('2024-01-15', '日期') == '2024-01-15'
        assert validate_date('2024-01-15T10:30:00', '日期') == '2024-01-15'
        assert validate_date(None, '日期') is None
    
    def test_validate_date_invalid(self):
        """测试无效日期"""
        with pytest.raises(ValidationError):
            validate_date('2024/01/15', '日期')
        with pytest.raises(ValidationError):
            validate_date('invalid', '日期')
    
    def test_validate_student_data(self):
        """测试学生数据校验"""
        data = {
            'student_no': 'S001',
            'name': '张三',
            'class_name': '计算机2401',
            'phone': '13800138000',
            'email': 'test@example.com',
            'gender': '男'
        }
        result = validate_student_data(data)
        assert result['student_no'] == 'S001'
    
    def test_validate_student_data_missing_required(self):
        """测试学生数据-缺少必填"""
        with pytest.raises(ValidationError):
            validate_student_data({'name': '张三'})
    
    def test_validate_course_data(self):
        """测试课程数据校验"""
        data = {
            'course_no': 'CS101',
            'name': '计算机基础',
            'course_type': '必修',
            'credit': 3
        }
        result = validate_course_data(data)
        assert result['course_no'] == 'CS101'
    
    def test_validate_grade_data(self):
        """测试成绩数据校验"""
        data = {
            'student_id': 1,
            'course_id': 1,
            'score': 85,
            'exam_type': '期末'
        }
        result = validate_grade_data(data)
        assert result['score'] == 85
    
    def test_validate_grade_data_invalid_score(self):
        """测试成绩数据-无效分数"""
        with pytest.raises(ValidationError):
            validate_grade_data({
                'student_id': 1,
                'course_id': 1,
                'score': 150
            })
