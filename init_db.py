#!/usr/bin/env python3
"""Initialize the database for Smart Waste Management Portal"""

import sys
import os
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent / 'backend'
sys.path.insert(0, str(backend_path))

# Set FLASK_APP environment variable
os.environ['FLASK_APP'] = 'app.py'

try:
    from app import app, db
    from models import Student, Dustbin, WasteScan, Admin, OTPVerification
    
    print("🔄 Creating database tables...")
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        print("✅ Database tables created successfully!")
        
        # Create a default admin user for testing
        existing_admin = Admin.query.filter_by(email='admin@smartwaste.local').first()
        if not existing_admin:
            admin = Admin(
                name='System Administrator',
                email='admin@smartwaste.local',
                role='super_admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Default admin user created!")
            print("   Email: admin@smartwaste.local")
            print("   Password: admin123")
        else:
            print("ℹ️  Default admin user already exists")
        
        # Create some sample dustbins
        sample_dustbins = [
            {
                'location': 'Library Entrance',
                'description': 'Main dustbin at library entrance',
                'dustbin_type': 'general',
                'capacity': 100
            },
            {
                'location': 'Cafeteria - North',
                'description': 'General waste bin in cafeteria',
                'dustbin_type': 'general',
                'capacity': 150
            },
            {
                'location': 'Computer Lab - Recyclables',
                'description': 'Recyclable materials bin',
                'dustbin_type': 'recyclable',
                'capacity': 75
            }
        ]
        
        for dustbin_data in sample_dustbins:
            existing = Dustbin.query.filter_by(location=dustbin_data['location']).first()
            if not existing:
                dustbin = Dustbin(**dustbin_data)
                db.session.add(dustbin)
        
        db.session.commit()
        print("✅ Sample dustbins created!")
        
        print("\n🎉 Database initialization complete!")
        print("📁 Database file: instance/smart_waste.db")

except Exception as e:
    print(f"❌ Error initializing database: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
