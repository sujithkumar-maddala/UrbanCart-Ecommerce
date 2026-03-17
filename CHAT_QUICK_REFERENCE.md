# AI Chat - Quick Reference Card

## 🎯 In 60 Seconds

1. **Get API Key**: https://makersuite.google.com/app/apikey
2. **Add to config.py**: `GEMINI_API_KEY = "YOUR_KEY"`
3. **Install packages**: `pip install -r requirements.txt`
4. **Create tables**: `python create_tables.py`
5. **Run app**: `python app.py`
6. **Test**: Login → Click chat button → Try it!

---

## 📂 New Files

| File | Purpose |
|------|---------|
| `templates/chat_widget.html` | Chat UI |
| `static/css/chat.css` | Chat styling |
| `static/js/chat.js` | Chat logic |
| `verify_chat_setup.py` | Verification script |

## 🔧 Modified Files

| File | Changes |
|------|---------|
| `app.py` | +4 API routes |
| `config.py` | +Gemini API key |
| `requirements.txt` | +2 packages |
| `create_tables.py` | +2 tables |
| `base.html` | +Chat includes |

---

## 🚀 Deployment Checklist

- [ ] Add Gemini API key to `config.py`
- [ ] Run `pip install -r requirements.txt`
- [ ] Run `python create_tables.py`
- [ ] Start app with `python app.py`
- [ ] Login and test chat
- [ ] Verify database tables created
- [ ] Check browser console for errors

---

## 📊 Database Tables

```
chat_sessions
├── session_id (PK)
├── user_id (FK)
├── issue_type (payment/order/general)
├── status (active/closed)
└── created_at, updated_at

chat_messages
├── message_id (PK)
├── user_id (FK)
├── user_message
├── bot_response
├── issue_type
└── created_at
```

---

## 🔌 API Endpoints

```
POST /api/chat/init
  → Start chat session
  ← {session_id, status}

POST /api/chat/send
  → Send message
  ← {message, status, timestamp}

GET /api/chat/history
  → Get chat history
  ← {messages[], status}

POST /api/chat/end-session
  → End chat
  ← {status}
```

---

## 🎨 Customization

### Colors
Edit `static/css/chat.css`:
```css
.chat-header {
    background: linear-gradient(135deg, #YOUR_COLOR1, #YOUR_COLOR2);
}
```

### AI Behavior
Edit `app.py`:
```python
SUPPORT_SYSTEM_PROMPT = """Your custom instructions here"""
```

### Position
Edit `static/css/chat.css`:
```css
.chat-toggle-btn {
    bottom: 30px;  /* Distance from bottom */
    right: 30px;   /* Distance from right */
}
```

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| Chat not visible | Check if logged in, clear cache |
| AI not responding | Verify API key, check internet |
| Database error | Run `python create_tables.py` |
| Styling broken | Check if Font Awesome CDN works |
| Import error | Run `pip install google-generativeai` |

---

## 📞 Support Flow

User Issue → AI Chat Response → Resolution

If unresolved → "Please contact support@urbancart.com"

---

## 🔐 Security

- ✅ Only logged-in users can chat
- ✅ API key never exposed to frontend
- ✅ XSS protection enabled
- ✅ SQL injection prevention
- ✅ Session-based access control

---

## 📈 Usage Stats

Track in database:
- Total conversations
- Average response time
- Issue type distribution
- User satisfaction (can add)
- Peak usage hours

Query example:
```sql
SELECT issue_type, COUNT(*) 
FROM chat_sessions 
GROUP BY issue_type;
```

---

## 🎓 Customize System Prompt

Current (in `app.py`):
```python
"""You are a helpful e-commerce customer support assistant...
Rules: Be professional, friendly, empathetic...
Provide clear, concise solutions..."""
```

Change to match your support style!

---

## 🌐 Supported Browsers

✅ Chrome, Edge, Firefox, Safari
✅ Mobile browsers
✅ Tablet browsers

---

## 📦 Dependencies Added

```
google-generativeai==0.3.0
python-dotenv==1.0.0
```

Existing dependencies used:
- Flask (web framework)
- SQLite3 (database)
- Razorpay (payments)
- bcrypt (security)

---

## 🎯 Issue Types

When starting chat, users can select:

| Type | Best For |
|------|----------|
| **Payment Issues** | Card declined, refund questions, invoice |
| **Order Problems** | Tracking, delays, cancellations |
| **General** | Product info, shipping, policies |

---

## 💡 Tips

1. **Test with real scenarios** before deploying
2. **Monitor API quotas** on Google AI Studio
3. **Backup database** regularly
4. **Review chat logs** for improvement insights
5. **Update system prompt** based on common questions

---

## 📝 Configuration File

`config.py` should have:
```python
# Email settings (existing)
MAIL_SERVER = "..."
MAIL_PORT = ...
...

# Razorpay (existing)
RAZORPAY_KEY_ID = "..."
RAZORPAY_KEY_SECRET = "..."

# Gemini AI (NEW - add this)
GEMINI_API_KEY = "YOUR_API_KEY_HERE"
```

---

## ✨ Key Features

✅ AI-Powered Responses
✅ Context-Aware (uses order history)
✅ 24/7 Availability
✅ Mobile Responsive
✅ Database Persistence
✅ Professional UI/UX
✅ Easy Customization
✅ Secure & Protected

---

## 🚀 Next Steps After Setup

1. Customize system prompt for your brand
2. Train staff on support responses
3. Monitor chat metrics
4. Update FAQs based on common issues
5. Consider adding rating system
6. Plan multi-language support

---

**Version**: 1.0 | **Date**: March 17, 2026 | **Status**: Ready
