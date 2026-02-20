"""
学生模块测试
"""
import pytest


class TestStudents:
    """学生管理测试"""
    
    def test_get_students(self, client, admin_token):
        """测试获取学生列表"""
        response = client.get('/api/students', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['code'] == 200
        assert 'items' in data['data']
    
    def test_create_student(self, client, admin_token):
        """测试创建学生"""
        response = client.post('/api/students', 
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'student_no': 'S20240001',
                'name': '张三',
                'gender': '男',
                'class_name': '计算机2401',
                'phone': '13800138000',
                'email': 'zhangsan@test.com'
            }
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['code'] == 200
        assert data['data']['name'] == '张三'
    
    def test_create_student_invalid_phone(self, client, admin_token):
        """测试创建学生-手机号格式错误"""
        response = client.post('/api/students',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'student_no': 'S20240002',
                'name': '李四',
                'class_name': '计算机2401',
                'phone': '12345'  # 无效手机号
            }
        )
        assert response.status_code == 400
        data = response.get_json()
        assert '手机号' in data['message']
    
    def test_create_student_invalid_email(self, client, admin_token):
        """测试创建学生-邮箱格式错误"""
        response = client.post('/api/students',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'student_no': 'S20240003',
                'name': '王五',
                'class_name': '计算机2401',
                'email': 'invalid-email'  # 无效邮箱
            }
        )
        assert response.status_code == 400
        data = response.get_json()
        assert '邮箱' in data['message']
    
    def test_create_student_missing_required(self, client, admin_token):
        """测试创建学生-缺少必填字段"""
        response = client.post('/api/students',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={
                'name': '赵六'
                # 缺少 student_no 和 class_name
            }
        )
        assert response.status_code == 400
    
    def test_get_student_detail(self, client, admin_token, sample_student):
        """测试获取学生详情"""
        response = client.get(f'/api/students/{sample_student}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['student_no'] == 'TEST001'
    
    def test_update_student(self, client, admin_token, sample_student):
        """测试更新学生"""
        response = client.put(f'/api/students/{sample_student}',
            headers={'Authorization': f'Bearer {admin_token}'},
            json={'name': '更新后的名字'}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['name'] == '更新后的名字'
    
    def test_delete_student(self, client, admin_token, sample_student):
        """测试删除学生"""
        response = client.delete(f'/api/students/{sample_student}',
            headers={'Authorization': f'Bearer {admin_token}'}
        )
        assert response.status_code == 200
    
    def test_delete_student_forbidden(self, client, teacher_token, sample_student):
        """测试教师无权删除学生"""
        response = client.delete(f'/api/students/{sample_student}',
            headers={'Authorization': f'Bearer {teacher_token}'}
        )
        assert response.status_code == 403
