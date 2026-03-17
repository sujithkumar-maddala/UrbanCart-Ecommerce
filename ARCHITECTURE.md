# AI Chat System Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    USER BROWSER                             │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Chat Widget (HTML/CSS/JS)             │   │
│  │                                                      │   │
│  │  ┌──────────────────────────────────────────────┐  │   │
│  │  │  [CHAT BUTTON] → [ISSUE SELECTION]          │  │   │
│  │  │                   - Payment Issues           │  │   │
│  │  │                   - Order Problems           │  │   │
│  │  │                   - General                  │  │   │
│  │  └──────────────────────────────────────────────┘  │   │
│  │                         ↓                           │   │
│  │  ┌──────────────────────────────────────────────┐  │   │
│  │  │  [CHAT MESSAGES DISPLAY AREA]                │  │   │
│  │  │  ├─ Bot: "How can I help?"                   │  │   │
│  │  │  ├─ User: "My payment failed"                │  │   │
│  │  │  ├─ Bot: "Try this..."                       │  │   │
│  │  │  └─ [TYPING INDICATOR]                       │  │   │
│  │  └──────────────────────────────────────────────┘  │   │
│  │                         ↓                           │   │
│  │  ┌──────────────────────────────────────────────┐  │   │
│  │  │  [MESSAGE INPUT] [SEND BUTTON]               │  │   │
│  │  │  Type your question...                        │  │   │
│  │  └──────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────┘   │
│                         ↓                                   │
│                    (JavaScript)                             │
└─────────────────────────────────────────────────────────────┘
                          ↓
                   API Calls (JSON)
                    ↓        ↓
        ┌───────────────────────────┐
        │    Flask Backend (Python)  │
        │                            │
        │  Instance: app.py          │
        └───────────────────────────┘
              ↓              ↓              ↓
        ┌─────────────┬────────────────┬──────────────┐
        ↓             ↓                ↓              ↓
    /api/chat    /api/chat      /api/chat/     /api/chat/
    /init        /send          history        end-session
        │             │                │              │
        └─────────────┼────────────────┴──────────────┘
                      ↓
            ┌──────────────────────┐
            │  Session Management  │
            │  Context Retrieval   │
            │  Data Validation     │
            └──────────────────────┘
                      ↓
        ┌─────────────────────────────┐
        │  Google Gemini AI API       │
        │  (Cloud - Internet)         │
        │                             │
        │  Model: gemini-pro          │
        │  • System Prompt            │
        │  • User Message + Context   │
        │  • Generates Response       │
        └─────────────────────────────┘
        ↑                             ▼
        │        (AI Response)        │
        │                             │
        └─────────────────────────────┘
                      ↓
        ┌─────────────────────────────┐
        │   Database (SQLite)         │
        │   database/smartcart.db     │
        │                             │
        │  ┌──────────────────────┐   │
        │  │ chat_sessions table  │   │
        │  │ • session_id         │   │
        │  │ • user_id            │   │
        │  │ • issue_type         │   │
        │  │ • status             │   │
        │  │ • timestamps         │   │
        │  └──────────────────────┘   │
        │                             │
        │  ┌──────────────────────┐   │
        │  │ chat_messages table  │   │
        │  │ • message_id         │   │
        │  │ • user_id            │   │
        │  │ • user_message       │   │
        │  │ • bot_response       │   │
        │  │ • issue_type         │   │
        │  │ • created_at         │   │
        │  └──────────────────────┘   │
        │                             │
        │  ┌──────────────────────┐   │
        │  │ users table (ref)    │   │
        │  │ • user_id            │   │
        │  │ • email              │   │
        │  │ • name               │   │
        │  │ • orders             │   │
        │  └──────────────────────┘   │
        └─────────────────────────────┘
```

---

## Data Flow Sequence

```
1. USER INTERACTION
   └─> User clicks chat button
       └─> JavaScript: toggleChatWidget()

2. ISSUE SELECTION
   └─> User selects "Payment Issues"
       └─> JavaScript: selectIssueType('payment')
           └─> API: POST /api/chat/init
               └─> Args: {issue_type: 'payment'}

