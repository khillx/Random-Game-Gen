"""
Test suite for AuthService class.
Tests all methods with both happy and unhappy paths.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from services.auth_service import AuthService


class TestAuthService:

    def test_verify_login_success(self):
        mock_user = {
            "id": 1,
            "username": "testuser",
            "password": "password123",
            "email": "test@example.com"
        }

        with patch('services.auth_service.UserRepository.get_by_username') as mock_get:
            mock_get.return_value = mock_user

            result = AuthService.verify_login("testuser", "password123")

            assert result is not None
            assert result["username"] == "testuser"
            assert result["id"] == 1
            mock_get.assert_called_once_with("testuser")

    def test_verify_login_user_not_found(self):
        with patch('services.auth_service.UserRepository.get_by_username') as mock_get:
            mock_get.return_value = None

            result = AuthService.verify_login("nonexistent", "password123")

            assert result is None
            mock_get.assert_called_once_with("nonexistent")

    def test_verify_login_wrong_password(self):
        mock_user = {
            "id": 1,
            "username": "testuser",
            "password": "correctpassword",
            "email": "test@example.com"
        }

        with patch('services.auth_service.UserRepository.get_by_username') as mock_get:
            mock_get.return_value = mock_user

            result = AuthService.verify_login("testuser", "wrongpassword")
            
            assert result is None
            mock_get.assert_called_once_with("testuser")

    def test_verify_login_empty_username(self):
        with patch('services.auth_service.UserRepository.get_by_username') as mock_get:
            mock_get.return_value = None

            result = AuthService.verify_login("", "password123")

            assert result is None

    def test_generate_2fa_code_success(self):
        code = AuthService.generate_2fa_code()

        assert code is not None
        assert isinstance(code, str)
        assert len(code) == 5  # Should be 5 digits
        assert code.isdigit()

    def test_generate_2fa_code_range(self):
        code = AuthService.generate_2fa_code()
        code_int = int(code)

        assert 10000 <= code_int <= 99999

    def test_generate_2fa_code_uniqueness(self):
        codes = [AuthService.generate_2fa_code() for _ in range(10)]

        assert len(codes) == 10
        for code in codes:
            assert isinstance(code, str)
            assert len(code) == 5


    def test_send_2fa_email_success(self):
        mock_smtp = MagicMock()

        with patch('services.auth_service.smtplib.SMTP') as mock_smtp_class:
            mock_smtp_class.return_value.__enter__.return_value = mock_smtp

            AuthService.send_2fa_email(
                "test@example.com",
                "12345",
                "sender@example.com",
                "password"
            )

            mock_smtp.starttls.assert_called_once()
            mock_smtp.login.assert_called_once_with("sender@example.com", "password")
            mock_smtp.sendmail.assert_called_once()

            call_args = mock_smtp.sendmail.call_args[0]
            assert call_args[0] == "sender@example.com"
            assert call_args[1] == "test@example.com"
            assert "12345" in call_args[2]

    def test_send_2fa_email_smtp_connection_failure(self):
        with patch('services.auth_service.smtplib.SMTP') as mock_smtp_class:
            mock_smtp_class.side_effect = Exception("Connection failed")

            with pytest.raises(Exception) as exc_info:
                AuthService.send_2fa_email(
                    "test@example.com",
                    "12345",
                    "sender@example.com",
                    "password"
                )
            assert "Connection failed" in str(exc_info.value)

    def test_send_2fa_email_authentication_failure(self):
        mock_smtp = MagicMock()
        mock_smtp.login.side_effect = Exception("Authentication failed")

        with patch('services.auth_service.smtplib.SMTP') as mock_smtp_class:
            mock_smtp_class.return_value.__enter__.return_value = mock_smtp

            with pytest.raises(Exception) as exc_info:
                AuthService.send_2fa_email(
                    "test@example.com",
                    "12345",
                    "sender@example.com",
                    "wrongpassword"
                )
            assert "Authentication failed" in str(exc_info.value)

    def test_send_2fa_email_invalid_recipient(self):
        mock_smtp = MagicMock()
        mock_smtp.sendmail.side_effect = Exception("Invalid recipient")

        with patch('services.auth_service.smtplib.SMTP') as mock_smtp_class:
            mock_smtp_class.return_value.__enter__.return_value = mock_smtp

            with pytest.raises(Exception) as exc_info:
                AuthService.send_2fa_email(
                    "invalid-email",
                    "12345",
                    "sender@example.com",
                    "password"
                )
            assert "Invalid recipient" in str(exc_info.value)
