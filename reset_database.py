import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash

# Database configuration - UPDATE THESE WITH YOUR CREDENTIALS
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',           # Change this to your MySQL username
    'password': '',           # Change this to your MySQL password (empty for XAMPP default)
    'port': 3306
}

DATABASE_NAME = 'health_risk_analyzer'

def create_database():
    """Create the database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Create database
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME}")
            print(f"✅ Database '{DATABASE_NAME}' created/verified")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def initialize_tables():
    """Create tables and insert default users with hashed passwords"""
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DATABASE_NAME,
            port=DB_CONFIG['port']
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            # Drop existing tables (CAUTION: This deletes all data)
            print("\n🗑️  Dropping existing tables...")
            cursor.execute("DROP TABLE IF EXISTS prediction_logs")
            cursor.execute("DROP TABLE IF EXISTS users")
            print("✅ Old tables dropped")
            
            # Create users table with all required fields
            print("\n📋 Creating users table...")
            cursor.execute('''
                CREATE TABLE users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(50) DEFAULT 'user',
                    is_verified TINYINT(1) DEFAULT 0,
                    is_active TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            ''')
            print("✅ Users table created")
            
            # Create prediction_logs table
            print("\n📋 Creating prediction_logs table...")
            cursor.execute('''
                CREATE TABLE prediction_logs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    disease VARCHAR(100) NOT NULL,
                    result VARCHAR(50) NOT NULL,
                    risk_percentage FLOAT,
                    age INT,
                    gender VARCHAR(20),
                    bp FLOAT,
                    bmi FLOAT,
                    glucose FLOAT,
                    heartbeat FLOAT,
                    smoking VARCHAR(20),
                    exercise VARCHAR(20),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                )
            ''')
            print("✅ Prediction_logs table created")
            
            # Insert default users with HASHED passwords
            print("\n👥 Inserting default users with hashed passwords...")
            
            # Hash the passwords
            superuser_password = generate_password_hash('superuser123')
            admin_password = generate_password_hash('admin123')
            user_password = generate_password_hash('user123')
            john_password = generate_password_hash('john123')
            jane_password = generate_password_hash('jane123')
            
            default_users = [
                ('Super User', 'superuser@example.com', '+91-9876543210', superuser_password, 'superuser', 1, 1),
                ('Admin User', 'admin@example.com', '+91-9876543211', admin_password, 'admin', 1, 1),
                ('Test User', 'user@example.com', '+91-9876543212', user_password, 'user', 1, 1),
                ('John Doe', 'john@example.com', '+91-9876543213', john_password, 'user', 1, 1),
                ('Jane Smith', 'jane@example.com', '+91-9876543214', jane_password, 'user', 1, 1)
            ]
            
            cursor.executemany('''
                INSERT INTO users (name, email, phone, password, role, is_verified, is_active) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', default_users)
            
            connection.commit()
            print(f"✅ Inserted {cursor.rowcount} default users")
            
            # Verify users
            print("\n📊 Verifying users in database...")
            cursor.execute("SELECT id, name, email, role, is_active FROM users")
            users = cursor.fetchall()
            
            print("\n" + "="*90)
            print("✅ DATABASE INITIALIZED SUCCESSFULLY!")
            print("="*90)
            print("\n📋 Available User Accounts:")
            print("-"*90)
            print(f"{'ID':<4} | {'Name':<20} | {'Email':<30} | {'Role':<10} | {'Status':<8}")
            print("-"*90)
            for user in users:
                status = 'Active' if user[4] == 1 else 'Inactive'
                print(f"{user[0]:<4} | {user[1]:<20} | {user[2]:<30} | {user[3]:<10} | {status:<8}")
            print("-"*90)
            
            print("\n🔐 Login Credentials (passwords are now hashed in database):")
            print("   Superuser: superuser@example.com / superuser123")
            print("   Admin:     admin@example.com     / admin123")
            print("   User:      user@example.com      / user123")
            print("   John:      john@example.com      / john123")
            print("   Jane:      jane@example.com      / jane123")
            print("="*90 + "\n")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"\n❌ Error initializing tables: {e}")
        if 'connection' in locals() and connection.is_connected():
            connection.rollback()
            connection.close()
        return False

def main():
    print("\n" + "="*90)
    print("🚀 Health Risk Analyzer - Database Setup with Hashed Passwords")
    print("="*90 + "\n")
    
    # Step 1: Create database
    print("Step 1: Creating database...")
    if not create_database():
        print("\n❌ Failed to create database. Check your MySQL connection.")
        print("\n🔧 Troubleshooting:")
        print("   1. Make sure MySQL is running (XAMPP/WAMP)")
        print("   2. Check username and password in DB_CONFIG")
        print("   3. Verify MySQL is running on port 3306")
        return
    
    # Step 2: Initialize tables
    print("\nStep 2: Initializing tables and inserting users...")
    if not initialize_tables():
        print("\n❌ Failed to initialize tables.")
        return
    
    print("✅ Setup complete! You can now run your Flask application.")
    print("   Run: python app.py")
    print("\n⚠️  IMPORTANT: Passwords are now properly hashed using werkzeug.security")

if __name__ == "__main__":
    main()