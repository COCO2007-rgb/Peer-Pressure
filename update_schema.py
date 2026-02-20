import mysql.connector
from db import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

def add_password_column():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("SHOW COLUMNS FROM users LIKE 'password'")
        result = cursor.fetchone()
        
        if not result:
            print("Adding password column...")
            cursor.execute("ALTER TABLE users ADD COLUMN password VARCHAR(255) AFTER email")
            conn.commit()
            print("Password column added successfully.")
        else:
            print("Password column already exists.")
            
        conn.close()
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    add_password_column()
