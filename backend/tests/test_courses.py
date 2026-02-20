"""
课程模块测试
"""
import pytest


class TestCourses:
    """课程管理测试"""
    
    def test_get_courses(self, client, admin_token):
        """测试获取课程列表"""
        response = client.get('/api/courses', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['code'] == 200
        assert 'items' in data['data']
    
    def test_create_course(self, client, admin_token):
        """测试创建课程"""
        response = client.post('/api/courses',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'course_no': 'CS101',
                'name': '计算机基础',
                'credit': 3,
                'course_type': '必修'
            }
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['name'] == '计算机基础'
    
    def test_create_course_missing_required(self, client, admin_token):
        """测试创建课程-缺少必填字段"""
        response = client.post('/api/courses',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': '测试课程'
                # 缺少 course_no
            }
        )
        assert response.status_code == 400
    
    def test_create_course_invalid_type(self, client, admin_token):
        """测试创建课程-无效课程类型"""
        response = client.post('/api/courses',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'course_no': 'CS102',
                'name': '测试课程',
                'course_type': '无效类型'
            }
        )
        assert response.status_code == 400
    
    def test_get_course_detail(self, client, admin_token, sample_course):
        """测试获取课程详情"""
        response = client.get(f'/api/courses/{sample_course}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['course_no'] == 'TEST101'
    
    def test_update_course(self, client, admin_token, sample_course):
        """测试更新课程"""
        response = client.put(f'/api/courses/{sample_course}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': '更新后的课程名'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['name'] == '更新后的课程名'
