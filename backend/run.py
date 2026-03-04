#!/usr/bin/env python3
"""
本地开发启动脚本

使用方法:
    python run.py              # 默认端口 5000
    python run.py --port 8000  # 指定端口
    python run.py --debug      # 调试模式
"""
import argparse
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

from app import create_app

app = create_app()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='启动学生成绩管理系统后端服务')
    parser.add_argument('--host', default='0.0.0.0', help='监听地址 (默认: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='监听端口 (默认: 5000)')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    print(f"""
╔══════════════════════════════════════════════════════════╗
║           学生成绩管理系统 - 后端 API 服务               ║
╠══════════════════════════════════════════════════════════╣
║  服务地址: http://{args.host}:{args.port}                      
║  健康检查: http://{args.host}:{args.port}/health               
║  API 文档: 查看 README.md                                ║
╚══════════════════════════════════════════════════════════╝
    """)
    
    app.run(host=args.host, port=args.port, debug=args.debug)
