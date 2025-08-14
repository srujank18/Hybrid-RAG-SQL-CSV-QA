#!/usr/bin/env python3
"""
Startup script for Hybrid Q&A Application
Handles environment setup and launches the Streamlit app
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

def check_environment():
    """Check if environment is properly set up"""
    print("🔍 Checking environment...")
    
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found!")
        print("Please run: python config_manager.py")
        return False
    
    # Load environment variables
    load_dotenv()
    
    # Check if GROQ_API_KEY is set
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "<PUT_YOUR_KEY_HERE>":
        print("❌ GROQ_API_KEY not properly configured!")
        print("Please run: python config_manager.py")
        return False
    
    print("✅ Environment check passed!")
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    print("📦 Checking dependencies...")
    
    required_packages = [
        "streamlit",
        "groq",
        "chromadb",
        "pandas",
        "pyyaml",
        "tabulate"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Please run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed!")
    return True

def create_directories():
    """Create necessary directories if they don't exist"""
    print("📁 Creating directories...")
    
    directories = [
        "data/csv_xlsx",
        "data/sql",
        "data/chroma"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory}")

def launch_app():
    """Launch the Streamlit application"""
    print("🚀 Launching Hybrid Q&A Application...")
    print("📱 The app will open in your browser at http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Launch Streamlit app
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error launching application: {e}")

def main():
    """Main startup function"""
    print("🔍 Hybrid Q&A Application Startup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("streamlit_app.py").exists():
        print("❌ streamlit_app.py not found!")
        print("Please run this script from the project root directory")
        return
    
    # Run checks
    if not check_dependencies():
        return
    
    if not check_environment():
        return
    
    create_directories()
    
    # Launch the app
    launch_app()

if __name__ == "__main__":
    main()
