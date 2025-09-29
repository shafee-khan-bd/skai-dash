#!/usr/bin/env python3
"""
SKAI-DASH Application Launcher
Simple launcher script for the Streamlit application
"""

import subprocess
import sys
import os
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'streamlit',
        'pandas',
        'plotly',
        'numpy',
        'pyyaml',
        'requests'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    return True


def main():
    """Main launcher function"""
    print("🚀 Starting SKAI-DASH Application...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again.")
        sys.exit(1)
    
    print("✅ All dependencies found")
    
    # Check if we're in the right directory
    if not Path("src/ui/main_app.py").exists():
        print("❌ main_app.py not found. Please run from the project root directory.")
        sys.exit(1)
    
    print("✅ Application files found")
    
    # Launch Streamlit
    try:
        print("\n🌐 Launching Streamlit application...")
        print("📱 The app will open in your default web browser")
        print("🛑 Press Ctrl+C to stop the application")
        print("-" * 50)
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "src/ui/main_app.py",
            "--server.headless", "false",
            "--server.port", "8501"
        ])
        
    except KeyboardInterrupt:
        print("\n\n🛑 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
