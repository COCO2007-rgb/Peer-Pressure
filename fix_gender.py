import mysql.connector

# Update these according to your XAMPP setup
DB_HOST = "localhost"
DB_USER = "root"          # default XAMPP MySQL user
DB_PASSWORD = ""          # default XAMPP MySQL password
DB_NAME = "peer" 

def fix_gender():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
        )
        cursor = conn.cursor()
        
        print("Starting Gender Standardization...")

        # 1. Standardize 'Male'
        cursor.execute("UPDATE users SET gender = 'Male' WHERE LOWER(gender) = 'male'")
        print(f"Updated Male: {cursor.rowcount} rows")

        # 2. Standardize 'Female'
        cursor.execute("UPDATE users SET gender = 'Female' WHERE LOWER(gender) = 'female'")
        print(f"Updated Female: {cursor.rowcount} rows")

        # 3. Default everything else to 'Other' if not Male/Female
        cursor.execute("UPDATE users SET gender = 'Other' WHERE gender NOT IN ('Male', 'Female')")
        print(f"Updated Other: {cursor.rowcount} rows")
            
        conn.commit()
        conn.close()
        print("Database Updated Successfully!")
        
    except Exception as e:
        print("DB Error:", e)

if __name__ == "__main__":
    fix_gender()
