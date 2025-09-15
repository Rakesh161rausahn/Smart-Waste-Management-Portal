"""
QR Code Service for Smart Waste Management Portal

This service handles QR code generation for dustbins.
"""

import os
import uuid
import qrcode
from PIL import Image
from typing import Optional


class QRCodeService:
    """
    Service for generating and managing QR codes for dustbins.
    
    TODO: Add QR code validation
    TODO: Implement different QR code formats (PNG, SVG)
    TODO: Add batch QR code generation
    """
    
    def __init__(self, qr_codes_folder: str):
        """
        Initialize QR code service.
        
        Args:
            qr_codes_folder (str): Path to folder for storing QR codes
        """
        self.qr_codes_folder = qr_codes_folder
        os.makedirs(qr_codes_folder, exist_ok=True)
    
    def generate_qr_code(self, dustbin_id: str, base_url: str = "https://waste-portal.com") -> str:
        """
        Generate QR code for a dustbin.
        
        Args:
            dustbin_id (str): Unique identifier for the dustbin
            base_url (str): Base URL for the scanning endpoint
            
        Returns:
            str: Path to the generated QR code image
            
        TODO: Add error handling for invalid dustbin IDs
        TODO: Implement QR code encryption for security
        """
        try:
            # Create scan URL that will be embedded in QR code
            scan_url = f"{base_url}/scan/{dustbin_id}"
            
            # Configure QR code settings
            qr = qrcode.QRCode(
                version=1,  # Controls size (1 is smallest)
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            
            # Add data to QR code
            qr.add_data(scan_url)
            qr.make(fit=True)
            
            # Create QR code image
            qr_image = qr.make_image(fill_color="black", back_color="white")
            
            # Generate filename
            filename = f"dustbin_{dustbin_id}_{uuid.uuid4().hex[:8]}.png"
            file_path = os.path.join(self.qr_codes_folder, filename)
            
            # Save QR code image
            qr_image.save(file_path)
            
            return file_path
            
        except Exception as e:
            raise Exception(f"Failed to generate QR code: {str(e)}")
    
    def generate_qr_code_with_logo(self, dustbin_id: str, logo_path: Optional[str] = None, 
                                   base_url: str = "https://waste-portal.com") -> str:
        """
        Generate QR code with optional logo overlay.
        
        Args:
            dustbin_id (str): Unique identifier for the dustbin
            logo_path (str, optional): Path to logo image to overlay
            base_url (str): Base URL for the scanning endpoint
            
        Returns:
            str: Path to the generated QR code image
            
        TODO: Implement logo positioning and sizing options
        TODO: Add logo format validation
        """
        try:
            # Generate basic QR code
            qr_path = self.generate_qr_code(dustbin_id, base_url)
            
            if logo_path and os.path.exists(logo_path):
                # Open QR code image
                qr_image = Image.open(qr_path)
                
                # Open and resize logo
                logo = Image.open(logo_path)
                
                # Calculate logo size (10% of QR code size)
                qr_width, qr_height = qr_image.size
                logo_size = min(qr_width, qr_height) // 10
                logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
                
                # Calculate position to center the logo
                logo_pos = (
                    (qr_width - logo_size) // 2,
                    (qr_height - logo_size) // 2
                )
                
                # Paste logo onto QR code
                qr_image.paste(logo, logo_pos)
                
                # Save modified QR code
                qr_image.save(qr_path)
            
            return qr_path
            
        except Exception as e:
            raise Exception(f"Failed to generate QR code with logo: {str(e)}")
    
    def delete_qr_code(self, file_path: str) -> bool:
        """
        Delete QR code file.
        
        Args:
            file_path (str): Path to QR code file
            
        Returns:
            bool: True if deletion was successful
            
        TODO: Add safety checks to prevent deletion of non-QR files
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    def get_qr_code_url(self, file_path: str, base_url: str = "http://localhost:5000") -> str:
        """
        Get public URL for accessing QR code image.
        
        Args:
            file_path (str): Local file path to QR code
            base_url (str): Base URL of the application
            
        Returns:
            str: Public URL for the QR code image
            
        TODO: Implement CDN integration for production
        TODO: Add URL signing for security
        """
        filename = os.path.basename(file_path)
        return f"{base_url}/api/dustbins/qr/{filename}"