3. BACKEND PROCESSING (init)
   └─> Flask validates user authentication
   └─> Creates chat_sessions record
   └─> Returns: session_id

4. USER SENDS MESSAGE
   └─> User types: "My payment failed"
   └─> Pressed Enter key
       └─> JavaScript: sendChatMessage()
           └─> API: POST /api/chat/send
               └─> Args: {
                     message: "My payment failed",
                     session_id: 1
                   }

5. BACKEND PROCESSING (send)
   └─> Flask validates user & session
   └─> Retrieves user's recent orders from DB
   └─> Builds context:
       │  • Issue type: payment
       │  • Recent orders: [...]
       │  • Order statuses: [...]
   └─> Creates prompt:
       │  SYSTEM_PROMPT + context + user_message
   └─> Sends to Google Gemini API
       │  with: genai.GenerativeModel('gemini-pro')
       │
       └─> GEMINI API PROCESSES
           │  • Reads system prompt
           │  • Analyzes user message
           │  • Considers context (order history)
           │  • Generates professional response
           │
           └─> Returns: "Try updating your card..."

6. RESPONSE HANDLING
   └─> Backend saves to chat_messages table
   └─> Returns JSON response to frontend:
       {
         "message": "Try updating your card...",
         "status": "success",
         "timestamp": "2026-03-17T10:30:45"
       }

7. UI UPDATE
   └─> JavaScript receives response
   └─> Hides typing indicator
   └─> Displays bot message
   └─> Scrolls to latest message
   └─> Re-enables input field
   └─> User ready for next question

8. SESSION PERSISTENCE
   └─> All messages stored in database
   └─> Session remains active
   └─> User can chat multiple times
   └─> Or click close to end session
       └─> API: POST /api/chat/end-session
           └─> Updates status: 'closed'
