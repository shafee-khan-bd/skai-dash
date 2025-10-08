#!/usr/bin/env python3
"""
Create Desktop Shortcut for SKAI-DASH
Creates a desktop shortcut for easy one-click access
"""

import os
import sys
from pathlib import Path
import platform


def create_windows_shortcut():
    """Create Windows desktop shortcut"""
    try:
        import winshell
        from win32com.client import Dispatch
    except ImportError:
        print("Installing required packages for shortcut creation...")
        os.system("pip install winshell pywin32")
        import winshell
        from win32com.client import Dispatch
    
    # Get paths
    desktop = winshell.desktop()
    project_root = Path(__file__).parent.absolute()
    
    # Create shortcut
    shortcut_path = os.path.join(desktop, "SKAI-DASH.lnk")
    target = str(project_root / "launch_skai_dash.ps1")
    working_dir = str(project_root)
    
    shell = Dispatch('WScript.Shell')
    shortcut = shell.CreateShortCut(shortcut_path)
    shortcut.Targetpath = "powershell.exe"
    shortcut.Arguments = f'-ExecutionPolicy Bypass -File "{target}"'
    shortcut.WorkingDirectory = working_dir
    shortcut.IconLocation = "powershell.exe,0"
    shortcut.Description = "SKAI-DASH: AI-Powered Data Visualization Tool"
    shortcut.save()
    
    print(f"✅ Desktop shortcut created: {shortcut_path}")
    return True


def create_unix_shortcut():
    """Create Unix/Linux desktop shortcut"""
    # Get paths
    desktop = Path.home() / "Desktop"
    if not desktop.exists():
        desktop = Path.home() / "Desktop"
        if not desktop.exists():
            print("❌ Desktop directory not found")
            return False
    
    project_root = Path(__file__).parent.absolute()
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
    
    with open(shortcut_path, 'w') as f:
        f.write(desktop_entry)
    
    # Make executable
    os.chmod(shortcut_path, 0o755)
    
    print(f"✅ Desktop shortcut created: {shortcut_path}")
    return True


def main():
    """Main function"""
    print("SKAI-DASH Shortcut Creator")
    print("=" * 30)
    
    system = platform.system().lower()
    
    if system == "windows":
        print("Creating Windows desktop shortcut...")
        success = create_windows_shortcut()
    elif system in ["linux", "darwin"]:
        print("Creating Unix/Linux desktop shortcut...")
        success = create_unix_shortcut()
    else:
        print(f"❌ Unsupported operating system: {system}")
        return 1
    
    if success:
        print("✅ Shortcut created successfully!")
        print("You can now double-click the SKAI-DASH icon on your desktop to launch the application.")
    else:
        print("❌ Failed to create shortcut")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
