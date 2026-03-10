import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor(dictionary=True)

class SearchRepository:
    @staticmethod
    def search_games(query, filters=None):
        sql = """
            SELECT DISTINCT g.* 
            FROM games g
            LEFT JOIN game_genres gg ON g.app_id = gg.game_id
            WHERE (
                g.name LIKE %s 
                OR g.short_description LIKE %s 
                OR g.developer LIKE %s 
                OR g.publisher LIKE %s
            )
        """
        
        search_term = f"%{query}%"
        params = [search_term, search_term, search_term, search_term]
        
        if filters:
            if filters.get('genre_ids'):
                genre_ids = filters['genre_ids']
                placeholders = ','.join(['%s'] * len(genre_ids))
                sql += f" AND gg.genre_id IN ({placeholders})"
                params.extend(genre_ids)
            
            if filters.get('min_price') is not None:
                sql += " AND g.price >= %s"
                params.append(filters['min_price'])
            
            if filters.get('max_price') is not None:
                sql += " AND g.price <= %s"
                params.append(filters['max_price'])
            
            if filters.get('is_free') is not None:
                sql += " AND g.is_free = %s"
                params.append(filters['is_free'])
            
            if filters.get('platforms'):
                sql += " AND g.platforms LIKE %s"
                params.append(f"%{filters['platforms']}%")
        
        sql += " ORDER BY g.metacritic_score DESC, g.name ASC LIMIT 50"
        
        cursor.execute(sql, params)
        return cursor.fetchall()
    
    @staticmethod
    def get_all_genres():
        cursor.execute("SELECT * FROM genres ORDER BY name")
        return cursor.fetchall()
    
    @staticmethod
    def search_by_genre(genre_id, limit=20):
        sql = """
            SELECT g.* 
            FROM games g
            INNER JOIN game_genres gg ON g.app_id = gg.game_id
            WHERE gg.genre_id = %s
            ORDER BY g.metacritic_score DESC
            LIMIT %s
        """
        cursor.execute(sql, (genre_id, limit))
        return cursor.fetchall()
