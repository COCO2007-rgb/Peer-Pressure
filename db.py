"""
Database Utilities for Peerlytix
Handles MySQL connections, table initialization, user authentication, and result storage.
"""
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

# Update these according to your XAMPP setup
DB_HOST = "localhost"
DB_USER = "root"          # default XAMPP MySQL user
DB_PASSWORD = ""          # default XAMPP MySQL password
DB_NAME = "peer"          # your database name

def init_db():
    """Initializes the database and creates the necessary tables if they don't exist."""
    conn = mysql.connector.connect(
        host=DB_HOST, user=DB_USER, password=DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.database = DB_NAME
    
    # REMOVED: cursor.execute("DROP TABLE IF EXISTS users") 
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            fname VARCHAR(50) NOT NULL,
            lname VARCHAR(50) NOT NULL,
            age INT NOT NULL,
            gender VARCHAR(10) NOT NULL,
            mobile VARCHAR(15),
            email VARCHAR(100),
            password VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS result (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            role VARCHAR(50),
            peertype VARCHAR(50),
            confidence_score INT,
            rating VARCHAR(20),
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Attempt to add columns if they don't exist (Migration)
    try:
        cursor.execute("ALTER TABLE result ADD COLUMN peertype VARCHAR(50)")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE result ADD COLUMN confidence_score INT")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE result ADD COLUMN feedback TEXT")
    except Exception:
        pass

    conn.commit()
    conn.close()

# Save user data
def save_user(username, fname, lname, age, gender, mobile, email, password, role):
    """Saves a new user to the database after checking if the username is unique."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        
        # Check if username already exists
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
             conn.close()
             return False, "Username already registered"

        cursor.execute('''
            INSERT INTO users (username, fname, lname, age, gender, mobile, email, password, role)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ''', (username, fname, lname, age, gender, mobile, email, password, role))
        conn.commit()
        conn.close()
        return True, "User registered successfully"
    except Exception as e:
        print("DB Error:", e)
        return False, str(e)

# Save Quiz Result
def save_result(name, peertype, role, score, rating, feedback=None):
    """Saves a quiz result for a specific user to the results table."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        # Ensure peertype/score/feedback columns match schema
        cursor.execute('''
            INSERT INTO result (name, peertype, role, confidence_score, rating, feedback)
            VALUES (%s, %s, %s, %s, %s, %s)
        ''', (name, peertype, role, score, rating, feedback))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("DB Error saving result:", e)
        return False

# Save Feedback (Update existing or Insert new?)
# User requested INSERT. Assuming they want to log feedback as an event.
def save_feedback(name, peertype, role, feedback):
    # For feedback, we might not have score/rating handy if coming from simple form
    return save_result(name, peertype, role, 0, "Feedback", feedback)
# Verify user credentials (Login)
def verify_user(identifier, password):
    """Verifies user credentials for login. Identifier can be username or email."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        # Check against username OR email
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (identifier, identifier))
        user = cursor.fetchone()
        conn.close()
        
        # Plain text comparison
        if user and user['password'] == password:
            return True, user
        else:
            return False, "Invalid username/email or password"
    except Exception as e:
        print("DB Error:", e)
        return False, str(e)

# Create Admin Table
def create_admin_table():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                name VARCHAR(100)
            )
        ''')
        # Insert default admin if not exists (for testing)
        cursor.execute("SELECT * FROM admin WHERE username = %s", ("admin",))
        if not cursor.fetchone():
             cursor.execute("INSERT INTO admin (username, password, name) VALUES (%s, %s, %s)", ("admin", "admin123", "Super Admin"))
             
        conn.commit()
        conn.close()
    except Exception as e:
        print("DB Error (Admin Table):", e)

# Initialize admin table
create_admin_table()

# Verify admin credentials
def verify_admin(username, password, name):
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin WHERE username = %s", (username,))
        admin = cursor.fetchone()
        conn.close()
        
        if admin and admin['password'] == password:
            return True, admin
        else:
            return False, "Invalid admin credentials"
    except Exception as e:
        print("DB Error:", e)
        return False, str(e)

# Fetch Dashboard Data
def get_dashboard_data():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        
        # Get all users
        cursor.execute("SELECT * FROM users ORDER BY id DESC")
        users = cursor.fetchall()
        
        stats = {
            'total_users': len(users),
            'roles': {},
            'genders': {},
            'ages': []
        }
        
        for u in users:
            # Role Stats
            role = u.get('role') or 'Unknown'
            stats['roles'][role] = stats['roles'].get(role, 0) + 1
            
            # Gender Stats
            gender = u.get('gender') or 'Unknown'
            stats['genders'][gender] = stats['genders'].get(gender, 0) + 1
            
            # Age Data
            if u.get('age'):
                stats['ages'].append(u['age'])
                
        conn.close()
        return stats, users
    except Exception as e:
        print("DB Error (Dashboard):", e)
        return {}, []

# Delete User
def delete_user(user_id):
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        count = cursor.rowcount
        conn.commit()
        conn.close()
        return count > 0
    except Exception as e:
        print("DB Error (Delete):", e)
        return False
        
def get_latest_result(name):
    """Retrieves the most recent quiz result for a given username."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        # Fetch the most recent result for the user
        cursor.execute("SELECT * FROM result WHERE name = %s ORDER BY id DESC LIMIT 1", (name,))
        result = cursor.fetchone()
        conn.close()
        return result
    except Exception as e:
        print("DB Error (Get Result):", e)
        return None
def get_user_by_username(username):
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        conn.close()
        return user
    except Exception as e:
        print("DB Error (Get User):", e)
        return None
