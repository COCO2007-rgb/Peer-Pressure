import mysql.connector
import db

def update_schema():
    conn = mysql.connector.connect(
        host=db.DB_HOST, user=db.DB_USER, password=db.DB_PASSWORD, database=db.DB_NAME
    )
    cursor = conn.cursor()

    # 1. Update result table to add peertype if not exists
    try:
        cursor.execute("DESCRIBE result")
        columns = [column[0] for column in cursor.fetchall()]
        
        if 'peertype' not in columns:
            print("Adding peertype column to result table...")
            cursor.execute("ALTER TABLE result ADD COLUMN peertype VARCHAR(50) AFTER name")
        
        # Check if score needs to be renamed or if we just use it
        if 'score' in columns and 'confidence_score' not in columns:
             # We will just add confidence_score and copy score for now to avoid breaking legacy if any
             # Or we can just rename. Let's rename for strict compliance.
             print("Renaming score column to confidence_score...")
             cursor.execute("ALTER TABLE result CHANGE score confidence_score INT")
             
    except Exception as e:
        print(f"Error updating result table: {e}")

    # 2. Create feedback table
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                peertype VARCHAR(50),
                role VARCHAR(50),
                feedback TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        print("Feedback table created/verified.")
    except Exception as e:
        print(f"Error creating feedback table: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_schema()
