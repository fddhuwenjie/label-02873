"""
测试配置
"""
import pytest
from app import create_app, db
from app.models import User, Student, Course, Grade


@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'JWT_SECRET_KEY': 'test-secret'
    })
    
    with app.app_context():
        db.create_all()
        # 创建测试用户
        admin = User(username='admin', role='admin', real_name='管理员')
        admin.set_password('admin123')
        teacher = User(username='teacher', role='teacher', real_name='教师')
        teacher.set_password('teacher123')
        db.session.add_all([admin, teacher])
        db.session.commit()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """测试客户端"""
    return app.test_client()


@pytest.fixture
def admin_token(client):
    """获取管理员 token"""
    response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    return response.get_json()['data']['token']


@pytest.fixture
def teacher_token(client):
    """获取教师 token"""
    response = client.post('/api/auth/login', json={
        'username': 'teacher',
        'password': 'teacher123'
    })
    return response.get_json()['data']['token']


@pytest.fixture
def sample_student(app):
    """创建测试学生"""
    with app.app_context():
        student = Student(
            student_no='TEST001',
            name='测试学生',
            gender='男',
            class_name='测试班级',
            status='在读'
        )
        db.session.add(student)
        db.session.commit()
        return student.id


@pytest.fixture
def sample_course(app):
    """创建测试课程"""
    with app.app_context():
        course = Course(
            course_no='TEST101',
            name='测试课程',
            credit=3,
            course_type='必修'
        )
        db.session.add(course)
        db.session.commit()
        return course.id
