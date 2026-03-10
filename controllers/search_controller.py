from flask import Blueprint, request, jsonify, render_template
from repositories.search_repository import SearchRepository

search_bp = Blueprint('search', __name__, url_prefix='/search')

@search_bp.route('/')
def search_page():
    genres = SearchRepository.get_all_genres()
    return render_template('search.html', genres=genres)

@search_bp.route('/api', methods=['GET'])
def search_api():
    query = request.args.get('q', '').strip()
    
    if not query:
        return jsonify({'error': 'Search query is required'}), 400
    
    filters = {}
    
    genre_ids = request.args.getlist('genre')
    if genre_ids:
        filters['genre_ids'] = [int(g) for g in genre_ids]
    
    min_price = request.args.get('min_price')
    if min_price:
        filters['min_price'] = float(min_price)
    
    max_price = request.args.get('max_price')
    if max_price:
        filters['max_price'] = float(max_price)
    
    is_free = request.args.get('is_free')
    if is_free:
        filters['is_free'] = is_free.lower() == 'true'
    
    platform = request.args.get('platform')
    if platform:
        filters['platforms'] = platform
    
    results = SearchRepository.search_games(query, filters)
    
    return jsonify({
        'query': query,
        'count': len(results),
        'results': results
    })

@search_bp.route('/genre/<int:genre_id>')
def search_by_genre(genre_id):
    results = SearchRepository.search_by_genre(genre_id)
    genres = SearchRepository.get_all_genres()
    
    return render_template('search.html', 
                         results=results, 
                         genres=genres,
                         selected_genre=genre_id)
