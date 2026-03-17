# AI Chat Support Assistant - Implementation Guide

## Overview
This guide explains the AI Chat Support Assistant feature that has been integrated into your UrbanCart e-commerce application. The system uses Google's Gemini AI to provide intelligent, context-aware customer support for payment and ordering issues.

## What Was Added

### 1. **Database Schema** (`create_tables.py`)
Two new tables have been created:

#### `chat_messages` Table
- Stores individual messages between users and the AI
- Tracks issue types and timestamps
- Links messages to users and sessions

#### `chat_sessions` Table
- Tracks chat sessions with status (active/closed)
- Stores issue type (payment, order, general)
- Maintains creation and update timestamps

### 2. **Backend API Routes** (`app.py`)

#### `/api/chat/init` (POST)
- Initializes a new chat session
- Creates session record in database
- Returns session_id for the conversation
- **Requires**: User to be logged in
- **Parameter**: `issue_type` (payment/order/general)

#### `/api/chat/send` (POST)
- Sends user message to AI
- Generates context-aware response using Gemini AI
- Uses user's recent order history for context
- Saves conversation to database
- **Parameters**: 
  - `message`: User's question/message
  - `session_id`: Chat session ID

#### `/api/chat/history` (GET)
- Retrieves chat history for a session or user
- Returns last 50 messages if no session specified
- **Parameters**: `session_id` (optional)

#### `/api/chat/end-session` (POST)
- Closes a chat session
- **Parameter**: `session_id`

### 3. **Frontend Components**

#### Chat Widget HTML (`templates/chat_widget.html`)
- Floating chat button in bottom-right corner
- Issue type selection menu (Payment, Order, General)
- Message display area with scrolling
- Input field with send button
- Only visible to logged-in users

#### Chat Styling (`static/css/chat.css`)
- Modern gradient design with purple theme
- Responsive layout (works on mobile & desktop)
- Smooth animations and transitions
- Custom scrollbar styling
- Hover effects and visual feedback

#### Chat JavaScript (`static/js/chat.js`)
- Handles chat widget interactions
- Manages API calls to backend
- Updates UI with messages
- Includes typing indicator animation
- XSS protection with HTML escaping

### 4. **Configuration** (`config.py`)
- Added Gemini API key configuration
- System prompt for AI behavior customization

### 5. **Dependencies** (`requirements.txt`)
Added:
- `google-generativeai==0.3.0` - Google Gemini API
- `python-dotenv==1.0.0` - Environment variable management

## Setup Instructions

### Step 1: Get Google Gemini API Key
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key" in Google AI Studio
4. Copy the API key

### Step 2: Update Configuration
1. Open `config.py`
2. Replace the placeholder API key with your actual key:
```python
GEMINI_API_KEY = "YOUR_ACTUAL_API_KEY_HERE"
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Create Database Tables
```bash
python create_tables.py
```

### Step 5: Run the Application
```bash
python app.py
```

## How Users Use the Chat

### Accessing the Chat
1. User logs in to UrbanCart
2. A floating chat button appears in the bottom-right corner
3. Clicking the button opens the chat widget

### Starting a Conversation
1. Select issue type:
   - **Payment Issues**: Payment failed, refund questions, invoice problems
   - **Order Problems**: Tracking, delays, cancellations, modifications
   - **General Inquiry**: Product questions, shipping, policies

2. The AI greets the user with a contextual welcome message

### Chat Features
- **Context-Aware**: AI considers recent orders and payment history
- **Real-time Response**: Instant AI-powered replies
- **Issue-Specific**: Responses tailored to issue type
- **Order History**: AI references customer's recent orders
- **Professional Support**: Escalation info for complex issues

### Chat History
- All conversations are saved to database
- Users can view past conversations
- Each chat session is tracked separately

## Customization Options

### Change AI System Prompt
Edit the `SUPPORT_SYSTEM_PROMPT` in `app.py` to modify AI behavior:

```python
SUPPORT_SYSTEM_PROMPT = """Your custom instructions here..."""
```

### Modify Chat Appearance
Edit `static/css/chat.css`:
- Colors: Change gradient in `.chat-header` and `.chat-toggle-btn`
- Size: Adjust width/height in `.chat-widget`
- Position: Modify `bottom` and `right` values

### Update Issue Categories
Edit `selectIssueType()` in `static/js/chat.js`:
```javascript
<button class="issue-btn" onclick="selectIssueType('new_type')">
    <span>New Category</span>
