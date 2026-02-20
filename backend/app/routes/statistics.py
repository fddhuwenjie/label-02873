"""
统计分析路由
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app import db
from app.models import Grade, Student, Course

bp = Blueprint('statistics', __name__, url_prefix='/api/statistics')


@bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    """获取总览数据"""
    student_count = Student.query.count()
    course_count = Course.query.count()
    grade_count = Grade.query.count()
    
    # 计算平均分
    avg_score = db.session.query(func.avg(Grade.score)).scalar() or 0
    
    return jsonify({
        'code': 200,
        'data': {
            'student_count': student_count,
            'course_count': course_count,
            'grade_count': grade_count,
            'avg_score': round(avg_score, 2)
        }
    })


@bp.route('/score-distribution', methods=['GET'])
@jwt_required()
def get_score_distribution():
    """获取成绩分布"""
    course_id = request.args.get('course_id', type=int)
    semester = request.args.get('semester', '')
    
    query = Grade.query
    if course_id:
        query = query.filter_by(course_id=course_id)
    if semester:
        query = query.filter_by(semester=semester)
    
    grades = query.all()
    
    # 统计各分数段人数
    distribution = {
        '优秀(90-100)': 0,
        '良好(80-89)': 0,
        '中等(70-79)': 0,
        '及格(60-69)': 0,
        '不及格(<60)': 0
    }
    
    for grade in grades:
        if grade.score is None:
            continue
        if grade.score >= 90:
            distribution['优秀(90-100)'] += 1
        elif grade.score >= 80:
            distribution['良好(80-89)'] += 1
        elif grade.score >= 70:
            distribution['中等(70-79)'] += 1
        elif grade.score >= 60:
            distribution['及格(60-69)'] += 1
        else:
            distribution['不及格(<60)'] += 1
    
    return jsonify({
        'code': 200,
        'data': distribution
    })


@bp.route('/class-ranking', methods=['GET'])
@jwt_required()
def get_class_ranking():
    """获取班级排名"""
    semester = request.args.get('semester', '')
    
    query = db.session.query(
        Student.class_name,
        func.avg(Grade.score).label('avg_score'),
        func.count(Grade.id).label('grade_count')
    ).join(Grade, Student.id == Grade.student_id)
    
    if semester:
        query = query.filter(Grade.semester == semester)
    
    results = query.group_by(Student.class_name).order_by(
        func.avg(Grade.score).desc()
    ).all()
    
    return jsonify({
        'code': 200,
        'data': [
            {
                'class_name': r.class_name,
                'avg_score': round(r.avg_score, 2) if r.avg_score else 0,
                'grade_count': r.grade_count
            }
            for r in results if r.class_name
        ]
    })


@bp.route('/student-ranking', methods=['GET'])
@jwt_required()
def get_student_ranking():
    """获取学生排名"""
    semester = request.args.get('semester', '')
    class_name = request.args.get('class_name', '')
    limit = request.args.get('limit', 10, type=int)
    
    query = db.session.query(
        Student.id,
        Student.student_no,
        Student.name,
        Student.class_name,
        func.avg(Grade.score).label('avg_score'),
        func.sum(Grade.score).label('total_score'),
        func.count(Grade.id).label('course_count')
    ).join(Grade, Student.id == Grade.student_id)
    
    if semester:
        query = query.filter(Grade.semester == semester)
    if class_name:
        query = query.filter(Student.class_name == class_name)
    
    results = query.group_by(Student.id).order_by(
        func.avg(Grade.score).desc()
    ).limit(limit).all()
    
    return jsonify({
        'code': 200,
        'data': [
            {
                'rank': idx + 1,
                'student_id': r.id,
                'student_no': r.student_no,
                'name': r.name,
                'class_name': r.class_name,
                'avg_score': round(r.avg_score, 2) if r.avg_score else 0,
                'total_score': round(r.total_score, 2) if r.total_score else 0,
                'course_count': r.course_count
            }
            for idx, r in enumerate(results)
        ]
    })


@bp.route('/course-statistics', methods=['GET'])
@jwt_required()
def get_course_statistics():
    """获取课程统计"""
    semester = request.args.get('semester', '')
    
    query = db.session.query(
        Course.id,
        Course.course_no,
        Course.name,
        func.avg(Grade.score).label('avg_score'),
        func.max(Grade.score).label('max_score'),
        func.min(Grade.score).label('min_score'),
        func.count(Grade.id).label('student_count')
    ).join(Grade, Course.id == Grade.course_id)
    
    if semester:
        query = query.filter(Grade.semester == semester)
    
    results = query.group_by(Course.id).order_by(
        func.avg(Grade.score).desc()
    ).all()
    
    return jsonify({
        'code': 200,
        'data': [
            {
                'course_id': r.id,
                'course_no': r.course_no,
                'course_name': r.name,
                'avg_score': round(r.avg_score, 2) if r.avg_score else 0,
                'max_score': r.max_score,
                'min_score': r.min_score,
                'student_count': r.student_count
            }
            for r in results
        ]
    })


@bp.route('/student-detail/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student_detail(student_id):
    """获取学生成绩详情"""
    student = Student.query.get(student_id)
    if not student:
        return jsonify({'code': 404, 'message': '学生不存在'}), 404
    
    grades = Grade.query.filter_by(student_id=student_id).all()
    
    # 按学期分组
    semester_grades = {}
    for grade in grades:
        semester = grade.semester or '未知学期'
        if semester not in semester_grades:
            semester_grades[semester] = []
        semester_grades[semester].append(grade.to_dict())
    
    # 计算总体统计
    scores = [g.score for g in grades if g.score is not None]
    total_credits = sum(g.course.credit for g in grades if g.course)
    
    return jsonify({
        'code': 200,
        'data': {
            'student': student.to_dict(),
            'semester_grades': semester_grades,
            'statistics': {
                'total_courses': len(grades),
                'total_credits': total_credits,
                'avg_score': round(sum(scores) / len(scores), 2) if scores else 0,
                'max_score': max(scores) if scores else 0,
                'min_score': min(scores) if scores else 0
            }
        }
    })
