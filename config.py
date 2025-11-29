import mysql.connector
from mysql.connector import Error

def get_mysql_connection():
    """Create and return MySQL database connection"""
    try:
        connection = mysql.connector.connect(
            host='localhost',          # ← CHANGE THIS: Your MySQL host
            user='root',              # ← CHANGE THIS: Your MySQL username
            password='your_password', # ← CHANGE THIS: Your MySQL password
            database='database_schema' # ← CHANGE THIS: Your database name
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def close_connection(connection):
    """Close MySQL database connection"""
    if connection and connection.is_connected():
        connection.close()