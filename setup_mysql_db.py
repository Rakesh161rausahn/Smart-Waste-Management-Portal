#!/usr/bin/env python3
"""
MySQL Database Setup Script for Smart Waste Management Portal
"""

import pymysql
import sys

def create_database():
    """Create MySQL database and user for the application."""
    try:
        print("🔄 Connecting to MySQL server...")
        
        # Connect to MySQL server (without database)
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=input("Enter MySQL root password: "),
            charset='utf8mb4'
        )
        
        cursor = connection.cursor()
        
        print("✅ Connected to MySQL server successfully!")
        
        # Create database
        print("🔄 Creating database 'smart_waste_db'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS smart_waste_db")
        
        # Create user
        print("🔄 Creating user 'waste_user'...")
        cursor.execute("DROP USER IF EXISTS 'waste_user'@'localhost'")
        cursor.execute("CREATE USER 'waste_user'@'localhost' IDENTIFIED BY 'waste_password123'")
        
        # Grant privileges
        print("🔄 Granting privileges...")
        cursor.execute("GRANT ALL PRIVILEGES ON smart_waste_db.* TO 'waste_user'@'localhost'")
        cursor.execute("FLUSH PRIVILEGES")
        
        print("✅ Database setup completed successfully!")
        print("📋 Database Details:")
        print("   Database: smart_waste_db")
        print("   User: waste_user")
        print("   Password: waste_password123")
        print("   Host: localhost")
        print("   Port: 3306")
        
        # Test the new user connection
        print("\n🔄 Testing new user connection...")
        test_connection = pymysql.connect(
            host='localhost',
            user='waste_user',
            password='waste_password123',
            database='smart_waste_db',
            charset='utf8mb4'
        )
        print("✅ New user connection successful!")
        test_connection.close()
        
        cursor.close()
        connection.close()
        
        return True
        
    except pymysql.Error as e:
        print(f"❌ MySQL Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    if create_database():
        print("\n🎉 MySQL database setup completed!")
        print("You can now run the Flask application with MySQL.")
    else:
        print("\n💥 Database setup failed!")
        sys.exit(1)
