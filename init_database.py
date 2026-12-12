"""
Database initialization script
Run this script to create all required tables and an initial admin user
"""
from utils.database import get_db_connection
from config import Config
import mysql.connector

def create_database():
    """Create the database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        cursor.execute(f"USE {Config.DB_NAME}")
        connection.commit()
        print(f"✓ Database '{Config.DB_NAME}' created/verified successfully")
        cursor.close()
        connection.close()
        return True
    except Exception as e:
        print(f"✗ Error creating database: {e}")
        return False

def create_admin_table():
    """Create admin table if it doesn't exist"""
    conn = get_db_connection()
    if not conn:
        print("✗ Failed to connect to database")
        return False

    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin (
                id INT AUTO_INCREMENT PRIMARY KEY,
                adminnme VARCHAR(255) NOT NULL,
                adminmail VARCHAR(255) UNIQUE NOT NULL,
                adminpass VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("✓ Admin table created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating admin table: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def create_candidates_table():
    """Create candidates table if it doesn't exist"""
    conn = get_db_connection()
    if not conn:
        return False

    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                place VARCHAR(255),
                experience VARCHAR(255),
                communication TEXT,
                technical TEXT,
                education TEXT,
                skills TEXT,
                projects TEXT,
                strengths TEXT,
                weaknesses TEXT,
                overall_assessment TEXT,
                recommendation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("✓ Candidates table created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating candidates table: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def create_interviewers_table():
    """Create interviewers table if it doesn't exist"""
    conn = get_db_connection()
    if not conn:
        return False

    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interviewers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone VARCHAR(20),
                specialization VARCHAR(255),
                experience VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("✓ Interviewers table created successfully")
        return True
    except Exception as e:
        print(f"✗ Error creating interviewers table: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def create_default_admin():
    """Create a default admin user if none exists"""
    conn = get_db_connection()
    if not conn:
        return False

    cursor = conn.cursor()
    try:
        # Check if admin exists
        cursor.execute("SELECT COUNT(*) FROM admin")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Create default admin
            cursor.execute("""
                INSERT INTO admin (adminnme, adminmail, adminpass)
                VALUES (%s, %s, %s)
            """, ('Admin', 'admin@interview.com', 'admin123'))
            conn.commit()
            print("✓ Default admin created successfully")
            print("  Email: admin@interview.com")
            print("  Password: admin123")
            print("  ⚠ Please change the default password after first login!")
        else:
            print(f"✓ Admin table already has {count} user(s)")
        return True
    except Exception as e:
        print(f"✗ Error creating default admin: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def main():
    """Main initialization function"""
    print("=" * 60)
    print("Database Initialization for AI Interview Analyser")
    print("=" * 60)
    print(f"\nDatabase Configuration:")
    print(f"  Host: {Config.DB_HOST}")
    print(f"  User: {Config.DB_USER}")
    print(f"  Database: {Config.DB_NAME}")
    print("\nStarting initialization...\n")
    
    # Step 1: Create database
    if not create_database():
        print("\n❌ Database initialization failed!")
        return
    
    # Step 2: Create admin table
    if not create_admin_table():
        print("\n❌ Admin table creation failed!")
        return
    
    # Step 3: Create candidates table
    if not create_candidates_table():
        print("\n❌ Candidates table creation failed!")
        return
    
    # Step 4: Create interviewers table
    if not create_interviewers_table():
        print("\n❌ Interviewers table creation failed!")
        return
    
    # Step 5: Create default admin
    if not create_default_admin():
        print("\n❌ Default admin creation failed!")
        return
    
    print("\n" + "=" * 60)
    print("✅ Database initialization completed successfully!")
    print("=" * 60)
    print("\nYou can now run the application with: python app.py")
    print()

if __name__ == "__main__":
    main()
