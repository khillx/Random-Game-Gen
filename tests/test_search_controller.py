import pytest
from unittest.mock import Mock, patch
from flask import Flask
from controllers.search_controller import search_bp


class TestSearchController:

    @pytest.fixture
    def app(self):
        app = Flask(__name__)
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.register_blueprint(search_bp)
        return app

    @pytest.fixture
    def client(self, app):
        return app.test_client()

    def test_search_page_success(self, client):
        mock_genres = [
            {'id': 1, 'name': 'Action'},
            {'id': 2, 'name': 'Adventure'},
            {'id': 3, 'name': 'RPG'}
        ]

        with patch('controllers.search_controller.SearchRepository.get_all_genres') as mock_get_genres:
            mock_get_genres.return_value = mock_genres

            response = client.get('/search/')

            assert response.status_code == 200
            mock_get_genres.assert_called_once()

    def test_search_page_no_genres(self, client):
        with patch('controllers.search_controller.SearchRepository.get_all_genres') as mock_get_genres:
            mock_get_genres.return_value = []

            response = client.get('/search/')

            assert response.status_code == 200
            mock_get_genres.assert_called_once()

    def test_search_page_database_error(self, client):
        with patch('controllers.search_controller.SearchRepository.get_all_genres') as mock_get_genres:
            mock_get_genres.side_effect = Exception("Database connection failed")

            with pytest.raises(Exception):
                response = client.get('/search/')

    def test_search_api_success(self, client):
        mock_results = [
            {'app_id': 1, 'name': 'Game 1', 'price': 19.99},
            {'app_id': 2, 'name': 'Game 2', 'price': 29.99}
        ]

        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = mock_results

            response = client.get('/search/api?q=action')

            assert response.status_code == 200
            data = response.get_json()
            assert data['query'] == 'action'
            assert data['count'] == 2
            assert len(data['results']) == 2
            mock_search.assert_called_once()

    def test_search_api_no_query(self, client):
        response = client.get('/search/api')

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_search_api_empty_query(self, client):
        response = client.get('/search/api?q=')

        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

    def test_search_api_with_genre_filter(self, client):
        mock_results = [{'app_id': 1, 'name': 'Action Game'}]

        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = mock_results

            response = client.get('/search/api?q=game&genre=1&genre=2')

            assert response.status_code == 200
            data = response.get_json()
            assert data['count'] == 1

            call_args = mock_search.call_args
            assert 'genre_ids' in call_args[0][1]
            assert call_args[0][1]['genre_ids'] == [1, 2]

    def test_search_api_with_price_filters(self, client):
        mock_results = [{'app_id': 1, 'name': 'Affordable Game', 'price': 15.99}]

        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = mock_results

            response = client.get('/search/api?q=game&min_price=10&max_price=20')

            assert response.status_code == 200

            call_args = mock_search.call_args
            assert call_args[0][1]['min_price'] == 10.0
            assert call_args[0][1]['max_price'] == 20.0

    def test_search_api_with_free_filter(self, client):
        mock_results = [{'app_id': 1, 'name': 'Free Game', 'price': 0}]

        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = mock_results

            response = client.get('/search/api?q=game&is_free=true')

            assert response.status_code == 200

            call_args = mock_search.call_args
            assert call_args[0][1]['is_free'] is True

    def test_search_api_with_platform_filter(self, client):
        mock_results = [{'app_id': 1, 'name': 'Windows Game'}]

        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = mock_results

            response = client.get('/search/api?q=game&platform=windows')

            assert response.status_code == 200

            call_args = mock_search.call_args
            assert call_args[0][1]['platforms'] == 'windows'

    def test_search_api_no_results(self, client):
        with patch('controllers.search_controller.SearchRepository.search_games') as mock_search:
            mock_search.return_value = []

            response = client.get('/search/api?q=nonexistentgame')

            assert response.status_code == 200
            data = response.get_json()
            assert data['count'] == 0
            assert len(data['results']) == 0

    def test_search_api_invalid_genre_id(self, client):
        with pytest.raises(ValueError):
            response = client.get('/search/api?q=game&genre=invalid')

    def test_search_api_invalid_price(self, client):
        with pytest.raises(ValueError):
            response = client.get('/search/api?q=game&min_price=invalid')

    def test_search_by_genre_success(self, client):
        mock_results = [
            {'app_id': 1, 'name': 'Action Game 1'},
            {'app_id': 2, 'name': 'Action Game 2'}
        ]
        mock_genres = [{'id': 1, 'name': 'Action'}]

        with patch('controllers.search_controller.SearchRepository.search_by_genre') as mock_search,              patch('controllers.search_controller.SearchRepository.get_all_genres') as mock_get_genres:
            mock_search.return_value = mock_results
            mock_get_genres.return_value = mock_genres

            response = client.get('/search/genre/1')

            assert response.status_code == 200
            mock_search.assert_called_once_with(1)
            mock_get_genres.assert_called_once()

    def test_search_by_genre_no_results(self, client):
        mock_genres = [{'id': 1, 'name': 'Action'}]

        with patch('controllers.search_controller.SearchRepository.search_by_genre') as mock_search,              patch('controllers.search_controller.SearchRepository.get_all_genres') as mock_get_genres:
            mock_search.return_value = []
            mock_get_genres.return_value = mock_genres

            response = client.get('/search/genre/999')

            assert response.status_code == 200
            mock_search.assert_called_once_with(999)

    def test_search_by_genre_invalid_id(self, client):
        response = client.get('/search/genre/invalid')

        assert response.status_code == 404

    def test_search_by_genre_database_error(self, client):
        with patch('controllers.search_controller.SearchRepository.search_by_genre') as mock_search:
            mock_search.side_effect = Exception("Database error")

            with pytest.raises(Exception):
                response = client.get('/search/genre/1')
