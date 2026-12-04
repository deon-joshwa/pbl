"""Integration tests for Auth API endpoints."""
import pytest
import json
import uuid
from app import create_app


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()


class TestAuthAPI:
    """Tests for Authentication API endpoints."""

    def test_get_login_page(self, client):
        """GET /login returns login page."""
        resp = client.get('/login')
        assert resp.status_code == 200
        assert b'login' in resp.data.lower()

    def test_post_login_form_valid(self, client):
        """POST /login with form data logs in and redirects."""
        resp = client.post('/login', data={
            'username': 'admin-demo',
            'password': 'demo1234'
        }, follow_redirects=False)
        assert resp.status_code == 302
        assert resp.headers.get('Location') == '/admin'

    def test_post_login_json_valid(self, client):
        """POST /login with JSON returns JWT tokens."""
        resp = client.post('/login', json={
            'username': 'admin-demo',
            'password': 'demo1234'
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data
        assert data['token_type'] == 'Bearer'
        assert 'user' in data

    def test_post_login_invalid_credentials(self, client):
        """POST /login with wrong password returns 401."""
        resp = client.post('/login', json={
            'username': 'admin-demo',
            'password': 'wrongpassword'
        })
        assert resp.status_code == 401
        data = resp.get_json()
        assert data['error'] == 'Invalid username or password.'
        assert data['field'] == 'password'

    def test_post_login_missing_fields(self, client):
        """POST /login with missing fields returns 400."""
        resp = client.post('/login', json={'username': 'admin-demo'})
        assert resp.status_code == 400
        data = resp.get_json()
        assert data['field'] == 'password'

    def test_get_login_page_when_logged_in(self, client):
        """GET /login when already logged in redirects to role home."""
        client.post('/login', data={'username': 'admin-demo', 'password': 'demo1234'})
        resp = client.get('/login')
        assert resp.status_code == 302
        assert resp.headers.get('Location') == '/admin'

    def test_register_page(self, client):
        """GET /register returns registration page."""
        resp = client.get('/register')
        assert resp.status_code == 200

    def test_register_valid(self, client):
        """POST /register creates resident account."""
        import uuid
        unique_username = f'newuser_{uuid.uuid4().hex[:8]}'
        resp = client.post('/register', json={
            'username': unique_username,
            'password': 'password123',
            'full_name': 'New User',
            'role': 'resident',
            'locality': 'Kadri'
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data['message'] == 'Account created.'
        assert data['user']['username'] == unique_username
        assert data['user']['role'] == 'resident'

    def test_register_invalid_username(self, client):
        """POST /register rejects invalid username."""
        resp = client.post('/register', json={
            'username': 'ab',  # too short
            'password': 'password123',
            'full_name': 'Test User',
            'role': 'resident'
        })
        assert resp.status_code == 400
        assert resp.get_json()['field'] == 'username'

    def test_register_short_password(self, client):
        """POST /register rejects short password."""
        resp = client.post('/register', json={
            'username': 'validuser',
            'password': '123',
            'full_name': 'Test User',
            'role': 'resident'
        })
        assert resp.status_code == 400
        assert resp.get_json()['field'] == 'password'

    def test_register_missing_full_name(self, client):
        """POST /register rejects missing full name."""
        resp = client.post('/register', json={
            'username': 'validuser',
            'password': 'password123',
            'role': 'resident'
        })
        assert resp.status_code == 400
        assert resp.get_json()['field'] == 'full_name'

    def test_register_invalid_role(self, client):
        """POST /register rejects non-resident role."""
        resp = client.post('/register', json={
            'username': 'validuser',
            'password': 'password123',
            'full_name': 'Test User',
            'role': 'admin'
        })
        assert resp.status_code == 400
        assert resp.get_json()['field'] == 'role'

    def test_register_duplicate_username(self, client):
        """POST /register rejects duplicate username."""
        client.post('/register', json={
            'username': 'duptest',
            'password': 'password123',
            'full_name': 'Test User',
            'role': 'resident'
        })
        resp = client.post('/register', json={
            'username': 'duptest',
            'password': 'password123',
            'full_name': 'Test User',
            'role': 'resident'
        })
        assert resp.status_code == 409

    def test_logout(self, client):
        """POST /logout clears session and redirects."""
        client.post('/login', data={'username': 'admin-demo', 'password': 'demo1234'})
        resp = client.post('/logout')
        assert resp.status_code == 302
        assert resp.headers.get('Location') == '/login'

    def test_api_auth_me_session(self, client):
        """GET /api/auth/me returns current user from session."""
        client.post('/login', data={'username': 'admin-demo', 'password': 'demo1234'})
        resp = client.get('/api/auth/me')
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['username'] == 'admin-demo'
        assert data['role'] == 'admin'

    def test_api_auth_me_jwt(self, client):
        """GET /api/auth/me works with JWT token."""
        # Get token first
        resp = client.post('/login', json={
            'username': 'admin-demo',
            'password': 'demo1234'
        })
        access_token = resp.get_json()['access_token']
        
        # Use token
        headers = {'Authorization': f'Bearer {access_token}'}
        resp = client.get('/api/auth/me', headers=headers)
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['username'] == 'admin-demo'

    def test_api_auth_me_no_auth(self, client):
        """GET /api/auth/me without auth returns 401."""
        resp = client.get('/api/auth/me')
        assert resp.status_code == 401
        data = resp.get_json()
        assert data['error'] == 'Authentication required.'

    # JWT Token Endpoints
    def test_get_token_endpoint(self, client):
        """POST /api/auth/token returns access + refresh tokens."""
        resp = client.post('/api/auth/token', json={
            'username': 'admin-demo',
            'password': 'demo1234'
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'access_token' in data
        assert 'refresh_token' in data
        assert data['token_type'] == 'Bearer'

    def test_refresh_token_valid(self, client):
        """POST /api/auth/refresh exchanges refresh token for new access token."""
        # Get refresh token
        resp = client.post('/api/auth/token', json={
            'username': 'admin-demo',
            'password': 'demo1234'
        })
        refresh_token = resp.get_json()['refresh_token']

        # Use refresh token
        resp = client.post('/api/auth/refresh', json={
            'refresh_token': refresh_token
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'access_token' in data
        assert data['token_type'] == 'Bearer'

    def test_refresh_token_invalid(self, client):
        """POST /api/auth/refresh rejects invalid token."""
        resp = client.post('/api/auth/refresh', json={
            'refresh_token': 'invalid.token.here'
        })
        assert resp.status_code == 401

    def test_refresh_token_missing(self, client):
        """POST /api/auth/refresh requires refresh_token field."""
        resp = client.post('/api/auth/refresh', json={})
        assert resp.status_code == 400

    def test_revoke_token(self, client):
        """POST /api/auth/revoke revokes current access token."""
        # Get access token
        resp = client.post('/api/auth/token', json={
            'username': 'admin-demo',
            'password': 'demo1234'
        })
        access_token = resp.get_json()['access_token']

        # Revoke it
        headers = {'Authorization': f'Bearer {access_token}'}
        resp = client.post('/api/auth/revoke', headers=headers)
        assert resp.status_code == 200
        data = resp.get_json()
        assert data['message'] == 'Token revoked'

        # Try to use revoked token
        headers = {'Authorization': f'Bearer {access_token}'}
        resp = client.get('/api/auth/me', headers=headers)
        assert resp.status_code == 401

    def test_revoke_token_missing_auth(self, client):
        """POST /api/auth/revoke requires Authorization header."""
        resp = client.post('/api/auth/revoke')
        assert resp.status_code == 401

    def test_logout(self, client):
        """POST /logout clears session."""
        client.post('/login', data={'username': 'admin-demo', 'password': 'demo1234'})
        resp = client.post('/logout')
        assert resp.status_code == 302
        assert resp.headers.get('Location') == '/login'