# Launcher Update Notes

## Date: January 2025

### Changes Made

#### Consolidated to Single Launch File
- **Removed**: `launch_enhanced.py`, `launch_skai_dash.ps1`, `launch_skai_dash_enhanced.bat`
- **Kept**: `launch.py` (single universal launcher)
- **Reason**: Simplify launcher system and fix Unicode encoding errors

#### Fixed Unicode Encoding Errors
- **Issue**: Unicode characters (✓, ✗, ⚠) causing `UnicodeEncodeError` on Windows
- **Fix**: Replaced all Unicode symbols with text equivalents
  - `✓` → `[OK]`
  - `✗` → `[ERROR]`
  - `⚠` → `[WARNING]`
  - `ℹ` → `[INFO]`

#### Single Launch File Features
The new `launch.py` provides:
- ✅ Automatic virtual environment creation at `C:\work\nubis_venv`
- ✅ Automatic dependency installation from `requirements.txt`
- ✅ Dependency verification
- ✅ AI connection testing
- ✅ Cross-platform support (Windows, Linux, macOS)
- ✅ Command-line options (debug, port, skip-env-check)
- ✅ No Unicode encoding errors

### Usage

#### Python Launcher (Recommended)
```bash
# Basic launch with automatic setup
python launch.py

# With debug mode
python launch.py --debug

# Custom port
python launch.py --port 8502

# Skip environment setup
python launch.py --skip-env-check

# Show help
python launch.py --help
```

#### Batch File Launcher (Windows)
```bash
# One-click launch
launch_skai_dash.bat

# Or double-click the batch file in File Explorer
```

#### Desktop Shortcut
```bash
# Create a desktop shortcut
python create_desktop_shortcut.py
```

### Files Updated

1. **launch.py** - NEW: Single universal launcher
2. **launch_skai_dash.bat** - UPDATED: Now calls launch.py
3. **create_desktop_shortcut.py** - UPDATED: Points to launch.py
4. **setup_environment.py** - UPDATED: References launch.py
5. **README.md** - UPDATED: Simplified launcher documentation

### Files Removed

1. **launch_enhanced.py** - Consolidated into launch.py
2. **launch_skai_dash.ps1** - No longer needed
3. **launch_skai_dash_enhanced.bat** - Consolidated into launch_skai_dash.bat

### Benefits

1. **Simplified**: Only one launch file to maintain
2. **No Unicode Errors**: Works on all Windows configurations
3. **Full-Featured**: All automatic setup features included
4. **Cross-Platform**: Works on Windows, Linux, and macOS
5. **Easy to Use**: Simple command-line interface
6. **Well-Documented**: Clear help and examples

### Verification

Test the launcher:
```bash
# Test help
python launch.py --help

# Test with environment check
python launch.py --skip-env-check

# Full launch
python launch.py
```

Expected output:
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

Testing AI model connection...
[OK] AI connection successful
...
```

### Troubleshooting

#### If launcher doesn't work
1. Ensure Python is in PATH: `python --version`
2. Check virtual environment exists: Check if `C:\work\nubis_venv` exists
3. Install dependencies manually: `python setup_environment.py`
4. Check Python encoding: Should work with any encoding now

#### If AI connection fails
1. Check AI model is running: `python test_connection.py`
2. Verify configuration: `python switch_ai_model.py current`
3. Switch models if needed: `python switch_ai_model.py switch temporary`

### Migration Notes

If you were using the old launchers:
- Replace `python launch_enhanced.py` with `python launch.py`
- Replace `launch_skai_dash_enhanced.bat` with `launch_skai_dash.bat`
- All command-line options remain the same
- No changes to application code needed

---

**Last Updated**: January 2025
**Status**: Active and Working
