# config.py

SECRET_KEY = "urbancart_super_secret_key"

# ---------------- DATABASE ----------------
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "Sujith@2002"
DB_NAME = "smartcart_db"
# Path for SQLite DB (used after migration)
DB_PATH = "database/smartcart.db"


# ---------------- EMAIL SETTINGS ----------------
# Use Gmail SMTP
MAIL_SERVER = "smtp.gmail.com"
MAIL_PORT = 587
MAIL_USE_TLS = True

# Your Gmail
MAIL_USERNAME = "maddalasujith2002@gmail.com"

# IMPORTANT: Not gmail password
# You must generate Google App Password
MAIL_PASSWORD = "yfyq jrov bdxb aaxu"

RAZORPAY_KEY_ID = "rzp_test_SHy1k1QPQbUeqS"
RAZORPAY_KEY_SECRET = "uQj2Vrs4N52Lk8cqz5AH7inO"

# GOOGLE GEMINI API KEY (AI Chat)
# ⚠️ REQUIRED: Get your FREE API key from: https://makersuite.google.com/app/apikey
# Replace the placeholder below with your actual key or the chat won't work!
GEMINI_API_KEY = "AIzaSyA9x4-Vn4blBdZ3oOu7tksw3Tvp_LrPW5o"  # <-- REPLACE THIS WITH YOUR REAL KEY
