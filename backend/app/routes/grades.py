"""
成绩管理路由
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt
from app import db
from app.models import Grade, Student, Course
from app.validators import validate_grade_data, ValidationError

bp = Blueprint('grades', __name__, url_prefix='/api/grades')


@bp.route('', methods=['GET'])
@jwt_required()
def get_grades():
    """获取成绩列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    student_id = request.args.get('student_id', type=int)
    course_id = request.args.get('course_id', type=int)
    semester = request.args.get('semester', '')
    keyword = request.args.get('keyword', '')
    
    query = Grade.query.join(Student).join(Course)
    
    if student_id:
        query = query.filter(Grade.student_id == student_id)
    if course_id:
        query = query.filter(Grade.course_id == course_id)
    if semester:
        query = query.filter(Grade.semester == semester)
    if keyword:
        query = query.filter(
            db.or_(
                Student.name.like(f'%{keyword}%'),
                Student.student_no.like(f'%{keyword}%'),
                Course.name.like(f'%{keyword}%')
            )
        )
    
    pagination = query.order_by(Grade.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'code': 200,
        'data': {
            'items': [g.to_dict() for g in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page
        }
    })


@bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_grade(id):
    """获取成绩详情"""
    grade = Grade.query.get(id)
    if not grade:
        return jsonify({'code': 404, 'message': '成绩记录不存在'}), 404
    
    return jsonify({
        'code': 200,
        'data': grade.to_dict()
    })


@bp.route('', methods=['POST'])
@jwt_required()
def create_grade():
    """录入成绩"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    data = request.get_json() or {}
    
    try:
        data = validate_grade_data(data)
    except ValidationError as e:
        return jsonify({'code': 400, 'message': e.message, 'field': e.field}), 400
    
    # 验证学生和课程是否存在
    student = Student.query.get(data.get('student_id'))
    if not student:
        return jsonify({'code': 400, 'message': '学生不存在'}), 400
    
    course = Course.query.get(data.get('course_id'))
    if not course:
        return jsonify({'code': 400, 'message': '课程不存在'}), 400
    
    # 检查是否已存在相同记录
    existing = Grade.query.filter_by(
        student_id=data.get('student_id'),
        course_id=data.get('course_id'),
        semester=data.get('semester'),
        exam_type=data.get('exam_type', '期末')
    ).first()
    
    if existing:
        return jsonify({'code': 400, 'message': '该学生该课程该学期的成绩已存在'}), 400
    
    grade = Grade(
        student_id=data.get('student_id'),
        course_id=data.get('course_id'),
        score=data.get('score'),
        semester=data.get('semester'),
        exam_type=data.get('exam_type', '期末'),
        remark=data.get('remark')
    )
    
    db.session.add(grade)
    db.session.commit()
    current_app.logger.info(f'录入成绩: 学生{student.name} - 课程{course.name} - {grade.score}分')
    
    return jsonify({
        'code': 200,
        'message': '成绩录入成功',
        'data': grade.to_dict()
    })


@bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_grade(id):
    """更新成绩"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    grade = Grade.query.get(id)
    if not grade:
        return jsonify({'code': 404, 'message': '成绩记录不存在'}), 404
    
    data = request.get_json()
    
    for field in ['score', 'semester', 'exam_type', 'remark']:
        if field in data:
            setattr(grade, field, data[field])
    
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '成绩更新成功',
        'data': grade.to_dict()
    })


@bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_grade(id):
    """删除成绩"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    grade = Grade.query.get(id)
    if not grade:
        return jsonify({'code': 404, 'message': '成绩记录不存在'}), 404
    
    db.session.delete(grade)
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '成绩删除成功'
    })


@bp.route('/semesters', methods=['GET'])
@jwt_required()
def get_semesters():
    """获取学期列表"""
    semesters = db.session.query(Grade.semester).distinct().all()
    return jsonify({
        'code': 200,
        'data': [s[0] for s in semesters if s[0]]
    })


@bp.route('/batch', methods=['POST'])
@jwt_required()
def batch_create_grades():
    """批量录入成绩"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    data = request.get_json()
    grades_data = data.get('grades', [])
    
    success_count = 0
    fail_count = 0
    errors = []
    
    for item in grades_data:
        try:
            # 检查是否已存在
            existing = Grade.query.filter_by(
                student_id=item.get('student_id'),
                course_id=item.get('course_id'),
                semester=item.get('semester'),
                exam_type=item.get('exam_type', '期末')
            ).first()
            
            if existing:
                existing.score = item.get('score')
                existing.remark = item.get('remark')
            else:
                grade = Grade(
                    student_id=item.get('student_id'),
                    course_id=item.get('course_id'),
                    score=item.get('score'),
                    semester=item.get('semester'),
                    exam_type=item.get('exam_type', '期末'),
                    remark=item.get('remark')
                )
                db.session.add(grade)
            
            success_count += 1
        except Exception as e:
            fail_count += 1
            errors.append(str(e))
    
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': f'批量录入完成，成功 {success_count} 条，失败 {fail_count} 条',
        'data': {
            'success_count': success_count,
            'fail_count': fail_count,
            'errors': errors
        }
    })