</button>
```

## Features & Capabilities

✅ **Smart AI Responses**
- Context-aware answers based on user history
- Automatic order and payment information inclusion
- Professional and empathetic tone

✅ **Session Management**
- Multiple independent chat sessions
- Session history storage
- Status tracking (active/closed)

✅ **Security**
- Only logged-in users can access
- XSS protection
- Session-based user verification

✅ **Responsive Design**
- Works on desktop and mobile
- Touch-friendly buttons and inputs
- Adaptive layout

✅ **User Experience**
- Smooth animations
- Real-time typing indicator
- Auto-scrolling to latest messages
- Profile picture fallback

## Database Schema

### chat_sessions
```sql
- session_id: Primary key
- user_id: Foreign key to users table
- issue_type: payment, order, or general
- status: active or closed
- created_at: Timestamp
- updated_at: Timestamp
```

### chat_messages
```sql
- message_id: Primary key
- user_id: Foreign key to users table
- user_message: Customer's message
- bot_response: AI's response
- issue_type: Type of issue discussed
- created_at: Timestamp
```

## API Documentation

### Example Requests

#### Initialize Chat
```bash
curl -X POST http://localhost:5000/api/chat/init \
  -H "Content-Type: application/json" \
  -b "session=your_session" \
  -d '{"issue_type": "payment"}'
```

#### Send Message
```bash
curl -X POST http://localhost:5000/api/chat/send \
  -H "Content-Type: application/json" \
  -b "session=your_session" \
  -d '{"message": "My payment failed", "session_id": 1}'
```

#### Get History
```bash
curl -X GET http://localhost:5000/api/chat/history?session_id=1 \
  -b "session=your_session"
```

## Troubleshooting

### Chat widget not showing
- Verify user is logged in
- Check browser console for JavaScript errors
- Ensure chat.css and chat.js are properly linked

### AI not responding
- Check if GEMINI_API_KEY is valid
- Verify internet connection
- Check if Google Gemini API is accessible
- Review API quota on Google AI Studio

### Database errors
- Run `python create_tables.py` to ensure tables exist
- Check database file at `database/smartcart.db`
- Verify SQLite permissions

### Styling issues
- Clear browser cache (Ctrl+Shift+Delete)
- Check if Font Awesome CDN is accessible
- Verify CSS file path in browser DevTools

## Future Enhancements

Potential improvements:
- [ ] Admin chat analytics dashboard
- [ ] Chat transcript export to PDF
- [ ] Multi-language support
- [ ] Chat rating/feedback system
- [ ] Live agent handoff capability
- [ ] Chatbot training on FAQs
- [ ] Voice input support
- [ ] Integration with ticketing system

## File Structure

```
├── app.py (Updated with chat routes)
├── config.py (Updated with Gemini API key)
├── requirements.txt (Updated with new packages)
├── create_tables.py (Updated with chat tables)
├── templates/
│   ├── base.html (Updated with chat includes)
│   └── chat_widget.html (NEW)
├── static/
│   ├── css/
│   │   └── chat.css (NEW)
│   └── js/
│       └── chat.js (NEW)
```

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review Google Gemini API documentation
3. Check browser console for errors (F12)
4. Review Flask logs for backend errors

## Notes

- Free Google Gemini API includes rate limits - monitor usage
- Ensure all dependencies are installed before running
- Keep API key secure - never commit it to version control
- Chat messages are stored in SQLite database for future reference
- All conversations require user authentication
