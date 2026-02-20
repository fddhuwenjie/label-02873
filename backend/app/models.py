"""
数据库模型定义
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'teacher', 'student'), default='student')
    real_name = db.Column(db.String(50))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'real_name': self.real_name,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Student(db.Model):
    """学生模型"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    student_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), default='男')
    birth_date = db.Column(db.Date)
    class_name = db.Column(db.String(50))
    major = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.String(200))
    enrollment_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='在读')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    grades = db.relationship('Grade', backref='student', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_no': self.student_no,
            'name': self.name,
            'gender': self.gender,
            'birth_date': self.birth_date.isoformat() if self.birth_date else None,
            'class_name': self.class_name,
            'major': self.major,
            'phone': self.phone,
            'email': self.email,
            'address': self.address,
            'enrollment_date': self.enrollment_date.isoformat() if self.enrollment_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Course(db.Model):
    """课程模型"""
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    course_no = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    credit = db.Column(db.Float, default=0)
    hours = db.Column(db.Integer, default=0)
    course_type = db.Column(db.String(20), default='必修')
    department = db.Column(db.String(100))
    description = db.Column(db.Text)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    grades = db.relationship('Grade', backref='course', lazy='dynamic')
    teacher = db.relationship('User', backref='courses')
    
    def to_dict(self):
        return {
            'id': self.id,
            'course_no': self.course_no,
            'name': self.name,
            'credit': self.credit,
            'hours': self.hours,
            'course_type': self.course_type,
            'department': self.department,
            'description': self.description,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.real_name if self.teacher else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Grade(db.Model):
    """成绩模型"""
    __tablename__ = 'grades'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    score = db.Column(db.Float)
    semester = db.Column(db.String(20))
    exam_type = db.Column(db.String(20), default='期末')
    remark = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', 'semester', 'exam_type', name='unique_grade'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'student_no': self.student.student_no if self.student else None,
            'student_name': self.student.name if self.student else None,
            'course_id': self.course_id,
            'course_no': self.course.course_no if self.course else None,
            'course_name': self.course.name if self.course else None,
            'score': self.score,
            'semester': self.semester,
            'exam_type': self.exam_type,
            'remark': self.remark,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
