import mysql.connector
from mysql.connector import Error

# Database configuration
DB_CONFIG = {
    'host': 'localhost',      # Change if your MySQL is on a different host
    'user': 'root',           # Your MySQL username
    'password': '246824',           # Your MySQL password (empty for default XAMPP/WAMP)
    'database': 'health_risk_analyzer',  # Your database name
    'port': '3306'              # Default MySQL port
}

def get_mysql_connection():
    """
    Create and return a MySQL database connection
    """
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database'],
            port=DB_CONFIG['port']
        )
        
        if connection.is_connected():
            return connection
        else:
            print("❌ Failed to connect to MySQL database")
            return None
            
    except Error as e:
        print(f"❌ Database connection error: {e}")
        return None

def close_connection(connection):
    """
    Close the database connection
    """
    if connection and connection.is_connected():
        connection.close()

def init_database():
    """
    Initialize the database with required tables
    Note: Use reset_database.py script to properly setup with hashed passwords
    """
    connection = get_mysql_connection()
    if not connection:
        print("❌ Cannot initialize database - connection failed")
        return False
    
    try:
        cursor = connection.cursor()
        
        # Create users table with all required fields
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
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
        
        # Create prediction_logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prediction_logs (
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
        
        connection.commit()
        print("✅ Database tables created successfully")
        print("⚠️  Run 'python reset_database.py' to create default users with hashed passwords")
        
        return True
        
    except Error as e:
        print(f"❌ Database initialization error: {e}")
        connection.rollback()
        return False
        
    finally:
        cursor.close()
        close_connection(connection)

# Test connection on import
if __name__ == "__main__":
    print("Testing database connection...")
    conn = get_mysql_connection()
    if conn:
        print("✅ Connection successful!")
        print("Initializing database...")
        init_database()
        close_connection(conn)
    else:
        print("❌ Connection failed!")
        print("\n🔧 Troubleshooting steps:")
        print("1. Make sure MySQL is running (check XAMPP/WAMP)")
        print("2. Verify database credentials in DB_CONFIG")
        print("3. Create database: CREATE DATABASE health_risk_analyzer;")
        print("4. Check if port 3306 is correct")