#!/bin/bash
set -e

echo "等待数据库就绪..."
python init_db.py

echo "启动应用..."
exec gunicorn --bind 0.0.0.0:5000 --workers 4 "app:create_app()"
