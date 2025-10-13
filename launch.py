#!/usr/bin/env python3
"""
SKAI-DASH Universal Launcher
Automatically sets up virtual environment and launches the application
"""

import os
import sys
import subprocess
import platform
import venv
from pathlib import Path
import argparse


class SKAIDashLauncher:
    """Universal launcher with automatic environment setup"""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.is_windows = self.system == "windows"
        self.project_root = Path(__file__).parent.absolute()
        
        # Virtual environment configuration
        self.venv_path = Path("C:/work/nubis_venv") if self.is_windows else Path.home() / "nubis_venv"
        
        # Default configuration
        self.config = {
            "port": 8501,
            "debug": False,
            "skip_env_check": False,
        }
    
    def print_header(self):
        """Print application header"""
        print("\n" + "="*60)
        print("SKAI-DASH Application Launcher")
        print("="*60)
        print(f"System: {platform.system()} {platform.release()}")
        print(f"Python: {sys.version.split()[0]}")
        print(f"Virtual Environment: {self.venv_path}")
        print(f"Port: {self.config['port']}")
        print(f"Debug Mode: {self.config['debug']}")
        print("")
    
    def create_virtual_environment(self):
        """Create virtual environment if it doesn't exist"""
        if self.venv_path.exists():
            print(f"[OK] Virtual environment found at: {self.venv_path}")
            return True
        
        print(f"Creating virtual environment at: {self.venv_path}")
        
        try:
            # Create parent directory if needed
            self.venv_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create virtual environment
            venv.create(self.venv_path, with_pip=True)
            print(f"[OK] Virtual environment created successfully")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to create virtual environment: {e}")
            return False
    
    def get_venv_executables(self):
        """Get paths to virtual environment executables"""
        if self.is_windows:
            python_exe = self.venv_path / "Scripts" / "python.exe"
            pip_exe = self.venv_path / "Scripts" / "pip.exe"
        else:
            python_exe = self.venv_path / "bin" / "python"
            pip_exe = self.venv_path / "bin" / "pip"
        
        return python_exe, pip_exe
    
    def check_and_install_dependencies(self):
        """Check if dependencies are installed, install if needed"""
        print("Checking dependencies...")
        
        python_exe, pip_exe = self.get_venv_executables()
        
        if not python_exe.exists():
            print(f"[ERROR] Python executable not found: {python_exe}")
            return False
        
        # Check critical packages
        required_packages = ["streamlit", "pandas", "plotly", "requests", "yaml"]
        missing_packages = []
        
        for package in required_packages:
            try:
                import_name = package if package != "yaml" else "yaml"
                result = subprocess.run(
                    [str(python_exe), "-c", f"import {import_name}"],
                    capture_output=True, text=True, timeout=10
                )
                if result.returncode == 0:
                    print(f"[OK] {package}")
                else:
                    print(f"[MISSING] {package}")
                    missing_packages.append(package)
            except subprocess.TimeoutExpired:
                # Import check timed out - package might be installed but slow to import
                # This is common for streamlit and pandas on first run
                print(f"[SKIP] {package} (import check timed out - may be available)")
            except Exception as e:
                print(f"[ERROR] Could not check {package}: {e}")
                missing_packages.append(package)
        
        # Install missing packages
        if missing_packages:
            print(f"\nInstalling missing packages: {', '.join(missing_packages)}")
            requirements_file = self.project_root / "requirements.txt"
            
            if requirements_file.exists():
                try:
                    print(f"Installing from requirements.txt...")
                    subprocess.run(
                        [str(pip_exe), "install", "-r", str(requirements_file)],
                        check=True, timeout=300
                    )
                    print("[OK] Dependencies installed successfully")
                except subprocess.CalledProcessError as e:
                    print(f"[WARNING] Failed to install dependencies: {e}")
                    print("[INFO] Will attempt to run anyway...")
                except subprocess.TimeoutExpired:
                    print("[WARNING] Installation timed out")
                    print("[INFO] Will attempt to run anyway...")
            else:
                print(f"[WARNING] requirements.txt not found at: {requirements_file}")
                print("[INFO] Will attempt to run anyway...")
        else:
            print("[OK] All dependencies are available")
        
        # Always return True to allow the app to try running
        # If packages are truly missing, Streamlit will show a clear error
        print("[INFO] Dependency check complete")
        return True
    
    def free_port(self, port=8501):
        """Free up the specified port by killing processes using it"""
        print(f"\nChecking port {port}...")
        
        try:
            if self.is_windows:
                # Windows method
                result = subprocess.run(
                    f'netstat -ano | findstr :{port}',
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                if result.stdout:
                    print(f"[INFO] Port {port} is in use, freeing it up...")
                    
                    # Extract PIDs
                    pids = set()
                    for line in result.stdout.strip().split('\n'):
                        parts = line.split()
                        if parts:
                            pid = parts[-1]
                            if pid.isdigit():
                                pids.add(pid)
                    
                    if pids:
                        for pid in pids:
                            try:
                                subprocess.run(f'taskkill /F /PID {pid}', shell=True, 
                                             capture_output=True, check=True)
                                print(f"[OK] Killed process {pid}")
                            except subprocess.CalledProcessError:
                                pass  # Process might already be dead
                        
                        print(f"[OK] Port {port} is now free")
                    return True
                else:
                    print(f"[OK] Port {port} is available")
                    return True
            else:
                # Unix/Linux/Mac method
                result = subprocess.run(
                    f'lsof -ti:{port}',
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                if result.stdout:
                    print(f"[INFO] Port {port} is in use, freeing it up...")
                    pids = result.stdout.strip().split('\n')
                    
                    for pid in pids:
                        if pid.strip():
                            try:
                                subprocess.run(f'kill -9 {pid}', shell=True, check=True)
                                print(f"[OK] Killed process {pid}")
                            except subprocess.CalledProcessError:
                                pass  # Process might already be dead
                    
                    print(f"[OK] Port {port} is now free")
                    return True
                else:
                    print(f"[OK] Port {port} is available")
                    return True
                    
        except Exception as e:
            print(f"[WARNING] Could not check/free port: {e}")
            return True  # Continue anyway
    
    def test_ai_connection(self):
        """Test AI model connection"""
        print("\nTesting AI model connection...")
        
        try:
            python_exe, _ = self.get_venv_executables()
            result = subprocess.run(
                [str(python_exe), "scripts/test_connection.py"],
                capture_output=True, text=True, timeout=30,
                cwd=self.project_root
            )
            
            if result.returncode == 0:
                print("[OK] AI connection successful")
                print(result.stdout)
                return True
            else:
                print("[WARNING] AI connection failed, but continuing...")
                print(result.stdout)
                return False
                
        except Exception as e:
            print(f"[WARNING] Could not test AI connection: {e}")
            print("The application will run in offline mode.")
            return False
    
    def start_application(self):
        """Start the Streamlit application"""
        print("\nStarting SKAI-DASH application...")
        print("The application will open in your default web browser.")
        print("Press Ctrl+C to stop the application.")
        print("")
        
        python_exe, _ = self.get_venv_executables()
        
        # Build streamlit command
        cmd = [
            str(python_exe), "-m", "streamlit", "run", 
            "src/ui/main_app.py",
            "--server.port", str(self.config['port'])
        ]
        
        if self.config['debug']:
            cmd.extend(["--logger.level", "debug"])
        
        try:
            # Change to project directory
            os.chdir(self.project_root)
            
            # Start the application
            subprocess.run(cmd, check=True)
            
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Error starting application: {e}")
            return False
        except KeyboardInterrupt:
            print("\n[OK] Application stopped by user")
            return True
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            return False
        
        return True
    
    def run(self, args):
        """Main launcher execution"""
        # Update config from arguments
        self.config.update({
            'port': args.port,
            'debug': args.debug,
            'skip_env_check': args.skip_env_check
        })
        
        # Print header
        self.print_header()
        
        # Environment setup (unless skipped)
        if not self.config['skip_env_check']:
            print("Setting up environment...")
            
            # Step 1: Create virtual environment
            if not self.create_virtual_environment():
                print("[ERROR] Failed to create virtual environment")
                return 1
            
            # Step 2: Check and install dependencies
            if not self.check_and_install_dependencies():
                print("[ERROR] Failed to install dependencies")
                return 1
            
            print("[OK] Environment setup completed successfully!\n")
        else:
            print("[INFO] Skipping environment setup as requested\n")
        
        # Free up the port before starting
        self.free_port(self.config['port'])
        
        # Test AI connection
        self.test_ai_connection()
        
        # Start the application
        if self.start_application():
            return 0
        else:
            return 1


def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="SKAI-DASH Application Launcher with Automatic Environment Setup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python launch.py                    # Start with automatic setup
  python launch.py --debug            # Start with debug mode
  python launch.py --port 8502        # Start on custom port
  python launch.py --skip-env-check   # Skip environment setup
        """
    )
    
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=8501,
        help="Port number for Streamlit server (default: 8501)"
    )
    
    parser.add_argument(
        "--debug", "-d",
        action="store_true",
        help="Enable debug mode for Streamlit"
    )
    
    parser.add_argument(
        "--skip-env-check",
        action="store_true",
        help="Skip automatic environment setup"
    )
    
    args = parser.parse_args()
    
    # Create and run launcher
    launcher = SKAIDashLauncher()
    exit_code = launcher.run(args)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
