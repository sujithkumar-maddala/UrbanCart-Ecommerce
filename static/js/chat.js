// AI Chat Widget JavaScript

let chatSessionId = null;
let currentIssueType = null;
let chatHistory = [];

// Initialize chat on page load
document.addEventListener('DOMContentLoaded', function() {
    // Font Awesome needs to be included in base.html
    console.log('Chat widget initialized');
});

// Toggle chat widget visibility
function toggleChatWidget() {
    const widget = document.getElementById('chat-widget');
    const isHidden = widget.style.display === 'none';
    
    if (isHidden) {
        widget.style.display = 'flex';
    } else {
        closeChatWidget();
    }
}

// Close chat widget
function closeChatWidget() {
    const widget = document.getElementById('chat-widget');
    widget.style.display = 'none';
    
    // End session if active
    if (chatSessionId) {
        endChatSession();
    }
}

// Select issue type and initialize chat
function selectIssueType(issueType) {
    console.log('Issue type selected:', issueType);
    currentIssueType = issueType;
    
    // Initialize chat session
    fetch('/api/chat/init', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            issue_type: issueType
        })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Init response:', data);
        if (data.status === 'success') {
            chatSessionId = data.session_id;
            console.log('Chat session created:', chatSessionId);
            
            // Show chat area and hide issue type selection
            document.getElementById('issue-type-selection').style.display = 'none';
            document.getElementById('chat-area').style.display = 'flex';
            
            // Force show input and button
            const input = document.getElementById('message-input');
            const sendBtn = document.getElementById('send-btn');
            input.style.display = 'block';
            input.style.visibility = 'visible';
            sendBtn.style.display = 'flex';
            sendBtn.style.visibility = 'visible';
            
            console.log('Input field displayed:', input.style.display);
            console.log('Send button displayed:', sendBtn.style.display);
            
            // Focus on input
            setTimeout(() => {
                input.focus();
                console.log('Input focused');
            }, 100);
            
            // Add welcome message based on issue type
            addBotMessage(getWelcomeMessage(issueType));
        } else {
            console.error('Init failed:', data);
            addBotMessage('Sorry, there was an error. Please try again.');
        }
    })
    .catch(error => {
        console.error('Error initializing chat:', error);
        addBotMessage('Sorry, I could not initialize the chat. Please try again or contact support@urbancart.com');
    });
}

// Get welcome message based on issue type
function getWelcomeMessage(issueType) {
    const messages = {
        'payment': 'I\'m here to help with your payment issues. What seems to be the problem? 💳',
        'order': 'Let\'s resolve your order issue. Can you tell me what\'s happening? 📦',
        'general': 'I\'m ready to help! What can I assist you with today? 😊'
    };
    return messages[issueType] || messages['general'];
}

// Handle message input keypress
function handleMessageKeypress(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendChatMessage();
    }
}

// Send chat message
function sendChatMessage() {
    const messageInput = document.getElementById('message-input');
    const message = messageInput.value.trim();
    
    console.log('Send message called. Message:', message, 'Session ID:', chatSessionId);
    
    if (!message) {
        console.warn('Empty message');
        return;
    }
    
    if (!chatSessionId) {
        console.warn('No chat session ID');
        addBotMessage('Please select an issue type first.');
        return;
    }
    
    // Clear input
    messageInput.value = '';
    
    // Add user message to UI
    addUserMessage(message);
    
    // Show typing indicator
    showTypingIndicator();
    
    console.log('Sending message to backend...');
    
    // Send message to backend
    fetch('/api/chat/send', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: message,
            session_id: chatSessionId
        })
    })
    .then(response => {
        console.log('Response status:', response.status);
        return response.json();
    })
    .then(data => {
        console.log('Response data:', data);
        hideTypingIndicator();
        
        if (data.status === 'success') {
            addBotMessage(data.message);
            chatHistory.push({
                user: message,
                bot: data.message,
                timestamp: data.timestamp
            });
        } else if (data.error) {
            console.error('API error:', data.error);
            addBotMessage(`Error: ${data.error}. Make sure your Gemini API key is configured in config.py`);
        } else {
            addBotMessage('Sorry, I encountered an error. Please try again or check the browser console for details.');
        }
    })
    .catch(error => {
        hideTypingIndicator();
        console.error('Network error sending message:', error);
        addBotMessage('Network error. Please check: 1) Your internet connection 2) Your Gemini API key is set in config.py 3) Flask server is running');
    });
}

// Add user message to chat
function addUserMessage(message) {
    const container = document.getElementById('messages-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message user-message';
    messageDiv.innerHTML = `<p>${escapeHtml(message)}</p>`;
    container.appendChild(messageDiv);
    
    // Scroll to bottom
    setTimeout(() => {
        container.scrollTop = container.scrollHeight;
    }, 0);
}

// Add bot message to chat
function addBotMessage(message) {
    const container = document.getElementById('messages-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message bot-message';
    messageDiv.innerHTML = `<p>${escapeHtml(message)}</p>`;
    container.appendChild(messageDiv);
    
    // Scroll to bottom
    setTimeout(() => {
        container.scrollTop = container.scrollHeight;
    }, 0);
}

// Show typing indicator
function showTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'flex';
}

// Hide typing indicator
function hideTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    indicator.style.display = 'none';
}

// End chat session
function endChatSession() {
    if (!chatSessionId) return;
    
    fetch('/api/chat/end-session', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            session_id: chatSessionId
        })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Chat session ended');
    })
    .catch(error => {
        console.error('Error ending session:', error);
    });
}

// Load chat history
function loadChatHistory() {
    if (!chatSessionId) return;
    
    fetch(`/api/chat/history?session_id=${chatSessionId}`)
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            chatHistory = data.messages;
            
            // Clear and rebuild messages
            const container = document.getElementById('messages-container');
            container.innerHTML = '';
            
            chatHistory.forEach(msg => {
                addUserMessage(msg.user);
                addBotMessage(msg.bot);
            });
        }
    })
    .catch(error => {
        console.error('Error loading history:', error);
    });
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Export functions for global access
window.toggleChatWidget = toggleChatWidget;
window.closeChatWidget = closeChatWidget;
window.selectIssueType = selectIssueType;
window.sendChatMessage = sendChatMessage;
window.handleMessageKeypress = handleMessageKeypress;
