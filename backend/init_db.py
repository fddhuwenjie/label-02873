"""
数据库初始化脚本 - 用于生成正确的密码哈希

使用方法:
    python init_db.py                    # 自动检测环境
    python init_db.py --host localhost   # 指定数据库主机
    python init_db.py --skip-wait        # 跳过连接等待
"""
import os
import sys
import time
import argparse

# 加载 .env 文件（如果存在）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def detect_db_host():
    """自动检测数据库主机：优先使用环境变量，否则尝试 localhost"""
    if os.environ.get('DATABASE_URL'):
        return None  # 使用环境变量中的完整 URL
    # 默认使用 localhost（本地开发最常见场景）
    return 'localhost'


def wait_for_db(max_retries=30, delay=2, host=None):
    """等待数据库连接就绪"""
    from sqlalchemy import create_engine, text
    
    # 优先使用环境变量，否则使用指定主机或自动检测
    if os.environ.get('DATABASE_URL'):
        db_url = os.environ.get('DATABASE_URL')
    else:
        db_host = host or detect_db_host()
        db_url = f'mysql+pymysql://student:student123@{db_host}:3306/student_grade'
    
    print(f"尝试连接数据库: {db_url.replace('student123', '***')}")
    
    for i in range(max_retries):
        try:
            engine = create_engine(db_url)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("数据库连接成功!")
            return True
        except Exception as e:
            print(f"等待数据库就绪... ({i+1}/{max_retries})")
            time.sleep(delay)
    
    print("数据库连接超时!")
    return False


def init_users():
    """初始化用户密码（更新 SQL 脚本创建的占位密码）"""
    from app import create_app, db
    from app.models import User
    
    app = create_app()
    
    with app.app_context():
        # 更新用户密码
        users_passwords = {
            'admin': 'admin123',
            'teacher': 'teacher123',
            'student': 'student123',
            'teacher2': 'teacher123',
        }
        
        updated = 0
        for username, password in users_passwords.items():
            user = User.query.filter_by(username=username).first()
            if user:
                user.set_password(password)
                updated += 1
        
        db.session.commit()
        print(f"成功更新 {updated} 个用户密码")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='初始化数据库用户数据')
    parser.add_argument('--host', default=None,
                        help='数据库主机地址（默认自动检测，本地开发用 localhost）')
    parser.add_argument('--skip-wait', action='store_true',
                        help='跳过数据库等待检查')
    args = parser.parse_args()
    
    if args.skip_wait or wait_for_db(host=args.host):
        init_users()
    else:
        sys.exit(1)
