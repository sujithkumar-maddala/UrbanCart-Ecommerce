# Windows Deployment Guide - AI Chat Setup

## For Windows Users (Complete Step-by-Step)

---

## ✅ Prerequisites Check

Open PowerShell and run:

```powershell
# Check Python version (need 3.7+)
python --version

# Check pip
pip --version

# Check Git (optional)
git --version
```

---

## Step 1: Get Gemini API Key (5 minutes)

1. Open browser and visit:
   ```
   https://makersuite.google.com/app/apikey
   ```

2. Sign in with Google account

3. Click **"Create API Key in new project"**

4. Copy the entire key (starts with `AIza...`)

5. Keep it safe (don't share it!)

---

## Step 2: Update Configuration File

1. Open `config.py` in VS Code

2. Find this line (around line 29):
   ```python
   GEMINI_API_KEY = "AIzaSyD8K1L5m8N9O2P3Q4R5S6T7U8V9W0X1Y2Z3"
   ```

3. Replace with your actual key:
   ```python
   GEMINI_API_KEY = "AIzaXYZ...YOUR_KEY_HERE...XYZ"
   ```

4. **Save file** (Ctrl+S)

⚠️ **Important**: Never share this key!

---

## Step 3: Install Dependencies

Open PowerShell in project directory and run:

```powershell
# Navigate to project folder
cd "c:\Users\madda\.vscode\UrbanCart-Ecommerce"

# Install all requirements
pip install -r requirements.txt

# Wait for it to complete (usually 2-5 minutes)
```

If you see any errors like `google-generativeai not found`:

```powershell
# Install manually
pip install google-generativeai python-dotenv

# Verify installation
pip list | findstr /i "google"
```

---

## Step 4: Create Chat Database Tables

```powershell
# Run the table creation script
python create_tables.py

# You should see: "Tables created successfully!"
```

**Verify database was created:**
```powershell
# Check if database file exists
Test-Path "database/smartcart.db"

# Should return: True
```

---

## Step 5: Verify Chat Setup

```powershell
# Run verification script
python verify_chat_setup.py

# Should show all checks passed with green checkmarks (✓)
```

---

## Step 6: Start Your Application

```powershell
# Run Flask app
python app.py

# You should see:
# * Running on http://127.0.0.1:5000
# * Press CTRL+C to quit
```

**Do NOT close this PowerShell window!** It needs to stay running.

---

## Step 7: Test the Chat

1. Open browser to:
   ```
   http://localhost:5000
   ```

2. **Register or Login** to UrbanCart

3. Look for **purple chat button** in bottom-right corner

4. **Click the button** to open chat

5. **Select issue type**: Payment Issues / Order Problems / General

6. **Type a test message** like:
   ```
   "My payment failed, what should I do?"
   ```

7. **Press Enter** or click send button

8. Wait for AI response (should appear in 2-5 seconds)

✅ If you see a response, it's working!

---

## Troubleshooting on Windows

### Chat Widget Not Showing

```powershell
# 1. Check if user is logged in (should be visible in navbar)
# 2. Press F12 to open Developer Tools
# 3. Go to Console tab
# 4. Check for red errors

# If Font Awesome error:
# Make sure base.html has this line:
# <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
```

### AI Not Responding

```powershell
# 1. Check if API key is correct
# Edit config.py and verify GEMINI_API_KEY

# 2. Test API key validity:
# Open Python REPL
python

# In Python console, run:
>>> import google.generativeai as genai
>>> genai.configure(api_key="YOUR_KEY_HERE")
>>> model = genai.GenerativeModel('gemini-pro')
>>> response = model.generate_content("Hello")
>>> print(response.text)

# If you see a response, API key is valid
# Type: exit()
```

### Database Errors

```powershell
# Check if sqlite3 is working
python -c "import sqlite3; print(sqlite3.sqlite_version)"

# Should print version number like: 3.x.x

# If error, SQLite is not installed (rare on Windows)
# Run: pip install sqlite3

# Reset database (warning: deletes all data)
# Delete: database/smartcart.db
# Run: python create_tables.py
```

### Port Already in Use

If Flask won't start (says port 5000 in use):

```powershell
# Find what's using port 5000
netstat -ano | findstr :5000

# Kill the process
taskkill /PID [PID_NUMBER] /F

# Or use different port in app.py:
# Change: app.run(debug=True)
# To: app.run(debug=True, port=5001)
```

### Import Errors

```powershell
# If "ModuleNotFoundError: No module named 'google'"
pip install --upgrade google-generativeai

# If "ModuleNotFoundError: No module named 'flask'"
pip install Flask

# For all package issues:
pip install -r requirements.txt --force-reinstall
```

---

## Performance Tips for Windows

### Reduce Load Time
```powershell
# Disable debug mode for faster startup
# In app.py, change:
# app.run(debug=True) 
# To:
# app.run(debug=False)
```

### Improve Database Speed
```powershell
# Use WAL mode for SQLite:
# Add to get_db_connection() in app.py:
# conn.execute("PRAGMA journal_mode=WAL")

# This makes writes faster on Windows
```

---

## Regular Maintenance on Windows

### Check Disk Space
```powershell
# Get available disk space
Get-Volume C: | Select-Object Size, SizeRemaining
```

### Monitor Database Size
```powershell
# Check database file size
(Get-Item "database/smartcart.db").Length / 1MB  # Shows size in MB

# If > 100 MB, consider archiving old chat messages
```

### View Recent Errors
```powershell
# Check Flask logs (in PowerShell where app is running)
# Look for red text with "ERROR:"

# Can also save logs to file:
# python app.py > logs.txt 2>&1
```

---

## Windows-Specific Settings

### Enable ANSI Colors in PowerShell

Add to profile (optional, for prettier output):
```powershell
$PSStyle.OutputRendering = "Ansi"
```

### Create Batch File for Easy Startup

Create file: `start_urbancart.bat`
```batch
@echo off
cd /d "c:\Users\madda\.vscode\UrbanCart-Ecommerce"
python app.py
pause
```

Double-click to start app!

---

## Common Windows Issues & Solutions

| Issue | Solution |
|-------|----------|
| Permission Denied | Run PowerShell as Administrator |
| File Not Found | Use full paths with backslashes |
| Long File Paths | Enable long paths: `Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1` |
| Antivirus Blocking | Add to antivirus whitelist: `database/smartcart.db` |
| Slow Performance | Disable Windows Defender Real-time scan temporarily |

---

## Backup Your Data

Create regular backups of chat data:

```powershell
# Copy database to backup folder
Copy-Item -Path "database/smartcart.db" -Destination "C:\Users\madda\Backups\smartcart_$(Get-Date -Format 'yyyy-MM-dd').db"

# Or use 7-Zip to compress
# Right-click smartcart.db → Add to archive
```

---

## Windows Terminal Setup (Optional)

For better development experience:

1. **Install Windows Terminal**
   - Open Microsoft Store
   - Search "Windows Terminal"
   - Click Install

2. **Set default profile to PowerShell**
   - Settings → Startup → Default profile

3. **Open multiple tabs**
   - Alt+Shift+Plus (+) to open new tab
   - Run Flask in one, SQLite queries in another

---

## Quick Navigation

Create shortcuts to project folder:

```powershell
# Create desktop shortcut
$Shell = New-Object -ComObject ("WScript.Shell")
$ShortCut = $Shell.CreateShortcut("$Home\Desktop\UrbanCart.lnk")
$ShortCut.TargetPath = "c:\Users\madda\.vscode\UrbanCart-Ecommerce"
$ShortCut.Save()

# Right-click shortcut → Open Command Line Here (or PowerShell)
```

---

## Update Dependencies on Windows

To keep packages up to date:

```powershell
# Check for outdated packages
pip list --outdated

# Update specific package
pip install --upgrade google-generativeai

# Update all packages
pip install -r requirements.txt --upgrade
```

---

## Uninstall/Reset (If Needed)

Complete reset of chat feature:

```powershell
# 1. Stop Flask (Ctrl+C in Flask PowerShell window)

# 2. Remove chat database tables:
python -c "
import sqlite3
conn = sqlite3.connect('database/smartcart.db')
cursor = conn.cursor()
cursor.execute('DROP TABLE IF EXISTS chat_messages')
cursor.execute('DROP TABLE IF EXISTS chat_sessions')
conn.commit()
print('Chat tables removed')
"

# 3. Clear all chats
# (run above step)

# 4. Recreate tables
python create_tables.py

# 5. Restart Flask
python app.py
```

---

## Next Steps

After successful setup:

1. ✅ Customize AI system prompt
2. ✅ Train support staff on chat
3. ✅ Monitor chat logs for improvements
4. ✅ Add more issue categories if needed
5. ✅ Set up automated backups

---

## Getting Help

If something goes wrong:

1. **Check browser console** (F12)
2. **Check Flask terminal** for error messages
3. **Run verify script**: `python verify_chat_setup.py`
4. **Review documentation**: `AI_CHAT_SETUP.md`
5. **Check config.py**: Verify API key is set

---

## Windows Command Cheat Sheet

```powershell
# Navigation
cd "c:\path\to\folder"          # Change directory
pwd                             # Print working directory
ls                              # List files

# Python
python --version                # Check Python version
pip install package_name        # Install package
pip list                        # List installed packages
python script.py               # Run script

# Database
python                         # Start Python REPL
sqlite3 database.db           # Open SQLite (if installed)

# PowerShell Specific
Get-Command python             # Find Python location
Get-ChildItem                 # List files (like ls)
Test-Path path/to/file        # Check if file exists
```

---

## Final Checklist Before Going Live

- [ ] API key added to config.py
- [ ] All packages installed (`pip install -r requirements.txt`)
- [ ] Database tables created (`python create_tables.py`)
- [ ] Chat tested locally and working
- [ ] Verification passed (`python verify_chat_setup.py`)
- [ ] Browser tested on desktop and mobile
- [ ] Error messages checked (F12)
- [ ] Database backup created
- [ ] System prompt customized
- [ ] Support team trained

✅ **You're ready to deploy!**

---

**Guide for**: Windows PowerShell
**Python**: 3.7+
**Date**: March 17, 2026
**Status**: ✅ Complete
