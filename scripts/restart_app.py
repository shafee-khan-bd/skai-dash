#!/usr/bin/env python3
"""
Quick restart script for SKAI-DASH
Stops old processes and launches fresh
"""

import subprocess
import sys

def main():
    """Main function"""
    print("="*60)
    print("SKAI-DASH Quick Restart")
    print("="*60)
    
    # Step 1: Stop old processes
    print("\n[1/2] Stopping old processes...")
    try:
        result = subprocess.run([sys.executable, "stop_streamlit.py"], 
                              capture_output=True, text=True, timeout=30)
        print(result.stdout)
        print("[OK] Old processes stopped")
    except Exception as e:
        print(f"[WARNING] Error stopping processes: {e}")
    
    # Step 2: Launch application
    print("\n[2/2] Launching SKAI-DASH...")
    print("\nStarting application with environment check...")
    print("Press Ctrl+C to stop the application.\n")
    
    try:
        subprocess.run([sys.executable, "launch.py"])
    except KeyboardInterrupt:
        print("\n[OK] Application stopped")
    except Exception as e:
        print(f"\n[ERROR] Error launching: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