```

---

## File Structure

```
UrbanCart-Ecommerce/
│
├── 📄 app.py ⭐ MAIN APP
│   ├─ +Import:  google.generativeai
│   ├─ +Config:  Gemini API setup
│   ├─ +Routes:  /api/chat/* (4 endpoints)
│   └─ +Models:  AI context building
│
├── 📄 config.py ⭐ CONFIGURATION
│   └─ +Setting: GEMINI_API_KEY = "..."
│
├── 📄 create_tables.py ⭐ DATABASE
│   ├─ +Table: chat_sessions
│   └─ +Table: chat_messages
│
├── 📄 requirements.txt ⭐ DEPENDENCIES
│   ├─ +Package: google-generativeai
│   └─ +Package: python-dotenv
│
├── 📁 templates/
│   ├── base.html ⭐ MODIFIED
│   │   ├─ +Link: chat.css
│   │   ├─ +Link: Font Awesome
│   │   ├─ +Include: chat_widget.html
│   │   └─ +Script: chat.js
│   │
│   └── chat_widget.html ⭐ NEW
│       ├─ Chat button
│       ├─ Chat widget container
│       ├─ Issue type selection
│       ├─ Message display area
│       └─ Input & send button
│
├── 📁 static/
│   ├── css/
│   │   └── chat.css ⭐ NEW
│   │       ├─ Widget styling
│   │       ├─ Responsive design
│   │       ├─ Animations
│   │       └─ Mobile optimization
│   │
│   └── js/
│       └── chat.js ⭐ NEW
│           ├─ Chat initialization
│           ├─ Message handling
│           ├─ API communication
│           ├─ UI updates
│           └─ Session management
│
├── 📁 database/
│   └── smartcart.db (SQLite)
│       ├─ chat_sessions table
│       ├─ chat_messages table
│       └─ users table (reference)
│
└── 📄 Documentation Files
    ├─ GETTING_STARTED.md
    ├─ SETUP_CHECKLIST.md
    ├─ AI_CHAT_SETUP.md
    ├─ WINDOWS_DEPLOYMENT_GUIDE.md
    ├─ CHAT_IMPLEMENTATION_SUMMARY.md
    ├─ CHAT_QUICK_REFERENCE.md
    ├─ CODE_CHANGES_REFERENCE.md
    └─ ARCHITECTURE.md (this file)
```

---

## API Endpoint Architecture

```
┌────────────────────────────────────────────────────────┐
│ Chat API Endpoints                                      │
├────────────────────────────────────────────────────────┤
│                                                         │
│ 1. POST /api/chat/init                                 │
│    ├─ Requires: User login                             │
│    ├─ Body: {issue_type: 'payment'|'order'|'general'}  │
│    ├─ Returns: {session_id, status}                    │
│    └─ Action: Create chat_sessions record              │
│                                                         │
│ 2. POST /api/chat/send                                 │
│    ├─ Requires: User login + session_id                │
│    ├─ Body: {message: "...", session_id: 1}            │
│    ├─ Processing:                                      │
│    │  ├─ Validate session ownership                    │
│    │  ├─ Get user's order context                      │
│    │  ├─ Build AI prompt with context                  │
│    │  ├─ Call Gemini API                               │
│    │  ├─ Save to chat_messages                         │
│    │  └─ Return response                               │
│    ├─ Returns: {message, status, timestamp}            │
│    └─ Time: 2-5 seconds (AI processing)                │
│                                                         │
│ 3. GET /api/chat/history                               │
│    ├─ Requires: User login                             │
│    ├─ Params: ?session_id=1 (optional)                 │
│    ├─ Returns: {messages[], status}                    │
│    └─ Action: Retrieve past conversations              │
│                                                         │
│ 4. POST /api/chat/end-session                          │
│    ├─ Requires: User login                             │
│    ├─ Body: {session_id: 1}                            │
│    ├─ Returns: {status}                                │
│    └─ Action: Mark session as closed                   │
│                                                         │
└────────────────────────────────────────────────────────┘
```

---

## Authentication & Security Flow

```
┌─────────────────────────────────────────┐
│ User Logs In                             │
├─────────────────────────────────────────┤
│ • Password verified with bcrypt         │
│ • session['user_id'] set                │
│ • Chat button becomes visible           │
└─────────────────────────────────────────┘
           │
           ↓
┌─────────────────────────────────────────┐
│ API Call Made                            │
├─────────────────────────────────────────┤
│ Browser sends: session cookie           │
│ Flask receives: session data            │
└─────────────────────────────────────────┘
           │
           ↓
┌─────────────────────────────────────────┐
│ Validation in Flask                     │
├─────────────────────────────────────────┤
│ if 'user_id' not in session:            │
│    return error 401                     │
│ else:                                   │
│    get user_id = session['user_id']     │
│    proceed with request                 │
└─────────────────────────────────────────┘
           │
           ↓
┌─────────────────────────────────────────┐
│ Database Query                          │
├─────────────────────────────────────────┤
│ WHERE user_id = ?  (parameterized)      │
│ Prevents SQL injection ✅               │
│ Prevents user data leakage ✅           │
└─────────────────────────────────────────┘
           │
           ↓
┌─────────────────────────────────────────┐
│ Frontend Processing                     │
├─────────────────────────────────────────┤
│ escapeHtml(response) ✅                 │
│ Prevents XSS attacks                    │
└─────────────────────────────────────────┘
```

---

## Database Schema Relationships

```sql
                    users
                      │
            ┌─────────┼─────────┐
            │         │         │
         user_id      │         │
            │         │         │
            ↓         ↓         ↓
        chat_sessions │    chat_messages
        (session_id)  │    (message_id)
            │         │         │
            │ ← FK ───┘         │
            │                   │
            └──────────← FK ────┘
                    user_id

chat_sessions:
  session_id → PRIMARY KEY
  user_id → FOREIGN KEY (users.user_id)
  issue_type → TEXT ('payment'/'order'/'general')
  status → TEXT ('active'/'closed')
  created_at → TIMESTAMP
  updated_at → TIMESTAMP

chat_messages:
  message_id → PRIMARY KEY
  user_id → FOREIGN KEY (users.user_id)
  user_message → TEXT
  bot_response → TEXT
  issue_type → TEXT
  created_at → TIMESTAMP
```

---

## Component Interaction

```
┌─────────────────────────────────────────────────────────┐
│ Browser (Frontend)                                       │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │ chat.js                                          │   │
│  │ • Event handlers                                 │   │
│  │ • API communication                              │   │
│  │ • UI updates                                     │   │
│  │ • Session management                             │   │
│  └──────────────────────────────────────────────────┘  │
│         ↑                                  ↓            │
│         │                                  │            │
│  ┌──────────────────────────────────────────────────┐  │
│  │ chat.css                                         │   │
│  │ • Styling                                        │   │
│  │ • Animations                                     │   │
│  │ • Responsive layout                              │   │
│  └──────────────────────────────────────────────────┘  │
│         ↑                                  ↓            │
│         │                                  │            │
│  ┌──────────────────────────────────────────────────┐  │
│  │ chat_widget.html                                 │   │
│  │ • HTML structure                                 │   │
│  │ • Semantic markup                                │   │
│  │ • Accessibility                                  │   │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
└─────────────────────────────────────────────────────────┘
           ↑            JSON              ↓
           │          (POST/GET)          │
    ┌──────────────────────────────────────────────────┐
    │ Backend (app.py)                                 │
    │                                                  │
    │  Routes Handler:                                 │
    │  /api/chat/init       → createSession()         │
    │  /api/chat/send       → processMessage()        │
    │  /api/chat/history    → getHistory()            │
    │  /api/chat/end        → endSession()            │
    │                                                  │
    │  Helper Functions:                               │
    │  • Authentication check                          │
    │  • Context building                              │
    │  • API communication                             │
    │  • Error handling                                │
    └──────────────────────────────────────────────────┘
           ↑                              ↓
           │                              │
    ┌──────────────────────────────────────────────────┐
    │ Database & AI Services                           │
    │                                                  │
    │ • SQLite (orders, users, chats)                 │
    │ • Google Gemini API (AI responses)              │
    │                                                  │
    └──────────────────────────────────────────────────┘
```

---

## Configuration & Customization Points

```
┌─────────────────────────────────────────────────────┐
│ Customization                                        │
├─────────────────────────────────────────────────────┤
│                                                      │
│ 1. AI Behavior (app.py)                             │
│    └─> SUPPORT_SYSTEM_PROMPT = "..."               │
│        • Tone & personality                         │
│        • Support guidelines                         │
│        • Escalation rules                           │
│                                                      │
│ 2. Visual Design (static/css/chat.css)              │
│    └─> Colors, sizes, positions                    │
│        • .chat-header { background: ... }          │
│        • .chat-widget { width: ... height: ... }   │
│        • .chat-toggle-btn { bottom: right: ... }   │
│                                                      │
│ 3. Issue Categories (static/js/chat.js)            │
│    └─> Issue type buttons & labels                 │
│        • selectIssueType() function                 │
│        • Issue type selection UI                    │
│                                                      │
│ 4. API Key (config.py)                              │
│    └─> GEMINI_API_KEY = "..."                      │
│        • Authentication with Google                 │
│        • API access & quotas                        │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────┐
│ Development → Production                         │
├─────────────────────────────────────────────────┤
│                                                  │
│ Local Machine (Windows)                          │
│ ├─ python app.py                                │
│ ├─ Port: 5000                                   │
│ ├─ Database: database/smartcart.db              │
│ ├─ Debug: ON                                    │
│ └─ Status: Testing                              │
│                                                  │
│ ↓                                                │
│ [Verify with verify_chat_setup.py]              │
│                                                  │
│ ↓                                                │
│                                                  │
│ Production Server                                │
│ ├─ python app.py (production server)            │
│ ├─ Port: 80/443 (public)                        │
│ ├─ Database: persistent backup                  │
│ ├─ Debug: OFF                                   │
│ └─ Status: Live                                 │
│                                                  │
│ ↓                                                │
│ [Monitor & maintain]                            │
│                                                  │
└─────────────────────────────────────────────────┘
```

---

## Summary

**Architecture Type**: Microservices-inspired
**Frontend**: Vanilla JavaScript + HTML/CSS
**Backend**: Flask (Python)
**AI**: Google Gemini API
**Database**: SQLite
**Authentication**: Session-based
**Security**: XSS protection + SQL injection prevention
**Scalability**: Handles multiple concurrent chats
**Monitoring**: Database logging + error tracking

---

*Architecture Documentation v1.0*
*Last Updated: March 17, 2026*
