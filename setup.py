#!/usr/bin/env python3
"""
Setup script for Hybrid Q&A Application
Installs dependencies and sets up the environment
"""

import subprocess
import sys
from pathlib import Path

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    directories = [
        "data/csv_xlsx",
        "data/sql",
        "data/chroma",
        "sample_data"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {directory}")

def main():
    """Main setup function"""
    print("🔧 Hybrid Q&A Application Setup")
    print("=" * 40)
    
    # Check if requirements.txt exists
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found!")
        return
    
    # Install requirements
    if not install_requirements():
        return
    
    # Create directories
    create_directories()
    
    print("\n✅ Setup complete!")
    print("\nNext steps:")
    print("1. Run: python config_manager.py")
    print("2. Set up your Groq API key")
    print("3. Run: python run_app.py")
    print("\nOr run directly: streamlit run streamlit_app.py")

if __name__ == "__main__":
    main()
