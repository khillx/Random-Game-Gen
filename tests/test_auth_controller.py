import pytest
from unittest.mock import Mock, patch, MagicMock
from flask import Flask, session
from controllers.auth_controller import auth_bp


class TestAuthController:

    @pytest.fixture
    def app(self):
        app = Flask(__name__)
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.register_blueprint(auth_bp)
        return app

    @pytest.fixture
    def client(self, app):
        return app.test_client()


    def test_login_get_request(self, client):
        # Act
        response = client.get('/login')

        # Assert
        assert response.status_code == 200

    def test_login_post_success(self, client):
        mock_user = {
            "id": 1,
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        }

        with patch('controllers.auth_controller.AuthService.verify_login') as mock_verify, patch('controllers.auth_controller.AuthService.generate_2fa_code') as mock_gen_code, patch('controllers.auth_controller.AuthService.send_2fa_email') as mock_send_email:

            mock_verify.return_value = mock_user
            mock_gen_code.return_value = "12345"

            response = client.post('/login', data={
                'username': 'testuser',
                'password': 'password123'
            }, follow_redirects=False)

            assert response.status_code == 302  # Redirect
            assert '/verify_2fa' in response.location
            mock_verify.assert_called_once_with('testuser', 'password123')
            mock_gen_code.assert_called_once()
            mock_send_email.assert_called_once()

    def test_login_post_invalid_credentials(self, client):
        with patch('controllers.auth_controller.AuthService.verify_login') as mock_verify:
            mock_verify.return_value = None

            response = client.post('/login', data={
                'username': 'wronguser',
                'password': 'wrongpass'
            })

            assert response.status_code == 200
            mock_verify.assert_called_once_with('wronguser', 'wrongpass')

    def test_login_post_missing_username(self, client):
        response = client.post('/login', data={
            'password': 'password123'
        })

        assert response.status_code in [200, 400]

    def test_login_post_missing_password(self, client):
        response = client.post('/login', data={
            'username': 'testuser'
        })

        assert response.status_code in [200, 400]

    def test_register_get_request(self, client):
        response = client.get('/register')

        assert response.status_code == 200

    def test_register_post_success(self, client):
        with patch('controllers.auth_controller.UserRepository.create') as mock_create:
            mock_create.return_value = None

            response = client.post('/register', data={
                'username': 'newuser',
                'email': 'new@example.com',
                'password': 'newpass123'
            }, follow_redirects=False)

            assert response.status_code == 302  # Redirect to login
            assert '/login' in response.location
            mock_create.assert_called_once_with('newuser', 'new@example.com', 'newpass123')

    def test_register_post_duplicate_username(self, client):
        with patch('controllers.auth_controller.UserRepository.create') as mock_create:
            mock_create.side_effect = Exception("Duplicate entry")

            response = client.post('/register', data={
                'username': 'existinguser',
                'email': 'new@example.com',
                'password': 'password123'
            })

            assert response.status_code == 200

    def test_register_post_missing_fields(self, client):
        response = client.post('/register', data={
            'username': 'newuser'
        })

        assert response.status_code in [200, 400]

    def test_register_post_invalid_email(self, client):
        with patch('controllers.auth_controller.UserRepository.create') as mock_create:
            mock_create.side_effect = Exception("Invalid email")

            response = client.post('/register', data={
                'username': 'newuser',
                'email': 'invalid-email',
                'password': 'password123'
            })

            assert response.status_code == 200


    def test_verify_2fa_get_request(self, client):
        response = client.get('/verify_2fa')

        assert response.status_code == 200

    def test_verify_2fa_post_success(self, client):
        with client.session_transaction() as sess:
            sess['2fa_code'] = '12345'
            sess['user_id'] = 1

        response = client.post('/verify_2fa', data={
            'code': '12345'
        }, follow_redirects=False)

        assert response.status_code == 302  # Redirect to index
        assert '/' in response.location or 'index' in response.location

    def test_verify_2fa_post_invalid_code(self, client):
        with client.session_transaction() as sess:
            sess['2fa_code'] = '12345'

        response = client.post('/verify_2fa', data={
            'code': '99999'
        })

        assert response.status_code == 200

    def test_verify_2fa_post_missing_code(self, client):
        with client.session_transaction() as sess:
            sess['2fa_code'] = '12345'

        response = client.post('/verify_2fa', data={})

        assert response.status_code in [200, 400]

    def test_verify_2fa_post_no_session_code(self, client):
        response = client.post('/verify_2fa', data={
            'code': '12345'
        })

        assert response.status_code == 200

    def test_logout_success(self, client):
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['username'] = 'testuser'

        response = client.get('/logout', follow_redirects=False)

        assert response.status_code == 302  # Redirect to login
        assert '/login' in response.location

    def test_logout_without_session(self, client):
        response = client.get('/logout', follow_redirects=False)

        assert response.status_code == 302  # Still redirects to login
        assert '/login' in response.location

    def test_logout_clears_session(self, client):
        with client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['username'] = 'testuser'
            sess['2fa_code'] = '12345'

        response = client.get('/logout', follow_redirects=True)

        assert response.status_code == 200
        with client.session_transaction() as sess:
            assert 'user_id' not in sess
            assert 'username' not in sess
            assert '2fa_code' not in sess
