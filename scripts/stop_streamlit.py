#!/usr/bin/env python3
"""
Stop Streamlit processes and free up port 8501
"""

import subprocess
import sys
import platform

def kill_process_on_port(port=8501):
    """Kill process running on specified port"""
    system = platform.system().lower()
    
    print(f"Looking for processes on port {port}...")
    
    if system == "windows":
        # Windows method
        try:
            # Find process using the port
            result = subprocess.run(
                f'netstat -ano | findstr :{port}',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                print(f"Processes found on port {port}:")
                print(result.stdout)
                
                # Extract PIDs
                pids = set()
                for line in result.stdout.strip().split('\n'):
                    parts = line.split()
                    if parts:
                        pid = parts[-1]
                        if pid.isdigit():
                            pids.add(pid)
                
                if pids:
                    print(f"\nKilling {len(pids)} process(es)...")
                    for pid in pids:
                        try:
                            subprocess.run(f'taskkill /F /PID {pid}', shell=True, check=True)
                            print(f"[OK] Killed process {pid}")
                        except subprocess.CalledProcessError as e:
                            print(f"[ERROR] Could not kill process {pid}: {e}")
                    
                    print(f"\n[OK] Port {port} should now be free")
                    return True
                else:
                    print(f"[INFO] No processes found using port {port}")
                    return True
            else:
                print(f"[INFO] No processes found on port {port}")
                return True
                
        except Exception as e:
            print(f"[ERROR] Error finding/killing process: {e}")
            return False
    
    else:
        # Unix/Linux/Mac method
        try:
            result = subprocess.run(
                f'lsof -ti:{port}',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                pids = result.stdout.strip().split('\n')
                print(f"Found {len(pids)} process(es) on port {port}")
                
                for pid in pids:
                    if pid.strip():
                        try:
                            subprocess.run(f'kill -9 {pid}', shell=True, check=True)
                            print(f"[OK] Killed process {pid}")
                        except subprocess.CalledProcessError as e:
                            print(f"[ERROR] Could not kill process {pid}: {e}")
                
                print(f"\n[OK] Port {port} should now be free")
                return True
            else:
                print(f"[INFO] No processes found on port {port}")
                return True
                
        except Exception as e:
            print(f"[ERROR] Error finding/killing process: {e}")
            return False

def kill_streamlit_processes():
    """Kill all Streamlit processes"""
    system = platform.system().lower()
    
    print("\nLooking for all Streamlit processes...")
    
    if system == "windows":
        try:
            # Find all Python processes running Streamlit
            result = subprocess.run(
                'tasklist /FI "IMAGENAME eq python.exe" /FO CSV',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if "python.exe" in result.stdout:
                # Get detailed info about Python processes
                result2 = subprocess.run(
                    'wmic process where "name=\'python.exe\'" get ProcessId,CommandLine /format:csv',
                    shell=True,
                    capture_output=True,
                    text=True
                )
                
                pids_to_kill = []
                for line in result2.stdout.split('\n'):
                    if 'streamlit' in line.lower():
                        parts = line.split(',')
                        if len(parts) >= 2:
                            pid = parts[-1].strip()
                            if pid.isdigit():
                                pids_to_kill.append(pid)
                                print(f"Found Streamlit process: PID {pid}")
                
                if pids_to_kill:
                    print(f"\nKilling {len(pids_to_kill)} Streamlit process(es)...")
                    for pid in pids_to_kill:
                        try:
                            subprocess.run(f'taskkill /F /PID {pid}', shell=True, check=True)
                            print(f"[OK] Killed Streamlit process {pid}")
                        except subprocess.CalledProcessError as e:
                            print(f"[ERROR] Could not kill process {pid}: {e}")
                    return True
                else:
                    print("[INFO] No Streamlit processes found")
                    return True
            else:
                print("[INFO] No Python processes found")
                return True
                
        except Exception as e:
            print(f"[ERROR] Error finding Streamlit processes: {e}")
            return False
    
    else:
        # Unix/Linux/Mac
        try:
            result = subprocess.run(
                'ps aux | grep streamlit | grep -v grep',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.stdout:
                print("Streamlit processes found:")
                print(result.stdout)
                
                subprocess.run('pkill -9 -f streamlit', shell=True)
                print("\n[OK] Killed all Streamlit processes")
                return True
            else:
                print("[INFO] No Streamlit processes found")
                return True
                
        except Exception as e:
            print(f"[ERROR] Error killing Streamlit processes: {e}")
            return False

def main():
    """Main function"""
    print("="*60)
    print("SKAI-DASH Process Cleanup Utility")
    print("="*60)
    print()
    
    # Method 1: Kill processes on port 8501
    print("Method 1: Killing processes on port 8501...")
    kill_process_on_port(8501)
    
    print("\n" + "-"*60 + "\n")
    
    # Method 2: Kill all Streamlit processes
    print("Method 2: Killing all Streamlit processes...")
    kill_streamlit_processes()
    
    print("\n" + "="*60)
    print("[OK] Cleanup complete!")
    print("\nYou can now launch SKAI-DASH:")
    print("  python launch.py")
    print("  or")
    print("  launch_skai_dash.bat")
    print("="*60)

if __name__ == "__main__":
    main()

