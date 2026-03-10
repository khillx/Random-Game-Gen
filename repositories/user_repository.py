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

class UserRepository:
    @staticmethod
    def get_by_username(username):
        cursor.execute("SELECT * FROM User WHERE username=%s", (username,))
        return cursor.fetchone()

    @staticmethod
    def create(username, email, password):
        cursor.execute(
            "INSERT INTO User (username, email, password) VALUES (%s, %s, %s)",
            (username, email, password)
        )
        db.commit()