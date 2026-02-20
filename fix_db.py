import db

try:
    print("Re-initializing database schema...")
    db.init_db()
    print("Database schema updated successfully.")
    
    print("Verifying save user again...")
    success, msg = db.save_user("Test2", "User2", 25, "Female", "0987654321", "test2@example.com", "teen")
    if success:
        print("SUCCESS: User saved!")
    else:
        print(f"FAILURE: {msg}")

except Exception as e:
    print(f"CRITICAL ERROR: {e}")