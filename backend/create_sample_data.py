#!/usr/bin/env python3
"""
Script to create sample dustbins and data for testing the Smart Waste Management Portal.
"""

import os
import sys
from datetime import datetime
import uuid

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(__file__))

from app import create_app
from models import db, Dustbin
from services.qr_service import QRCodeService

def create_sample_dustbins():
    """Create sample dustbins with QR codes for testing."""
    app = create_app()
    
    with app.app_context():
        print("Creating sample dustbins...")
        
        # Initialize QR service
        qr_service = QRCodeService(app.config['QR_CODES_FOLDER'])
        
        # Sample dustbin data
        sample_dustbins = [
            {
                'id': 'DUSTBIN001',
                'location': 'Main Campus - Building A',
                'zone': 'Academic Zone',
                'capacity': 50,
                'waste_type': 'general',
                'description': 'General waste bin near main entrance',
                'latitude': 40.7128,
                'longitude': -74.0060
            },
            {
                'id': 'DUSTBIN002',
                'location': 'Library - Ground Floor',
                'zone': 'Academic Zone', 
                'capacity': 30,
                'waste_type': 'recyclable',
                'description': 'Paper recycling bin in library',
                'latitude': 40.7129,
                'longitude': -74.0061
            },
            {
                'id': 'DUSTBIN003',
                'location': 'Cafeteria - Main Hall',
                'zone': 'Food Court',
                'capacity': 75,
                'waste_type': 'organic',
                'description': 'Food waste collection point',
                'latitude': 40.7130,
                'longitude': -74.0062
            },
            {
                'id': 'DUSTBIN004',
                'location': 'Computer Lab - Room 201',
                'zone': 'Academic Zone',
                'capacity': 25,
                'waste_type': 'general',
                'description': 'E-waste collection for electronics',
                'latitude': 40.7131,
                'longitude': -74.0063
            },
            {
                'id': 'DUSTBIN005',
                'location': 'Parking Area - Section B',
                'zone': 'Outdoor',
                'capacity': 100,
                'waste_type': 'general',
                'description': 'Large outdoor waste container',
                'latitude': 40.7132,
                'longitude': -74.0064
            }
        ]
        
        created_dustbins = []
        
        for dustbin_data in sample_dustbins:
            # Check if dustbin already exists
            existing = Dustbin.query.filter_by(location=dustbin_data['location']).first()
            if existing:
                print(f"Dustbin already exists at {dustbin_data['location']}")
                created_dustbins.append(existing)
                continue
            
            # Create new dustbin
            dustbin = Dustbin(
                id=dustbin_data['id'],
                location=dustbin_data['location'],
                dustbin_type=dustbin_data['waste_type'],
                capacity=dustbin_data['capacity'],
                current_level=0,  # Start empty
                description=dustbin_data['description'],
                latitude=dustbin_data.get('latitude'),
                longitude=dustbin_data.get('longitude'),
                is_active=True
            )
            
            # Generate QR code
            try:
                qr_filename = qr_service.generate_qr_code(str(dustbin.id))
                dustbin.qr_code_path = qr_filename
                print(f"Generated QR code: {qr_filename}")
            except Exception as e:
                print(f"Warning: Could not generate QR code for {dustbin.location}: {e}")
            
            db.session.add(dustbin)
            created_dustbins.append(dustbin)
            print(f"Created dustbin: {dustbin.location}")
        
        # Commit all changes
        try:
            db.session.commit()
            print(f"\n✅ Successfully created {len(created_dustbins)} dustbins!")
            
            # Print dustbin IDs for testing
            print("\n📋 Dustbin IDs for testing:")
            print("=" * 50)
            for dustbin in created_dustbins:
                print(f"ID: {dustbin.id}")
                print(f"Location: {dustbin.location}")
                print(f"Type: {dustbin.dustbin_type}")
                print(f"QR Code: {dustbin.qr_code_path or 'Not generated'}")
                print("-" * 30)
                
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating dustbins: {e}")
            return False
    
    return True

def print_usage_instructions():
    """Print instructions for testing the scanner."""
    print("\n" + "="*60)
    print("🎯 TESTING INSTRUCTIONS")
    print("="*60)
    print("1. Go to http://localhost:5000")
    print("2. Register/Login as a student")
    print("3. Navigate to 'Scan Dustbin'")
    print("4. For testing, use manual entry with these dustbin IDs:")
    print("   - Use any of the IDs printed above")
    print("   - Enter weight (e.g., 2.5)")
    print("   - Select waste type")
    print("   - Click 'Log Waste Disposal'")
    print("\n5. The QR codes would normally be scanned, but for")
    print("   testing you can manually enter the dustbin ID.")
    print("\n6. Check your dashboard to see points and scan history!")
    print("="*60)

if __name__ == "__main__":
    success = create_sample_dustbins()
    if success:
        print_usage_instructions()
    else:
        print("Failed to create sample data")
        sys.exit(1)
