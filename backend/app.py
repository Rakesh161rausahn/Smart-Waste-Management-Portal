"""
Smart Waste Management Portal - Main Flask Application

This is the main application file that sets up Flask app, database, 
authentication, and routes for the waste management system.
"""

import os
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory, render_template_string
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from dotenv import load_dotenv

from models import db, Student, Dustbin, WasteScan, Admin, OTPVerification
from services.qr_service import QRCodeService
from services.email_service import EmailService
from services.auth_service import AuthService

# Load environment variables
load_dotenv()

def create_app(config_name='development'):
    """
    Application factory pattern for creating Flask app.
    
    TODO: Add configuration classes for different environments
    TODO: Implement proper logging configuration
    TODO: Add error handling middleware
    
    Args:
        config_name (str): Configuration environment name
        
    Returns:
        Flask: Configured Flask application
    """
    # Configure static folder path (relative to backend directory)
    static_folder = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'public')
    template_folder = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'public')
    
    app = Flask(__name__, 
                static_folder=static_folder,
                static_url_path='/static',
                template_folder=template_folder)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///waste_management.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_USE_TLS'] = True
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
    app.config['QR_CODES_FOLDER'] = os.path.join(app.config['UPLOAD_FOLDER'], 'qr_codes')
    
    # Ensure upload directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['QR_CODES_FOLDER'], exist_ok=True)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app, origins=os.getenv('ALLOWED_ORIGINS', '*').split(','))
    jwt = JWTManager(app)
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        # FIX: Add more detailed error response
        return jsonify({
            'error': 'Token has expired',
            'message': 'Your session has expired. Please log in again.'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        # FIX: Add more detailed error response
        return jsonify({
            'error': 'Invalid token',
            'message': 'Authentication token is invalid. Please log in again.'
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        # FIX: Add more detailed error response
        return jsonify({
            'error': 'Authorization token is required',
            'message': 'Please log in to access this resource.'
        }), 401
    
    # FIX: Add token refresh check
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        # For now, we don't maintain a blocklist
        # In production, you might want to check against a Redis cache
        return False
    
    # Initialize services
    qr_service = QRCodeService(app.config['QR_CODES_FOLDER'])
    email_service = EmailService(app)
    auth_service = AuthService(email_service)
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        """Handle bad request errors."""
        return jsonify({'error': 'Bad request', 'message': str(error)}), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        """Handle unauthorized errors."""
        return jsonify({'error': 'Unauthorized', 'message': 'Authentication required'}), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        """Handle forbidden errors."""
        return jsonify({'error': 'Forbidden', 'message': 'Insufficient permissions'}), 403
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle not found errors."""
        return jsonify({'error': 'Not found', 'message': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle internal server errors."""
        db.session.rollback()
        return jsonify({'error': 'Internal server error', 'message': 'Something went wrong'}), 500
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint for monitoring."""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0'
        })
    
    # Frontend routes - serve static files
    @app.route('/')
    def index():
        """Serve the main frontend HTML file."""
        try:
            return send_from_directory(app.template_folder, 'index.html')
        except Exception as e:
            return jsonify({'error': 'Frontend not found', 'message': str(e)}), 404
    
    @app.route('/src/<path:filename>')
    def frontend_src(filename):
        """Serve frontend source files (CSS, JS)."""
        frontend_src_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'src')
        try:
            return send_from_directory(frontend_src_path, filename)
        except Exception as e:
            return jsonify({'error': 'File not found', 'message': str(e)}), 404
    
    @app.route('/<path:filename>')
    def frontend_files(filename):
        """Serve other frontend files."""
        try:
            return send_from_directory(app.template_folder, filename)
        except Exception as e:
            # If file not found, serve index.html for SPA routing
            if filename.endswith(('.html', '.css', '.js', '.png', '.jpg', '.ico')):
                return jsonify({'error': 'File not found', 'message': str(e)}), 404
            else:
                # For SPA routes, return index.html
                return send_from_directory(app.template_folder, 'index.html')
    
    # Register blueprints
    from routes.auth import auth_bp
    from routes.dustbins import dustbins_bp
    from routes.scans import scans_bp
    from routes.leaderboard import leaderboard_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(dustbins_bp, url_prefix='/api/dustbins')
    app.register_blueprint(scans_bp, url_prefix='/api/scans')
    app.register_blueprint(leaderboard_bp, url_prefix='/api/leaderboard')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    
    # Make services available to routes
    app.qr_service = qr_service
    app.email_service = email_service
    app.auth_service = auth_service
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default admin user if none exists
        if not Admin.query.first():
            admin = Admin(
                email=os.getenv('ADMIN_EMAIL', 'admin@wastereward.com'),
                name='System Administrator',
                role='super_admin'
            )
            admin.set_password(os.getenv('ADMIN_PASSWORD', 'admin123'))
            db.session.add(admin)
            db.session.commit()
            print(f"Created default admin user: {admin.email}")
        
        # Create sample dustbins if none exist
        if not Dustbin.query.first():
            sample_dustbins = [
                {
                    'id': 'DUSTBIN001',
                    'location': 'Main Building - Entrance',
                    'description': 'General waste bin near main entrance',
                    'dustbin_type': 'general',
                    'latitude': 40.7128,
                    'longitude': -74.0060,
                    'capacity': 100
                },
                {
                    'id': 'DUSTBIN002', 
                    'location': 'Library - Ground Floor',
                    'description': 'Recyclable waste bin in library',
                    'dustbin_type': 'recyclable',
                    'latitude': 40.7129,
                    'longitude': -74.0061,
                    'capacity': 80
                },
                {
                    'id': 'DUSTBIN003',
                    'location': 'Cafeteria - Near Exit',
                    'description': 'Organic waste bin in cafeteria',
                    'dustbin_type': 'organic',
                    'latitude': 40.7130,
                    'longitude': -74.0062,
                    'capacity': 60
                }
            ]
            
            for dustbin_data in sample_dustbins:
                dustbin = Dustbin(
                    id=dustbin_data['id'],
                    location=dustbin_data['location'],
                    description=dustbin_data['description'],
                    dustbin_type=dustbin_data['dustbin_type'],
                    latitude=dustbin_data['latitude'],
                    longitude=dustbin_data['longitude'],
                    capacity=dustbin_data['capacity']
                )
                db.session.add(dustbin)
            
            db.session.commit()
            print("Created sample dustbins for testing")
            
            # Generate QR codes for sample dustbins
            try:
                qr_service = QRCodeService()
                for dustbin in Dustbin.query.all():
                    qr_service.generate_dustbin_qr(dustbin.id)
                print("Generated QR codes for sample dustbins")
            except Exception as e:
                print(f"Warning: Could not generate QR codes: {e}")
    
    return app


# Create the application
app = create_app()

@app.route('/qr/<filename>')
def serve_qr_code(filename):
    """Serve QR code images."""
    return send_from_directory(app.config['QR_CODES_FOLDER'], filename)

@app.route('/dustbins/qr-codes')
def view_qr_codes():
    """View all dustbin QR codes for testing."""
    from models import Dustbin
    dustbins = Dustbin.query.filter_by(is_active=True).all()
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dustbin QR Codes - Smart Waste Portal</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .qr-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .qr-card { border: 1px solid #ddd; padding: 20px; border-radius: 8px; text-align: center; }
            .qr-code { max-width: 200px; margin: 10px 0; }
            .dustbin-id { font-family: monospace; font-size: 18px; font-weight: bold; color: #007bff; }
            .location { color: #666; margin: 5px 0; }
            .type { background: #e9ecef; padding: 5px 10px; border-radius: 15px; display: inline-block; margin: 5px; }
        </style>
    </head>
    <body>
        <h1>🗑️ Dustbin QR Codes for Testing</h1>
        <p>Scan these QR codes with your phone's camera or QR scanner app to test the waste disposal logging.</p>
        <div class="qr-grid">
    """
    
    for dustbin in dustbins:
        if dustbin.qr_code_path:
            import os
            filename = os.path.basename(dustbin.qr_code_path)
            html += f"""
            <div class="qr-card">
                <div class="dustbin-id">ID: {dustbin.id}</div>
                <div class="location">📍 {dustbin.location}</div>
                <div class="type">{dustbin.dustbin_type}</div>
                <img src="/qr/{filename}" class="qr-code" alt="QR Code for {dustbin.id}">
                <div style="margin-top: 10px;">
                    <small>Capacity: {dustbin.capacity}L | Level: {dustbin.current_level}%</small>
                </div>
            </div>
            """
    
    html += """
        </div>
        <div style="margin-top: 30px; padding: 20px; background: #f8f9fa; border-radius: 8px;">
            <h3>📱 How to Use:</h3>
            <ol>
                <li>Open your phone's camera or QR scanner app</li>
                <li>Point it at any QR code above</li>
                <li>Tap the notification to open the scan URL</li>
                <li>Log in to your student account</li>
                <li>Fill in the waste details and submit</li>
                <li>Earn points for proper waste disposal!</li>
            </ol>
            <p><a href="/" style="color: #007bff;">← Back to Smart Waste Portal</a></p>
        </div>
    </body>
    </html>
    """
    
    return html

if __name__ == '__main__':
    """
    Development server entry point.
    
    TODO: Add development-specific configurations
    TODO: Implement hot reloading for development
    """
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    port = int(os.getenv('PORT', 5000))
    
    print(f"Starting Smart Waste Management Portal...")
    print(f"Debug mode: {debug_mode}")
    print(f"Port: {port}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode
    )
