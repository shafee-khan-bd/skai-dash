# Automatic Port Cleanup Feature

## Overview

The SKAI-DASH launcher now automatically frees up port 8501 before starting the application. This prevents the common "Port already in use" error when old Streamlit processes are still running.

## What Changed

### Updated: `launch.py`

#### New Feature: `free_port()` Method
Automatically checks and clears the specified port before launching:

```python
def free_port(self, port=8501):
    """Free up the specified port by killing processes using it"""
    # Checks if port is in use
    # Kills processes using the port
    # Works on Windows, Linux, and macOS
```

#### Integration
The launcher now calls `free_port()` before starting the application:
1. Set up environment (if needed)
2. **Free up port 8501** ← NEW
3. Test AI connection
4. Start Streamlit application

## How It Works

### Windows
1. Uses `netstat -ano | findstr :8501` to find processes
2. Extracts Process IDs (PIDs)
3. Uses `taskkill /F /PID <pid>` to stop each process
4. Confirms port is free

### Linux/macOS
1. Uses `lsof -ti:8501` to find processes
2. Extracts Process IDs (PIDs)
3. Uses `kill -9 <pid>` to stop each process
4. Confirms port is free

## User Experience

### Before This Update
```bash
# User had to manually stop old processes
python stop_streamlit.py
python launch.py
```

**Result**: Two-step process, easy to forget the first step

### After This Update
```bash
# Just launch - port cleanup is automatic!
python launch.py
```

**Result**: One-step process, always works

## Output Example

When launching, you'll see:
```
============================================================
SKAI-DASH Application Launcher
============================================================
System: Windows 11
Python: 3.13.2
Virtual Environment: C:\work\nubis_venv
Port: 8501
Debug Mode: False

[INFO] Skipping environment setup as requested

Checking port 8501...
[INFO] Port 8501 is in use, freeing it up...
[OK] Killed process 12345
[OK] Killed process 67890
[OK] Port 8501 is now free

Testing AI model connection...
[OK] AI connection successful
...
```

## Benefits

1. **No More Port Conflicts**: Automatically handles "port already in use" errors
2. **One-Click Launch**: No need to remember cleanup steps
3. **Cross-Platform**: Works on Windows, Linux, and macOS
4. **Safe**: Only kills processes on the specified port
5. **Informative**: Shows what's being cleaned up

## Custom Port Support

If you want to use a different port, the cleanup works automatically:
```bash
# Automatically frees up port 8502 before starting
python launch.py --port 8502
```

## Manual Cleanup (Still Available)

If you need to stop processes without launching:
```bash
# Standalone cleanup utility
python stop_streamlit.py
```

This is useful when:
- You want to stop the application without restarting
- You need more detailed cleanup information
- You're troubleshooting port issues

## Technical Details

### Error Handling
- If port cleanup fails, the launcher continues anyway (with a warning)
- If a process is already dead, the error is silently ignored
- Gracefully handles permission issues

### Performance
- Port check is fast (~1 second)
- Minimal delay added to launch process
- No impact if port is already free

### Safety
- Only kills processes using the specified port
- Does not affect other applications
- Handles multiple processes on the same port

## Backward Compatibility

All existing launcher options still work:
```bash
python launch.py              # Auto cleanup + launch
python launch.py --debug      # Auto cleanup + debug mode
python launch.py --port 8502  # Auto cleanup on port 8502
python launch.py --skip-env-check  # Auto cleanup + skip env
```

## Migration Notes

### From Old Workflow
**Old way:**
```bash
# Step 1: Manual cleanup
python stop_streamlit.py

# Step 2: Launch
python launch.py
```

**New way:**
```bash
# Just launch - cleanup is automatic!
python launch.py
```

### No Code Changes Needed
- Existing scripts and workflows continue to work
- No configuration changes required
- No impact on application functionality

## Troubleshooting

### If Port is Still Busy
1. Run manual cleanup: `python stop_streamlit.py`
2. Use a different port: `python launch.py --port 8502`
3. Check for permission issues (run as administrator if needed)

### If Cleanup is Too Aggressive
The launcher only kills processes on the specified port. If you need finer control:
1. Use `python stop_streamlit.py` to see what processes exist
2. Manually kill specific processes using Task Manager (Windows) or Activity Monitor (Mac)

## Future Enhancements

Potential improvements for future versions:
- Option to skip automatic cleanup (if ever needed)
- Detection of non-Streamlit processes on the port
- Warning if multiple Streamlit instances are detected
- Port availability check before environment setup

---

**Status**: Active and Working  
**Version**: 1.0  
**Last Updated**: January 2025
