"""
学生成绩管理系统 - Flask 应用工厂
"""
import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
jwt = JWTManager()


def create_app():
    """创建并配置 Flask 应用"""
    app = Flask(__name__)
    
    # 配置
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'DATABASE_URL', 
        'mysql+pymysql://student:student123@localhost:3306/student_grade'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 86400  # 24小时
    
    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)
    
    # CORS 配置 - 允许所有来源
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        return response
    
    # 处理 OPTIONS 预检请求
    @app.before_request
    def handle_options():
        if request.method == 'OPTIONS':
            response = app.make_default_options_response()
            return response
    
    # 初始化日志
    from app.logger import setup_logger, log_request
    setup_logger(app)
    log_request(app)
    
    # 注册全局异常处理
    register_error_handlers(app)
    
    # 注册蓝图
    from app.routes import auth, students, courses, grades, statistics
    app.register_blueprint(auth.bp)
    app.register_blueprint(students.bp)
    app.register_blueprint(courses.bp)
    app.register_blueprint(grades.bp)
    app.register_blueprint(statistics.bp)
    
    # 健康检查端点
    @app.route('/health')
    def health():
        return {'status': 'healthy'}
    
    # 根路径欢迎页面
    @app.route('/')
    def index():
        return jsonify({
            'name': '学生成绩管理系统 API',
            'version': '1.0.0',
            'endpoints': {
                'health': '/health',
                'auth': '/api/auth',
                'students': '/api/students',
                'courses': '/api/courses',
                'grades': '/api/grades',
                'statistics': '/api/statistics'
            },
            'docs': '查看 API.md 获取完整文档'
        })
    
    app.logger.info('应用初始化完成')
    return app


def register_error_handlers(app):
    """注册全局异常处理器"""
    from app.validators import ValidationError
    
    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        app.logger.warning(f'校验错误: {e.message}')
        return jsonify({
            'code': 400,
            'message': e.message,
            'field': e.field
        }), 400
    
    @app.errorhandler(400)
    def handle_bad_request(e):
        app.logger.warning(f'请求错误: {str(e)}')
        return jsonify({
            'code': 400,
            'message': '请求参数错误'
        }), 400
    
    @app.errorhandler(401)
    def handle_unauthorized(e):
        return jsonify({
            'code': 401,
            'message': '未授权访问'
        }), 401
    
    @app.errorhandler(403)
    def handle_forbidden(e):
        return jsonify({
            'code': 403,
            'message': '权限不足'
        }), 403
    
    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({
            'code': 404,
            'message': '资源不存在'
        }), 404
    
    @app.errorhandler(500)
    def handle_internal_error(e):
        app.logger.error(f'服务器内部错误: {str(e)}')
        return jsonify({
            'code': 500,
            'message': '服务器内部错误'
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        app.logger.error(f'未处理异常: {str(e)}', exc_info=True)
        return jsonify({
            'code': 500,
            'message': '服务器错误'
        }), 500
