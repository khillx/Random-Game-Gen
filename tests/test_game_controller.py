import pytest
from unittest.mock import Mock, patch, MagicMock
from flask import Flask
from controllers.game_controller import game_bp
from decimal import Decimal


class TestGameController:

    @pytest.fixture
    def app(self):
        app = Flask(__name__)
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.register_blueprint(game_bp)
        return app

    @pytest.fixture
    def client(self, app):
        return app.test_client()

    @pytest.fixture
    def mock_game_repo(self):
        return Mock()


    def test_random_game_no_filters(self, client):
        mock_game = {
            'app_id': 123,
            'name': 'Test Game',
            'price': Decimal('19.99'),
            'developer': 'Test Dev',
            'release_date': '2023-01-01'
        }
        mock_genres = [{'name': 'Action'}, {'name': 'Adventure'}]

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random')

            assert response.status_code == 200
            data = response.get_json()
            assert data['app_id'] == 123
            assert data['name'] == 'Test Game'
            assert data['price'] == 19.99
            assert 'genres' in data
            mock_repo.get_random_game.assert_called_once()

    def test_random_game_with_genre_filter(self, client):
        mock_game = {
            'app_id': 456,
            'name': 'Action Game',
            'price': Decimal('29.99')
        }
        mock_genres = [{'name': 'Action'}]

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?genre=Action&genre=RPG')

            assert response.status_code == 200
            data = response.get_json()
            assert data['app_id'] == 456

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['genres'] == ['Action', 'RPG']

    def test_random_game_with_developer_filter(self, client):
        mock_game = {
            'app_id': 789,
            'name': 'Dev Game',
            'price': Decimal('39.99'),
            'developer': 'Valve'
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?developer=Valve')

            assert response.status_code == 200
            data = response.get_json()
            assert data['developer'] == 'Valve'

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['developer'] == 'Valve'

    def test_random_game_with_release_date_filter(self, client):
        mock_game = {
            'app_id': 111,
            'name': 'Old Game',
            'price': Decimal('9.99'),
            'release_date': '2020-01-01'
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?release_before=2021-01-01')

            assert response.status_code == 200
            data = response.get_json()
            assert data['release_date'] == '2020-01-01'

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['release_before'] == '2021-01-01'

    def test_random_game_with_review_filter(self, client):
        mock_game = {
            'app_id': 222,
            'name': 'Highly Rated Game',
            'price': Decimal('49.99'),
            'review_summary': 'Very Positive'
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?review=Very Positive')

            assert response.status_code == 200
            data = response.get_json()
            assert data['review_summary'] == 'Very Positive'

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['review'] == 'Very Positive'

    def test_random_game_with_all_filters(self, client):
        mock_game = {
            'app_id': 333,
            'name': 'Filtered Game',
            'price': Decimal('19.99'),
            'developer': 'Valve',
            'release_date': '2020-06-01',
            'review_summary': 'Positive'
        }
        mock_genres = [{'name': 'Action'}]

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?genre=Action&developer=Valve&release_before=2021-01-01&review=Positive')

            assert response.status_code == 200
            data = response.get_json()
            assert data['app_id'] == 333

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['genres'] == ['Action']
            assert call_args[1]['developer'] == 'Valve'
            assert call_args[1]['release_before'] == '2021-01-01'
            assert call_args[1]['review'] == 'Positive'

    def test_random_game_no_matches(self, client):
        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = None

            response = client.get('/game/random?genre=NonexistentGenre')

            assert response.status_code == 404
            data = response.get_json()
            assert 'error' in data
            assert 'No games match' in data['error']

    def test_random_game_empty_genre_filter(self, client):
        mock_game = {
            'app_id': 444,
            'name': 'Any Genre Game',
            'price': Decimal('14.99')
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?genre=')

            assert response.status_code == 200

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['genres'] is None

    def test_random_game_whitespace_developer(self, client):
        mock_game = {
            'app_id': 555,
            'name': 'Game',
            'price': Decimal('24.99')
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random?developer=   ')

            assert response.status_code == 200

            call_args = mock_repo.get_random_game.call_args
            assert call_args[1]['developer'] is None

    def test_random_game_free_game(self, client):
        mock_game = {
            'app_id': 666,
            'name': 'Free Game',
            'price': None
        }
        mock_genres = []

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_repo.db.cursor.return_value.fetchall.return_value = mock_genres

            response = client.get('/game/random')

            assert response.status_code == 200
            data = response.get_json()
            assert data['price'] is None

    def test_random_game_database_error(self, client):
        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.side_effect = Exception("Database connection failed")

            with pytest.raises(Exception):
                response = client.get('/game/random')

    def test_random_game_genres_query_error(self, client):
        mock_game = {
            'app_id': 777,
            'name': 'Game',
            'price': Decimal('19.99')
        }

        with patch('controllers.game_controller.game_repo') as mock_repo:
            mock_repo.get_random_game.return_value = mock_game
            mock_cursor = MagicMock()
            mock_cursor.execute.side_effect = Exception("Query failed")
            mock_repo.db.cursor.return_value = mock_cursor

            with pytest.raises(Exception):
                response = client.get('/game/random')
