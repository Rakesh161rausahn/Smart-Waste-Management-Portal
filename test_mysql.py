import pymysql
import sys

def test_mysql_connection():
    """Test MySQL connection and create basic setup"""
    try:
        # Connect to MySQL
        connection = pymysql.connect(
            host='localhost',
            user='waste_user',
            password='waste_password123',
            database='smart_waste_db',
            charset='utf8mb4'
        )
        
        print("✅ MySQL connection successful!")
        print(f"Connected to database: smart_waste_db")
        
        # Test basic query
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE();")
            result = cursor.fetchone()
            print(f"Current database: {result[0]}")
            
            # Show tables
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            print(f"Existing tables: {len(tables)}")
            for table in tables:
                print(f"  - {table[0]}")
        
        connection.close()
        print("✅ MySQL test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ MySQL connection failed: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure MySQL server is running")
        print("2. Check if user 'waste_user' exists with correct password")
        print("3. Verify database 'smart_waste_db' was created")
        return False

if __name__ == "__main__":
    print("🔍 Testing MySQL connection...")
    test_mysql_connection()
