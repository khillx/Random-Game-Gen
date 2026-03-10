import pytest
from unittest.mock import Mock, MagicMock
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

@pytest.fixture
def mock_db_connection():
    mock_conn = MagicMock()
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn, mock_cursor

@pytest.fixture
def mock_user_repository():
    mock_repo = Mock()
    return mock_repo

@pytest.fixture
def mock_game_repository():
    mock_repo = Mock()
    return mock_repo

@pytest.fixture
def mock_search_repository():
    mock_repo = Mock()
    return mock_repo

@pytest.fixture
def flask_app():
    from flask import Flask
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test-secret-key'
    return app

@pytest.fixture
def client(flask_app):
    return flask_app.test_client()
