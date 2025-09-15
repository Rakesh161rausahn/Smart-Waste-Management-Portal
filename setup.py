# Project setup and development script for Smart Waste Management Portal
# Run this script to set up the development environment

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path

def run_command(command, description, check=True):
    """Run a shell command with error handling."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=check, capture_output=True, text=True)
        if result.stdout:
            print(f"   {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        if e.stderr:
            print(f"   {e.stderr.strip()}")
        return False

def check_requirements():
    """Check if required tools are installed."""
    print("🔍 Checking requirements...")
    
    requirements = {
        "python": "python --version",
        "pip": "pip --version",
        "git": "git --version",
        "node": "node --version",
        "npm": "npm --version"
    }
    
    missing = []
    for tool, command in requirements.items():
        if not run_command(command, f"Checking {tool}", check=False):
            missing.append(tool)
    
    if missing:
        print(f"❌ Missing required tools: {', '.join(missing)}")
        print("   Please install them before continuing.")
        return False
    
    print("✅ All requirements satisfied!")
    return True

def setup_python_environment():
    """Set up Python virtual environment and install dependencies."""
    print("\n🐍 Setting up Python environment...")
    
    # Create virtual environment
    if not Path("venv").exists():
        if not run_command("python -m venv venv", "Creating virtual environment"):
            return False
    
    # Activate virtual environment and install dependencies
    activate_cmd = "venv\\Scripts\\activate" if os.name == "nt" else "source venv/bin/activate"
    install_cmd = f"{activate_cmd} && pip install -r backend/requirements.txt"
    
    if not run_command(install_cmd, "Installing Python dependencies"):
        return False
    
    print("✅ Python environment setup complete!")
    return True

def setup_database():
    """Initialize the database."""
    print("\n🗄️ Setting up database...")
    
    # Create instance directory
    instance_dir = Path("instance")
    instance_dir.mkdir(exist_ok=True)
    
    # Initialize database
    activate_cmd = "venv\\Scripts\\activate" if os.name == "nt" else "source venv/bin/activate"
    init_cmd = f"{activate_cmd} && cd backend && python -c \"from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized!')\""
    
    if not run_command(init_cmd, "Initializing database"):
        return False
    
    print("✅ Database setup complete!")
    return True

def setup_frontend():
    """Set up frontend dependencies."""
    print("\n🌐 Setting up frontend...")
    
    # Frontend is vanilla JS, no build step needed
    print("   Frontend uses vanilla JavaScript - no build step required")
    
    # Create necessary directories
    dirs = ["uploads", "qr_codes", "logs"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"   Created directory: {dir_name}")
    
    print("✅ Frontend setup complete!")
    return True

def setup_environment_file():
    """Copy environment example file."""
    print("\n⚙️ Setting up environment configuration...")
    
    if not Path(".env").exists():
        if Path(".env.example").exists():
            shutil.copy(".env.example", ".env")
            print("   Created .env file from .env.example")
            print("   Please edit .env file with your configuration")
        else:
            print("   .env.example not found, skipping...")
    else:
        print("   .env file already exists")
    
    print("✅ Environment configuration setup complete!")
    return True

def setup_git_hooks():
    """Set up git hooks and pre-commit."""
    print("\n🔧 Setting up Git hooks...")
    
    if not Path(".git").exists():
        if not run_command("git init", "Initializing Git repository"):
            return False
    
    # Install pre-commit
    activate_cmd = "venv\\Scripts\\activate" if os.name == "nt" else "source venv/bin/activate"
    precommit_cmd = f"{activate_cmd} && pip install pre-commit && pre-commit install"
    
    if not run_command(precommit_cmd, "Installing pre-commit hooks"):
        print("   ⚠️ Pre-commit setup failed, but continuing...")
    
    print("✅ Git hooks setup complete!")
    return True

def generate_test_data():
    """Generate test QR codes and sample data."""
    print("\n🧪 Generating test data...")
    
    activate_cmd = "venv\\Scripts\\activate" if os.name == "nt" else "source venv/bin/activate"
    qr_cmd = f"{activate_cmd} && python scripts/generate_qr.py --test"
    
    if not run_command(qr_cmd, "Generating test QR codes"):
        print("   ⚠️ QR code generation failed, but continuing...")
    
    print("✅ Test data generation complete!")
    return True

def print_next_steps():
    """Print instructions for running the application."""
    instructions = """
🎉 Setup Complete! Next Steps:

1. Start the Development Server:
   Windows: venv\\Scripts\\activate && cd backend && python app.py
   Linux/Mac: source venv/bin/activate && cd backend && python app.py

2. Open your browser to: http://localhost:5000

3. For Production Deployment:
   - Edit .env file with production settings
   - Set up proper email configuration
   - Run with Docker: docker-compose up -d

4. Development Commands:
   - Run tests: pytest tests/
   - Format code: black backend/
   - Lint code: flake8 backend/
   - Generate QR codes: python scripts/generate_qr.py --help

5. Admin Access:
   - Create admin user through API or database
   - Default test admin: admin@smartwaste.local / admin123

6. Useful URLs:
   - Main App: http://localhost:5000
   - API Docs: http://localhost:5000/api/docs (if enabled)
   - Frontend: http://localhost:5000 (served by Flask)

📋 Project Structure:
   - backend/: Flask API server
   - frontend/: HTML/CSS/JS client
   - scripts/: Utility scripts
   - qr_codes/: Generated QR code images
   - uploads/: File upload storage
   - logs/: Application logs

🐛 Troubleshooting:
   - Check logs in logs/ directory
   - Verify .env configuration
   - Ensure all dependencies are installed
   - Check database initialization

Happy coding! 🚀
"""
    print(instructions)

def main():
    """Main setup function."""
    print("🚀 Smart Waste Management Portal - Development Setup")
    print("=" * 60)
    
    try:
        # Check requirements
        if not check_requirements():
            sys.exit(1)
        
        # Setup steps
        setup_steps = [
            setup_python_environment,
            setup_environment_file,
            setup_database,
            setup_frontend,
            setup_git_hooks,
            generate_test_data
        ]
        
        for step in setup_steps:
            if not step():
                print(f"\n❌ Setup failed at step: {step.__name__}")
                sys.exit(1)
        
        print("\n" + "=" * 60)
        print_next_steps()
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
