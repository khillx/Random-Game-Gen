from flask import Blueprint, request, jsonify
from repositories.game_repository import GameRepository

game_bp = Blueprint('game', __name__, url_prefix='/game')
game_repo = GameRepository()

@game_bp.route('/random')
def random_game():
    genres = request.args.getlist('genre')
    developer = request.args.get('developer', '').strip()
    release_before = request.args.get('release_before', '').strip()
    review = request.args.get('review', '').strip()

    game = game_repo.get_random_game(
        genres=genres if genres else None,
        developer=developer or None,
        release_before=release_before or None,
        review=review or None
    )

    if not game:
        return jsonify({'error': 'No games match your filters!'}), 404
    
    if game.get('price') is not None:
        game['price'] = float(game['price'])

    cursor = game_repo.db.cursor(dictionary=True)
    cursor.execute("""
        SELECT gen.name FROM genres gen
        JOIN game_genres gg ON gen.id = gg.genre_id
        WHERE gg.game_id = %s
    """, (game['app_id'],))
    game['genres'] = [row['name'] for row in cursor.fetchall()]

    return jsonify(game)