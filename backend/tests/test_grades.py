"""
成绩模块测试
"""
import pytest
from app import db
from app.models import Grade


class TestGrades:
    """成绩管理测试"""
    
    def test_get_grades(self, client, admin_token):
        """测试获取成绩列表"""
        response = client.get('/api/grades', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['code'] == 200
        assert 'items' in data['data']
    
    def test_create_grade(self, client, admin_token, sample_student, sample_course):
        """测试录入成绩"""
        response = client.post('/api/grades',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'student_id': sample_student,
                'course_id': sample_course,
                'score': 85,
                'semester': '2024-2025-1',
                'exam_type': '期末'
            }
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['score'] == 85
    
    def test_create_grade_invalid_score(self, client, admin_token, sample_student, sample_course):
        """测试录入成绩-无效分数"""
        response = client.post('/api/grades',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'student_id': sample_student,
                'course_id': sample_course,
                'score': 150,  # 超出范围
                'semester': '2024-2025-1'
            }
        )
        assert response.status_code == 400
        data = response.get_json()
        assert '成绩' in data['message']
    
    def test_create_grade_missing_required(self, client, admin_token):
        """测试录入成绩-缺少必填字段"""
        response = client.post('/api/grades',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'score': 80
                # 缺少 student_id 和 course_id
            }
        )
        assert response.status_code == 400
    
    def test_update_grade(self, app, client, admin_token, sample_student, sample_course):
        """测试更新成绩"""
        # 先创建成绩
        with app.app_context():
            grade = Grade(
                student_id=sample_student,
                course_id=sample_course,
                score=80,
                semester='2024-2025-1',
                exam_type='期末'
            )
            db.session.add(grade)
            db.session.commit()
            grade_id = grade.id
        
        # 更新成绩
        response = client.put(f'/api/grades/{grade_id}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'score': 90}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['score'] == 90
