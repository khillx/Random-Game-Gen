# game_repository.py
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

class GameRepository:
    def __init__(self):
        self.db = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            port=int(os.getenv("DB_PORT", 3306)),
            database=os.getenv("DB_NAME"),
            autocommit=True
        )
        self.cursor = self.db.cursor(dictionary=True)

    def get_random_game(self, genres=None, developer=None, release_before=None, review=None):
        if genres is None:
            genres = []

        query = "SELECT g.* FROM games g"
        params = []
        joins = []
        conditions = []

        if genres:
            joins.append("JOIN game_genres gg ON g.app_id = gg.game_id")
            joins.append("JOIN genres gen ON gg.genre_id = gen.id")
            placeholders = ",".join(["%s"] * len(genres))
            conditions.append(f"gen.name IN ({placeholders})")
            params.extend(genres)

        if developer:
            conditions.append("g.developer LIKE %s")
            params.append(f"%{developer}%")

        if release_before:
            conditions.append("g.release_date <= %s")
            params.append(release_before)

        if review and review != "Any":
            conditions.append("g.review_summary = %s")
            params.append(review)

        if joins:
            query += " " + " ".join(joins)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        if genres:
            query += " GROUP BY g.app_id HAVING COUNT(DISTINCT gen.name) = %s"
            params.append(len(genres))

        query += " ORDER BY RAND() LIMIT 1"

        try:
            self.cursor.execute(query, params)
            result = self.cursor.fetchone()
            return result
        except Exception as e:
            print(f"Database error: {e}")
            return None

    def close(self):
        self.db.close()