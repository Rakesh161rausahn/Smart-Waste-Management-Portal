"""
Basic tests for Smart Waste Management Portal
Run with: pytest tests/test_basic.py -v
"""

import pytest
import sys
import os
from pathlib import Path

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import create_app, db
from models import Student, Dustbin, WasteScan, Admin


@pytest.fixture
def app():
    """Create application for testing."""
    app = create_app({
        'TESTING': True,
        'DATABASE_URL': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret-key',
        'JWT_SECRET_KEY': 'test-jwt-secret',
        'WTF_CSRF_ENABLED': False
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client for making requests."""
    return app.test_client()


@pytest.fixture
def sample_student(app):
    """Create a sample student for testing."""
    with app.app_context():
        student = Student(
            name="Test Student",
            email="test@example.com",
            phone="1234567890",
            is_verified=True
        )
        db.session.add(student)
        db.session.commit()
        return student


@pytest.fixture
def sample_dustbin(app):
    """Create a sample dustbin for testing."""
    with app.app_context():
        dustbin = Dustbin(
            location="Test Location",
            description="Test dustbin",
            dustbin_type="general",
            capacity=100,
            is_active=True
        )
        db.session.add(dustbin)
        db.session.commit()
        return dustbin


class TestBasicFunctionality:
    """Test basic application functionality."""
    
    def test_app_creation(self, app):
        """Test that the app is created successfully."""
        assert app is not None
        assert app.config['TESTING'] is True
    
    def test_database_creation(self, app):
        """Test that database tables are created."""
        with app.app_context():
            # Check that tables exist by creating sample records
            student = Student(name="Test", email="test@test.com")
            dustbin = Dustbin(location="Test", dustbin_type="general")
            
            db.session.add(student)
            db.session.add(dustbin)
            db.session.commit()
            
            assert student.id is not None
            assert dustbin.id is not None


class TestModels:
    """Test database models."""
    
    def test_student_creation(self, app):
        """Test student model creation."""
        with app.app_context():
            student = Student(
                name="John Doe",
                email="john@example.com",
                phone="1234567890"
            )
            db.session.add(student)
            db.session.commit()
            
            assert student.id is not None
            assert student.name == "John Doe"
            assert student.email == "john@example.com"
            assert student.total_scans == 0
            assert student.total_points == 0
            assert student.is_verified is False
    
    def test_dustbin_creation(self, app):
        """Test dustbin model creation."""
        with app.app_context():
            dustbin = Dustbin(
                location="Library Entrance",
                description="Main dustbin at library entrance",
                dustbin_type="recyclable",
                capacity=50
            )
            db.session.add(dustbin)
            db.session.commit()
            
            assert dustbin.id is not None
            assert dustbin.location == "Library Entrance"
            assert dustbin.dustbin_type == "recyclable"
            assert dustbin.is_active is True
    
    def test_waste_scan_creation(self, app, sample_student, sample_dustbin):
        """Test waste scan model creation."""
        with app.app_context():
            scan = WasteScan(
                student_id=sample_student.id,
                dustbin_id=sample_dustbin.id,
                waste_type="plastic",
                estimated_weight=0.5,
                points_awarded=10
            )
            db.session.add(scan)
            db.session.commit()
            
            assert scan.id is not None
            assert scan.student_id == sample_student.id
            assert scan.dustbin_id == sample_dustbin.id
            assert scan.points_awarded == 10


class TestAPI:
    """Test API endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
    
    def test_student_registration(self, client):
        """Test student registration endpoint."""
        data = {
            'name': 'Test Student',
            'email': 'newstudent@example.com',
            'phone': '1234567890'
        }
        response = client.post('/api/auth/register', json=data)
        
        # Should return 201 for successful registration
        # or appropriate error code
        assert response.status_code in [200, 201, 400]
        
        if response.status_code in [200, 201]:
            response_data = response.get_json()
            assert 'message' in response_data
    
    def test_dustbin_list(self, client, sample_dustbin):
        """Test dustbin listing endpoint."""
        response = client.get('/api/dustbins')
        assert response.status_code == 200
        
        data = response.get_json()
        assert isinstance(data, list)
    
    def test_leaderboard(self, client):
        """Test leaderboard endpoint."""
        response = client.get('/api/leaderboard')
        assert response.status_code == 200
        
        data = response.get_json()
        assert 'leaderboard' in data


class TestServices:
    """Test service functions."""
    
    def test_qr_service_import(self):
        """Test that QR service can be imported."""
        try:
            from services.qr_service import QRCodeService
            service = QRCodeService()
            assert service is not None
        except ImportError:
            pytest.skip("QR service dependencies not available")
    
    def test_email_service_import(self):
        """Test that email service can be imported."""
        try:
            from services.email_service import EmailService
            # Don't initialize as it may require SMTP config
            assert EmailService is not None
        except ImportError:
            pytest.skip("Email service dependencies not available")


class TestUtilities:
    """Test utility functions and scripts."""
    
    def test_project_structure(self):
        """Test that required project files exist."""
        project_root = Path(__file__).parent.parent
        
        required_files = [
            'backend/app.py',
            'backend/models.py',
            'backend/requirements.txt',
            'frontend/public/index.html',
            'scripts/generate_qr.py',
            'README.md',
            'Dockerfile',
            'docker-compose.yml'
        ]
        
        for file_path in required_files:
            full_path = project_root / file_path
            assert full_path.exists(), f"Required file missing: {file_path}"
    
    def test_requirements_file(self):
        """Test that requirements.txt is valid."""
        project_root = Path(__file__).parent.parent
        requirements_file = project_root / 'backend' / 'requirements.txt'
        
        assert requirements_file.exists()
        
        # Read and check for essential packages
        content = requirements_file.read_text()
        essential_packages = ['Flask', 'SQLAlchemy', 'flask-jwt-extended']
        
        for package in essential_packages:
            assert package.lower() in content.lower(), f"Missing package: {package}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
