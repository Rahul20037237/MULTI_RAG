"""Create a test user with a pre-computed hash"""
import sqlite3
from datetime import datetime

def create_test_user():
    """Create a test user directly in SQLite database"""
    try:
        # Connect to database
        conn = sqlite3.connect('dockey_local.db')
        cursor = conn.cursor()
        
        # Use a pre-computed bcrypt hash for "test1234"
        # This hash was generated with: passlib.hash.bcrypt.hash("test1234")
        hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqgOqZum3u"
        
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE username = ?", ("testuser",))
        if cursor.fetchone():
            print("User 'testuser' already exists!")
            print("\nYou can login with:")
            print("Username: testuser")
            print("Password: test1234")
            conn.close()
            return
        
        # Insert user
        cursor.execute("""
            INSERT INTO users (
                username, email, hashed_password, full_name, 
                department, clearance_level, is_active, is_superuser,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "testuser",
            "test@example.com",
            hashed_password,
            "Test User",
            "ENGINEERING",
            "INTERNAL",
            1,  # is_active
            0,  # is_superuser
            datetime.utcnow().isoformat()
        ))
        
        user_id = cursor.lastrowid
        
        # Get employee role ID
        cursor.execute("SELECT id FROM roles WHERE name = ?", ("employee",))
        role_result = cursor.fetchone()
        
        if role_result:
            role_id = role_result[0]
            # Assign employee role
            cursor.execute("""
                INSERT INTO user_roles (user_id, role_id)
                VALUES (?, ?)
            """, (user_id, role_id))
        
        conn.commit()
        conn.close()
        
        print("SUCCESS! Test user created!")
        print(f"Username: testuser")
        print(f"Email: test@example.com")
        print(f"Password: test1234")
        print("\nYou can now login with:")
        print("Username: testuser")
        print("Password: test1234")
        print("\nGo to: http://localhost:5173/login")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_test_user()

# Made with Bob