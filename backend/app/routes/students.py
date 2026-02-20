"""
学生管理路由
"""
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt
from app import db
from app.models import Student
from app.validators import validate_student_data, ValidationError

bp = Blueprint('students', __name__, url_prefix='/api/students')


@bp.route('', methods=['GET'])
@jwt_required()
def get_students():
    """获取学生列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    keyword = request.args.get('keyword', '')
    class_name = request.args.get('class_name', '')
    status = request.args.get('status', '')
    
    query = Student.query
    
    if keyword:
        query = query.filter(
            db.or_(
                Student.name.like(f'%{keyword}%'),
                Student.student_no.like(f'%{keyword}%')
            )
        )
    if class_name:
        query = query.filter_by(class_name=class_name)
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(Student.student_no).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'code': 200,
        'data': {
            'items': [s.to_dict() for s in pagination.items],
            'total': pagination.total,
            'page': page,
            'per_page': per_page
        }
    })


@bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_student(id):
    """获取学生详情"""
    student = Student.query.get(id)
    if not student:
        return jsonify({'code': 404, 'message': '学生不存在'}), 404
    
    return jsonify({
        'code': 200,
        'data': student.to_dict()
    })


@bp.route('', methods=['POST'])
@jwt_required()
def create_student():
    """创建学生"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    data = request.get_json() or {}
    
    try:
        data = validate_student_data(data)
    except ValidationError as e:
        return jsonify({'code': 400, 'message': e.message, 'field': e.field}), 400
    
    if Student.query.filter_by(student_no=data.get('student_no')).first():
        return jsonify({'code': 400, 'message': '学号已存在'}), 400
    
    student = Student(
        student_no=data.get('student_no'),
        name=data.get('name'),
        gender=data.get('gender', '男'),
        birth_date=data.get('birth_date'),
        class_name=data.get('class_name'),
        major=data.get('major'),
        phone=data.get('phone'),
        email=data.get('email'),
        address=data.get('address'),
        enrollment_date=data.get('enrollment_date'),
        status=data.get('status', '在读')
    )
    
    db.session.add(student)
    db.session.commit()
    current_app.logger.info(f'创建学生: {student.student_no} - {student.name}')
    
    return jsonify({
        'code': 200,
        'message': '学生创建成功',
        'data': student.to_dict()
    })


@bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_student(id):
    """更新学生信息"""
    claims = get_jwt()
    if claims.get('role') not in ['admin', 'teacher']:
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    student = Student.query.get(id)
    if not student:
        return jsonify({'code': 404, 'message': '学生不存在'}), 404
    
    data = request.get_json() or {}
    
    try:
        data = validate_student_data(data, is_update=True)
    except ValidationError as e:
        return jsonify({'code': 400, 'message': e.message, 'field': e.field}), 400
    
    # 检查学号是否重复
    if data.get('student_no') and data.get('student_no') != student.student_no:
        if Student.query.filter_by(student_no=data.get('student_no')).first():
            return jsonify({'code': 400, 'message': '学号已存在'}), 400
    
    for field in ['student_no', 'name', 'gender', 'birth_date', 'class_name', 
                  'major', 'phone', 'email', 'address', 'enrollment_date', 'status']:
        if field in data:
            setattr(student, field, data[field] if data[field] != '' else None)
    
    db.session.commit()
    current_app.logger.info(f'更新学生: {student.student_no}')
    
    return jsonify({
        'code': 200,
        'message': '学生信息更新成功',
        'data': student.to_dict()
    })


@bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_student(id):
    """删除学生"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'}), 403
    
    student = Student.query.get(id)
    if not student:
        return jsonify({'code': 404, 'message': '学生不存在'}), 404
    
    student_no = student.student_no
    db.session.delete(student)
    db.session.commit()
    current_app.logger.info(f'删除学生: {student_no}')
    
    return jsonify({
        'code': 200,
        'message': '学生删除成功'
    })


@bp.route('/classes', methods=['GET'])
@jwt_required()
def get_classes():
    """获取班级列表"""
    classes = db.session.query(Student.class_name).distinct().all()
    return jsonify({
        'code': 200,
        'data': [c[0] for c in classes if c[0]]
    })
