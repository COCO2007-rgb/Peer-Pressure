import db
import sys

try:
    print("Attempting to save user...")
    success, message = db.save_user("Test", "User", 20, "Male", "1234567890", "test@example.com", "adult")
    print(f"Success: {success}")
    print(f"Message: {message}")
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
