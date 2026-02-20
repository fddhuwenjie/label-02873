"""
日志配置模块
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime


def setup_logger(app):
    """配置应用日志"""
    # 日志目录
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 日志格式
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
    )
    
    # 文件处理器 - 一般日志
    info_handler = RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10,
        encoding='utf-8'
    )
    info_handler.setLevel(logging.INFO)
    info_handler.setFormatter(formatter)
    
    # 文件处理器 - 错误日志
    error_handler = RotatingFileHandler(
        os.path.join(log_dir, 'error.log'),
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG if app.debug else logging.INFO)
    console_handler.setFormatter(formatter)
    
    # 配置应用日志
    app.logger.addHandler(info_handler)
    app.logger.addHandler(error_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(logging.DEBUG if app.debug else logging.INFO)
    
    # 配置 werkzeug 日志
    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.addHandler(info_handler)
    
    app.logger.info('日志系统初始化完成')
    
    return app.logger


def log_request(app):
    """请求日志中间件"""
    @app.before_request
    def before_request():
        from flask import request, g
        g.start_time = datetime.now()
        app.logger.debug(f'请求开始: {request.method} {request.path}')
    
    @app.after_request
    def after_request(response):
        from flask import request, g
        if hasattr(g, 'start_time'):
            duration = (datetime.now() - g.start_time).total_seconds() * 1000
            app.logger.info(
                f'{request.method} {request.path} - {response.status_code} - {duration:.2f}ms'
            )
        return response
