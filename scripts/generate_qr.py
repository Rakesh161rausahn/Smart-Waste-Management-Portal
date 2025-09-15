#!/usr/bin/env python3
"""
QR Code Generator for Smart Waste Management Portal
Generates QR codes for dustbins with proper encoding and validation.
"""

import os
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path

# Add backend directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from services.qr_service import QRCodeService


def generate_single_qr(dustbin_id, output_dir="qr_codes", size="medium"):
    """Generate a single QR code for a dustbin."""
    try:
        qr_service = QRCodeService()
        
        # Create output directory if it doesn't exist
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Generate QR code
        qr_data = qr_service.generate_dustbin_qr(dustbin_id)
        
        # Save QR code image
        filename = f"dustbin_{dustbin_id}_{size}.png"
        filepath = output_path / filename
        
        # Define size configurations
        size_configs = {
            "small": (200, 200),
            "medium": (400, 400),
            "large": (800, 800)
        }
        
        img_size = size_configs.get(size, size_configs["medium"])
        qr_img = qr_service.create_qr_image(qr_data["qr_content"], img_size)
        qr_img.save(filepath)
        
        # Save metadata
        metadata = {
            "dustbin_id": dustbin_id,
            "qr_content": qr_data["qr_content"],
            "generated_at": datetime.utcnow().isoformat(),
            "size": size,
            "filename": filename,
            "filepath": str(filepath)
        }
        
        metadata_file = output_path / f"dustbin_{dustbin_id}_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ QR code generated successfully:")
        print(f"   📁 File: {filepath}")
        print(f"   📋 Data: {qr_data['qr_content']}")
        print(f"   📄 Metadata: {metadata_file}")
        
        return metadata
        
    except Exception as e:
        print(f"❌ Error generating QR code for dustbin {dustbin_id}: {e}")
        return None


def generate_batch_qr(dustbin_list, output_dir="qr_codes", size="medium"):
    """Generate QR codes for multiple dustbins."""
    successful = []
    failed = []
    
    print(f"🔄 Generating QR codes for {len(dustbin_list)} dustbins...")
    
    for dustbin_id in dustbin_list:
        print(f"\n📦 Processing dustbin: {dustbin_id}")
        result = generate_single_qr(dustbin_id, output_dir, size)
        
        if result:
            successful.append(result)
        else:
            failed.append(dustbin_id)
    
    # Generate batch summary
    summary = {
        "batch_generated_at": datetime.utcnow().isoformat(),
        "total_requested": len(dustbin_list),
        "successful": len(successful),
        "failed": len(failed),
        "successful_dustbins": successful,
        "failed_dustbins": failed,
        "output_directory": output_dir,
        "size": size
    }
    
    summary_file = Path(output_dir) / f"batch_summary_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n📊 Batch Summary:")
    print(f"   ✅ Successful: {len(successful)}")
    print(f"   ❌ Failed: {len(failed)}")
    print(f"   📄 Summary file: {summary_file}")
    
    return summary


def generate_test_qr_codes(output_dir="qr_codes"):
    """Generate a set of test QR codes for development."""
    test_dustbins = [
        "LIB-001",  # Library entrance
        "CAF-002",  # Cafeteria
        "LAB-003",  # Computer lab
        "DRM-004",  # Dormitory common area
        "GYM-005",  # Gymnasium
        "PKG-006",  # Parking area
        "GAR-007",  # Garden area
        "AUD-008",  # Auditorium
        "ADM-009",  # Administration building
        "MED-010"   # Medical center
    ]
    
    print("🧪 Generating test QR codes for development...")
    return generate_batch_qr(test_dustbins, output_dir)


def validate_qr_code(filepath):
    """Validate that a QR code can be read properly."""
    try:
        from PIL import Image
        import qrcode
        from pyzbar import pyzbar
        
        # Read the QR code from file
        image = Image.open(filepath)
        decoded_objects = pyzbar.decode(image)
        
        if decoded_objects:
            for obj in decoded_objects:
                data = obj.data.decode('utf-8')
                print(f"✅ QR code validation successful:")
                print(f"   📄 File: {filepath}")
                print(f"   📋 Content: {data}")
                return True
        else:
            print(f"❌ No QR code found in {filepath}")
            return False
            
    except ImportError as e:
        print(f"⚠️  Cannot validate QR code - missing dependency: {e}")
        print("   Install with: pip install pyzbar")
        return None
    except Exception as e:
        print(f"❌ Error validating QR code {filepath}: {e}")
        return False


def print_qr_instructions():
    """Print instructions for using generated QR codes."""
    instructions = """
📋 QR Code Usage Instructions:

1. Physical Placement:
   - Print QR codes on weather-resistant material
   - Laminate or use waterproof stickers
   - Place at eye level on dustbins
   - Ensure good lighting for scanning

2. Digital Integration:
   - QR codes contain dustbin ID in format: LOCATION-NUMBER
   - Backend validates dustbin exists before recording scan
   - Each scan logs: student_id, dustbin_id, timestamp, location

3. Testing:
   - Use smartphone camera or QR scanner app
   - Scan should display dustbin ID
   - Test in mobile app's scan feature

4. Maintenance:
   - Replace damaged QR codes immediately
   - Keep backup copies of all QR codes
   - Update database if dustbin locations change

5. Security:
   - QR codes are not encrypted (by design for simplicity)
   - Backend validates all scan requests
   - Duplicate scans are tracked and can be filtered
"""
    print(instructions)


def main():
    parser = argparse.ArgumentParser(description="Generate QR codes for Smart Waste Management Portal")
    parser.add_argument("--dustbin-id", type=str, help="Generate QR code for specific dustbin ID")
    parser.add_argument("--batch-file", type=str, help="File containing list of dustbin IDs (one per line)")
    parser.add_argument("--test", action="store_true", help="Generate test QR codes")
    parser.add_argument("--output-dir", type=str, default="qr_codes", help="Output directory for QR codes")
    parser.add_argument("--size", type=str, choices=["small", "medium", "large"], default="medium", help="QR code size")
    parser.add_argument("--validate", type=str, help="Validate existing QR code file")
    parser.add_argument("--instructions", action="store_true", help="Show QR code usage instructions")
    
    args = parser.parse_args()
    
    if args.instructions:
        print_qr_instructions()
        return
    
    if args.validate:
        validate_qr_code(args.validate)
        return
    
    if args.dustbin_id:
        generate_single_qr(args.dustbin_id, args.output_dir, args.size)
    elif args.batch_file:
        try:
            with open(args.batch_file, 'r') as f:
                dustbin_ids = [line.strip() for line in f if line.strip()]
            generate_batch_qr(dustbin_ids, args.output_dir, args.size)
        except FileNotFoundError:
            print(f"❌ Batch file not found: {args.batch_file}")
        except Exception as e:
            print(f"❌ Error reading batch file: {e}")
    elif args.test:
        generate_test_qr_codes(args.output_dir)
    else:
        print("❌ Please specify --dustbin-id, --batch-file, or --test")
        parser.print_help()


if __name__ == "__main__":
    main()
