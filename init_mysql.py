#!/usr/bin/env python3
"""Initialize MySQL database for Smart Waste Management Portal"""

import sys
import os
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent / 'backend'
sys.path.insert(0, str(backend_path))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

try:
    # Import after setting up path and environment
    from app import app, db
    from models import Student, Dustbin, WasteScan, Admin, OTPVerification
    
    print("🔄 Connecting to MySQL database...")
    print(f"Database URL: {os.getenv('DATABASE_URL')}")
    
    with app.app_context():
        # Test connection
        try:
            db.engine.execute("SELECT 1")
            print("✅ MySQL connection successful!")
        except Exception as e:
            print(f"❌ MySQL connection failed: {e}")
            print("Please check your MySQL server and credentials")
            sys.exit(1)
        
        # Drop all tables and recreate (for clean setup)
        print("🔄 Creating database tables...")
        db.drop_all()
        db.create_all()
        
        print("✅ Database tables created successfully!")
        
        # Create a default admin user for testing
        print("🔄 Creating default admin user...")
        admin = Admin(
            name='System Administrator',
            email='admin@wastereward.com',
            role='super_admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create some sample dustbins
        print("🔄 Creating sample dustbins...")
        sample_dustbins = [
            {
                'location': 'Library Entrance',
                'description': 'Main dustbin at library entrance',
                'dustbin_type': 'general',
                'capacity': 100
            },
            {
                'location': 'Cafeteria North',
                'description': 'General waste bin in cafeteria',
                'dustbin_type': 'general',
                'capacity': 150
            },
            {
                'location': 'Computer Lab Recyclables',
                'description': 'Recyclable materials bin',
                'dustbin_type': 'recyclable',
                'capacity': 75
            },
            {
                'location': 'Garden Organic Waste',
                'description': 'Organic waste collection point',
                'dustbin_type': 'organic',
                'capacity': 200
            }
        ]
        
        for dustbin_data in sample_dustbins:
            dustbin = Dustbin(**dustbin_data)
            db.session.add(dustbin)
        
        # Create a test student
        print("🔄 Creating test student...")
        student = Student(
            name='Test Student',
            email='student@test.com',
            phone='1234567890',
            is_verified=True
        )
        db.session.add(student)
        
        db.session.commit()
        
        print("\n🎉 MySQL database initialization complete!")
        print("=" * 50)
        print("Database Details:")
        print(f"📊 Database: smart_waste_db")
        print(f"👤 Admin User: admin@wastereward.com")
        print(f"🔑 Admin Password: admin123")
        print(f"👨‍🎓 Test Student: student@test.com")
        print(f"🗑️ Sample Dustbins: {len(sample_dustbins)} created")
        print("=" * 50)
        print("\n✅ You can now start the Flask application!")

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're in the correct directory and have installed all dependencies")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error initializing MySQL database: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
