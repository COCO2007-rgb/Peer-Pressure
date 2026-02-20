import mysql.connector
from db import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

def add_username_column():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("SHOW COLUMNS FROM users LIKE 'username'")
        result = cursor.fetchone()
        
        if not result:
            print("Adding username column...")
            # Adding username after id
            cursor.execute("ALTER TABLE users ADD COLUMN username VARCHAR(50) AFTER id")
            conn.commit()
            print("Username column added successfully.")
        else:
            print("Username column already exists.")
            
        conn.close()
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    add_username_column()
