"""
认证模块测试
"""
import pytest


class TestAuth:
    """认证测试"""
    
    def test_login_success(self, client):
        """测试登录成功"""
        response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['code'] == 200
        assert 'token' in data['data']
        assert data['data']['user']['username'] == 'admin'
    
    def test_login_wrong_password(self, client):
        """测试密码错误"""
        response = client.post('/api/auth/login', json={
            'username': 'admin',
            'password': 'wrongpassword'
        })
        assert response.status_code == 401
        data = response.get_json()
        assert data['code'] == 401
    
    def test_login_missing_fields(self, client):
        """测试缺少字段"""
        response = client.post('/api/auth/login', json={
            'username': 'admin'
        })
        assert response.status_code == 400
    
    def test_get_profile(self, client, admin_token):
        """测试获取用户信息"""
        response = client.get('/api/auth/profile', headers={
            'Authorization': f'Bearer {admin_token}'
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['username'] == 'admin'
    
    def test_get_profile_unauthorized(self, client):
        """测试未授权访问"""
        response = client.get('/api/auth/profile')
        assert response.status_code == 401
