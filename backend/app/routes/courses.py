"""
课程管理路由
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt
from app import db
from app.models import Course
from app.validators import validate_course_data, ValidationError

bp = Blueprint('courses', __name__, url_prefix='/api/courses')


@bp.route('', methods=['GET'])
@jwt_required()
def get_courses():
    """获取课程列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    keyword = request.args.get('keyword', '')
    course_type = request.args.get('course_type', '')
    
    query = Course.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Course.name.like(f'%{keyword}%'),
                Course.course_no.like(f'%{keyword}%')
            )
        )
    if course_type:
        query = query.filter_by(course_type=course_type)
    
    pagination = query.order_by(Course.course_no).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'code': 200,
        'data': {
            'items': [c.to_dict() for c in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page
        }
    })


@bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_courses():
    """获取所有课程（用于下拉选择）"""
    courses = Course.query.order_by(Course.course_no).all()
    return jsonify({
        'code': 200,
        'data': [c.to_dict() for c in courses]
    })


@bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_course(id):
    """获取课程详情"""
    course = Course.query.get(id)
    if not course:
        return jsonify({'code': 404, 'message': '课程不存在'}), 404
    
    return jsonify({
        'code': 200,
        'data': course.to_dict()
    })


@bp.route('', methods=['POST'])
@jwt_required()
def create_course():
    """创建课程"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    data = request.get_json() or {}
    
    try:
        data = validate_course_data(data)
    except ValidationError as e:
        return jsonify({'code': 400, 'message': e.message, 'field': e.field}), 400
    
    if Course.query.filter_by(course_no=data.get('course_no')).first():
        return jsonify({'code': 400, 'message': '课程编号已存在'}), 400
    
    course = Course(
        course_no=data.get('course_no'),
        name=data.get('name'),
        credit=data.get('credit', 0),
        hours=data.get('hours', 0),
        course_type=data.get('course_type', '必修'),
        department=data.get('department'),
        description=data.get('description'),
        teacher_id=data.get('teacher_id')
    )
    
    db.session.add(course)
    db.session.commit()
    current_app.logger.info(f'创建课程: {course.course_no} - {course.name}')
    
    return jsonify({
        'code': 200,
        'message': '课程创建成功',
        'data': course.to_dict()
    })


@bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_course(id):
    """更新课程信息"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    course = Course.query.get(id)
    if not course:
        return jsonify({'code': 404, 'message': '课程不存在'}), 404
    
    data = request.get_json() or {}
    
    try:
        data = validate_course_data(data, is_update=True)
    except ValidationError as e:
        return jsonify({'code': 400, 'message': e.message, 'field': e.field}), 400
    
    # 检查课程编号是否重复
    if data.get('course_no') and data.get('course_no') != course.course_no:
        if Course.query.filter_by(course_no=data.get('course_no')).first():
            return jsonify({'code': 400, 'message': '课程编号已存在'}), 400
    
    for field in ['course_no', 'name', 'credit', 'hours', 'course_type', 
                  'department', 'description', 'teacher_id']:
        if field in data:
            setattr(course, field, data[field])
    
    db.session.commit()
    current_app.logger.info(f'更新课程: {course.course_no}')
    
    return jsonify({
        'code': 200,
        'message': '课程信息更新成功',
        'data': course.to_dict()
    })


@bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_course(id):
    """删除课程"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    course = Course.query.get(id)
    if not course:
        return jsonify({'code': 404, 'message': '课程不存在'}), 404
    
    db.session.delete(course)
    db.session.commit()
    
    return jsonify({
        'code': 200,
        'message': '课程删除成功'
    })
