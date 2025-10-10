#!/usr/bin/env python3
"""
SKAI-DASH Environment Setup Script
Creates virtual environment and installs all dependencies
"""

import os
import sys
import subprocess
import platform
import venv
from pathlib import Path


def setup_environment():
    """Set up the complete environment for SKAI-DASH"""
    print("SKAI-DASH Environment Setup")
    print("=" * 40)
    
    # Determine virtual environment path
    if platform.system().lower() == "windows":
        venv_path = Path("C:/work/nubis_venv")
    else:
        venv_path = Path.home() / "nubis_venv"
    
    project_root = Path(__file__).parent.absolute()
    
    print(f"Project root: {project_root}")
    print(f"Virtual environment: {venv_path}")
    print("")
    
    # Step 1: Create virtual environment
    print("Step 1: Creating virtual environment...")
    if venv_path.exists():
        print(f"SUCCESS: Virtual environment already exists at: {venv_path}")
    else:
        try:
            # Create parent directory if needed
            venv_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create virtual environment
            venv.create(venv_path, with_pip=True)
            print(f"SUCCESS: Virtual environment created at: {venv_path}")
        except Exception as e:
            print(f"ERROR: Failed to create virtual environment: {e}")
            return False
    
    # Step 2: Determine executable paths
    if platform.system().lower() == "windows":
        python_exe = venv_path / "Scripts" / "python.exe"
        pip_exe = venv_path / "Scripts" / "pip.exe"
    else:
        python_exe = venv_path / "bin" / "python"
        pip_exe = venv_path / "bin" / "pip"
    
    print(f"Python executable: {python_exe}")
    print(f"Pip executable: {pip_exe}")
    
    # Step 3: Upgrade pip
    print("\nStep 2: Upgrading pip...")
    try:
        subprocess.run([str(pip_exe), "install", "--upgrade", "pip"], check=True)
        print("SUCCESS: Pip upgraded successfully")
    except subprocess.CalledProcessError as e:
        print(f"WARNING: Failed to upgrade pip: {e}")
    
    # Step 4: Install dependencies
    print("\nStep 3: Installing dependencies...")
    requirements_file = project_root / "requirements.txt"
    
    if not requirements_file.exists():
        print(f"ERROR: requirements.txt not found at: {requirements_file}")
        return False
    
    try:
        subprocess.run([str(pip_exe), "install", "-r", str(requirements_file)], check=True)
        print("SUCCESS: Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Failed to install dependencies: {e}")
        return False
    
    # Step 5: Verify installation
    print("\nStep 4: Verifying installation...")
    required_packages = ["streamlit", "pandas", "plotly", "requests", "pyyaml", "numpy"]
    
    for package in required_packages:
        try:
            # Handle special cases for package names
            import_name = package
            if package == "pyyaml":
                import_name = "yaml"
            
            result = subprocess.run([str(python_exe), "-c", f"import {import_name}"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"SUCCESS: {package}")
            else:
                print(f"ERROR: {package} - import failed")
                print(f"Error: {result.stderr}")
                return False
        except Exception as e:
            print(f"ERROR: {package} - verification error: {e}")
            return False
    
    print("\n" + "=" * 40)
    print("SUCCESS: Environment setup completed successfully!")
    print("")
    print("You can now launch SKAI-DASH using:")
    print(f"  {python_exe} launch.py")
    print("Or double-click: launch_skai_dash.bat")
    print("")
    
    return True


def main():
    """Main function"""
    try:
        success = setup_environment()
        if success:
            print("Setup completed successfully!")
            return 0
        else:
            print("Setup failed!")
            return 1
    except KeyboardInterrupt:
        print("\nSetup cancelled by user")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
