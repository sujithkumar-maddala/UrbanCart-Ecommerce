# ✅ AI Chat Setup Checklist

## Pre-Setup Check (5 minutes)
- [ ] Python 3.7+ installed: `python --version` 
- [ ] pip available: `pip --version`
- [ ] Internet connection working
- [ ] Can access https://makersuite.google.com/app/apikey

---

## Phase 1: Get API Key (5 minutes)

- [ ] Visit: https://makersuite.google.com/app/apikey
- [ ] Sign in with Google account
- [ ] Click "Create API Key"
- [ ] Copy full key (AIza...)
- [ ] **Store key securely** (don't share!)

---

## Phase 2: Configuration (5 minutes)

- [ ] Open: `config.py`
- [ ] Find: `GEMINI_API_KEY = "AIza..."`
- [ ] Replace with actual key
- [ ] Save file (Ctrl+S)
- [ ] ✅ Verify: Key starts with "AIza"

---

## Phase 3: Dependencies (5 minutes)

```powershell
cd "c:\Users\madda\.vscode\UrbanCart-Ecommerce"
pip install -r requirements.txt
```

- [ ] Installation starts
- [ ] Completes without errors
- [ ] No red text in console
- [ ] Completed message appears

---

## Phase 4: Database Setup (2 minutes)

```powershell
python create_tables.py
```

- [ ] Script runs without errors
- [ ] See message: "Tables created successfully!"
- [ ] File exists: `database/smartcart.db`
- [ ] Can verify: `Test-Path "database/smartcart.db"`

---

## Phase 5: Verification (3 minutes)

```powershell
python verify_chat_setup.py
```

- [ ] All checks show ✓ (green)
- [ ] No ✗ (red) marks
- [ ] Output shows "All checks passed"

---

## Phase 6: Start Application (1 minute)

```powershell
python app.py
```

- [ ] Flask starts without errors
- [ ] See: `Running on http://127.0.0.1:5000`
- [ ] See: `Press CTRL+C to quit`
- [ ] Keep this window open!

---

## Phase 7: Test Chat (5 minutes)

- [ ] Open browser: http://localhost:5000
- [ ] **Register** a new account OR **Login** to existing
- [ ] Look in **bottom-right corner** for purple chat button
- [ ] **Click the chat button**
- [ ] Chat widget opens
- [ ] Select **Payment Issues** (or other)
- [ ] Type test message: `"My payment failed"`
- [ ] **Press Enter** to send
- [ ] **Wait 2-5 seconds** for AI response
- [ ] ✅ See bot response appear

---

## Phase 8: Post-Setup Verification

### Check Files Exist
- [ ] `templates/chat_widget.html` exists
- [ ] `static/css/chat.css` exists
- [ ] `static/js/chat.js` exists
- [ ] `database/smartcart.db` exists

### Check Database Tables
```powershell
python -c "import sqlite3; conn = sqlite3.connect('database/smartcart.db'); cursor = conn.cursor(); cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"'); print([t[0] for t in cursor.fetchall()])"
```
- [ ] Output includes: `chat_messages`
- [ ] Output includes: `chat_sessions`

### Check Configuration
- [ ] `config.py` has real API key (not placeholder)
- [ ] `base.html` includes chat CSS
- [ ] `base.html` includes chat JS

---

## Troubleshooting Checklist

### If Chat Widget Not Showing
- [ ] User is logged in (check navbar)
- [ ] Browser cached cleared (Ctrl+Shift+Delete)
- [ ] Console checked for errors (F12)
- [ ] Font Awesome CDN accessible
- [ ] base.html has chat includes

### If AI Not Responding
- [ ] API key is valid and real (not placeholder)
- [ ] Internet connection working
- [ ] Check Flask console for errors
- [ ] Verify: `python verify_chat_setup.py`
- [ ] Try: `pip install --upgrade google-generativeai`

### If Database Error
- [ ] `database/smartcart.db` file exists
- [ ] Run: `python create_tables.py` again
- [ ] Check file permissions
- [ ] Try: `Test-Path "database/smartcart.db"`

### If Import Error
- [ ] Run: `pip install -r requirements.txt`
- [ ] Try: `pip install google-generativeai --upgrade`
- [ ] Check: `pip list | findstr google`
- [ ] Verify: Python can import: `python -c "import google.generativeai"`

---

## First Time Using Chat - Quick Test

**Scenario 1: Payment Issue**
- [ ] Select "Payment Issues"
- [ ] Ask: "My payment was declined, what should I do?"
- [ ] Verify AI suggests checking card/contacting support

**Scenario 2: Order Issue**
- [ ] Select "Order Problems"
- [ ] Ask: "Where is my order?"
- [ ] Verify AI asks for order details

**Scenario 3: General Question**
- [ ] Select "General Inquiry"
- [ ] Ask: "Do you have size 10 shoes?"
- [ ] Verify AI responds helpfully

---

## Configuration Customization (Optional)

- [ ] Customize AI tone in `app.py` (SUPPORT_SYSTEM_PROMPT)
- [ ] Change colors in `static/css/chat.css`
- [ ] Modify position in `static/css/chat.css`
- [ ] Update issue types in `static/js/chat.js`

---

## Backup & Maintenance

- [ ] Database backed up: `Copy-Item database/smartcart.db ...`
- [ ] Chat logs reviewed
- [ ] Performance checked
- [ ] Error log cleared
- [ ] API quota monitored

---

## Deployment Checklist

Before going to production:

- [ ] All tests passed locally
- [ ] Database verified
- [ ] API key validated
- [ ] Backup created
- [ ] Support team notified
- [ ] Monitoring set up
- [ ] Error logging configured
- [ ] Performance tested
- [ ] Mobile tested
- [ ] Security review done

---

## Important Notes

🔐 **Security**
- [ ] Never share API key
- [ ] Keep config.py secure
- [ ] Don't commit secrets to Git

⚠️ **API Limits**
- [ ] Monitor Google Gemini API quotas
- [ ] Free tier has rate limits
- [ ] Check usage: https://makersuite.google.com/app/monitoring

📊 **Data**
- [ ] Chat data stored in SQLite
- [ ] Regularly backup database
- [ ] Review chat logs for improvements

---

## Quick Commands Reference

```powershell
# Check everything
python verify_chat_setup.py

# Create tables
python create_tables.py

# Start app
python app.py

# Check Python
python --version

# Install packages
pip install -r requirements.txt

# List installed packages
pip list

# Clear cache (Windows)
# Settings → Apps → Delete app cache
# Or in browser: Ctrl+Shift+Delete
```

---

## Files Created/Modified Summary

**New Files (7)**
- `templates/chat_widget.html`
- `static/css/chat.css`
- `static/js/chat.js`
- `verify_chat_setup.py`
- `AI_CHAT_SETUP.md`
- `CHAT_IMPLEMENTATION_SUMMARY.md`
- `CHAT_QUICK_REFERENCE.md`

**Modified Files (5)**
- `app.py` (+5 routes)
- `config.py` (+API key)
- `requirements.txt` (+2 packages)
- `create_tables.py` (+2 tables)
- `templates/base.html` (+includes)

---

## Success Indicators

✅ All of these should be true:
- [ ] Chat button visible after login
- [ ] Chat widget opens on click
- [ ] Issue types selectable
- [ ] Messages send successfully
- [ ] AI responses appear in 2-5 seconds
- [ ] No red errors in browser console
- [ ] No red errors in Flask terminal
- [ ] Database tables exist
- [ ] All files in place

---

## Directory Structure (After Setup)

```
UrbanCart-Ecommerce/
├── app.py                          ✅ Modified
├── config.py                       ✅ Modified (+ API key)
├── create_tables.py                ✅ Modified (+ tables)
├── requirements.txt                ✅ Modified (+ packages)
├── verify_chat_setup.py            ✅ NEW
├── AI_CHAT_SETUP.md               ✅ NEW
├── CHAT_IMPLEMENTATION_SUMMARY.md ✅ NEW
├── CHAT_QUICK_REFERENCE.md        ✅ NEW
├── CODE_CHANGES_REFERENCE.md      ✅ NEW
├── WINDOWS_DEPLOYMENT_GUIDE.md    ✅ NEW
├── database/
│   └── smartcart.db               ✅ Tables updated
├── templates/
│   ├── base.html                  ✅ Modified
│   └── chat_widget.html           ✅ NEW
├── static/
│   ├── css/
│   │   └── chat.css               ✅ NEW
│   └── js/
│       └── chat.js                ✅ NEW
└── ...other files
```

---

## When Something Goes Wrong

1. **Read error message carefully**
2. **Check Flask console** (where app is running)
3. **Check browser console** (F12)
4. **Run verification**: `python verify_chat_setup.py`
5. **Review logs** in error message
6. **Check documentation**: Refer to guides
7. **Try restart**: Stop and start Flask again

---

## Timeline Estimate

| Phase | Time | Status |
|-------|------|--------|
| API Key | 5 min | ⏳ |
| Config | 5 min | ⏳ |
| Dependencies | 5 min | ⏳ |
| Database | 2 min | ⏳ |
| Verification | 3 min | ⏳ |
| Start App | 1 min | ⏳ |
| Test Chat | 5 min | ⏳ |
| **TOTAL** | **~25 min** | ⏳ |

---

## Key Contacts/Resources

**Documentation**
- `AI_CHAT_SETUP.md` - Full guide
- `WINDOWS_DEPLOYMENT_GUIDE.md` - Windows steps
- `CHAT_QUICK_REFERENCE.md` - Quick ref

**External Resources**
- Google Gemini API: https://ai.google.dev/
- Flask Docs: https://flask.palletsprojects.com/
- SQLite: https://www.sqlite.org/

---

## Final Sign-Off

When ALL checkboxes are checked:

✅ **Your AI Chat is ready to use!**

- User can access chat widget
- AI responds intelligently
- Database stores conversations
- System is production-ready
- Monitoring is in place

---

**Print this checklist and keep it handy!**

**Setup Date**: _____________
**Completed By**: _____________
**Notes**: _________________________________________________________________

---

**Version 1.0** | **March 17, 2026** | **Status: ✅ Ready**
