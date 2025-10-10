#!/usr/bin/env python3
"""
Create Desktop Shortcut for SKAI-DASH
Simple script to create a desktop shortcut for easy access
"""

import os
import sys
from pathlib import Path
import platform


def create_shortcut():
    """Create desktop shortcut based on operating system"""
    system = platform.system().lower()
    project_root = Path(__file__).parent.absolute()
    
    print("SKAI-DASH Desktop Shortcut Creator")
    print("=" * 40)
    
    if system == "windows":
        return create_windows_shortcut(project_root)
    elif system in ["linux", "darwin"]:
        return create_unix_shortcut(project_root)
    else:
        print(f"❌ Unsupported operating system: {system}")
        return False


def create_windows_shortcut(project_root):
    """Create Windows desktop shortcut"""
    try:
        import winshell
        from win32com.client import Dispatch
    except ImportError:
        print("Installing required packages...")
        os.system("pip install winshell pywin32")
        try:
            import winshell
            from win32com.client import Dispatch
        except ImportError:
            print("❌ Could not install required packages")
            return False
    
    try:
        desktop = winshell.desktop()
        shortcut_path = os.path.join(desktop, "SKAI-DASH.lnk")
        
        # Create shortcut
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(shortcut_path)
        
        # Set properties - use Python launcher for better compatibility
        shortcut.Targetpath = "python.exe"
        shortcut.Arguments = f'"{project_root / "launch.py"}"'
        shortcut.WorkingDirectory = str(project_root)
        shortcut.Description = "SKAI-DASH: AI-Powered Data Visualization Tool"
        shortcut.IconLocation = "shell32.dll,1"
        
        shortcut.save()
        
        print(f"✅ Desktop shortcut created: {shortcut_path}")
        print("You can now double-click the SKAI-DASH icon on your desktop to launch the application.")
        return True
        
    except Exception as e:
        print(f"❌ Error creating shortcut: {e}")
        return False


def create_unix_shortcut(project_root):
    """Create Unix/Linux desktop shortcut"""
    desktop = Path.home() / "Desktop"
    if not desktop.exists():
        desktop = Path.home() / "Desktop"
        if not desktop.exists():
            print("❌ Desktop directory not found")
            return False
    
    shortcut_path = desktop / "SKAI-DASH.desktop"
    
    # Create .desktop file
    desktop_entry = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=SKAI-DASH
Comment=AI-Powered Data Visualization Tool
Exec=python3 "{project_root}/launch.py"
Icon=applications-development
Terminal=true
StartupNotify=true
Categories=Development;Science;
Path={project_root}
"""
    
    try:
        with open(shortcut_path, 'w') as f:
            f.write(desktop_entry)
        
        # Make executable
        os.chmod(shortcut_path, 0o755)
        
        print(f"✅ Desktop shortcut created: {shortcut_path}")
        print("You can now double-click the SKAI-DASH icon on your desktop to launch the application.")
        return True
        
    except Exception as e:
        print(f"❌ Error creating shortcut: {e}")
        return False


def main():
    """Main function"""
    success = create_shortcut()
    
    if success:
        print("\n✅ Shortcut creation completed successfully!")
        print("\nYou can now:")
        print("1. Double-click the desktop icon to launch SKAI-DASH")
        print("2. Use the command line: python launch.py")
        print("3. Use the batch file: launch_skai_dash.bat")
    else:
        print("\n❌ Failed to create shortcut")
        print("\nYou can still launch SKAI-DASH using:")
        print("1. Command line: python launch.py")
        print("2. Batch file: launch_skai_dash.bat")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
