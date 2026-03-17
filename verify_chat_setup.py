#!/usr/bin/env python3
"""
Quick Start Script for AI Chat Setup
Run this to verify and initialize the AI Chat feature
"""

import os
import sys
import sqlite3

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def check_requirement(name, condition, fix_message=""):
    status = "✓" if condition else "✗"
    print(f"  {status} {name}")
    if not condition and fix_message:
        print(f"    → {fix_message}")
    return condition

def main():
    print_header("UrbanCart AI Chat Setup Verification")
    
    all_ok = True
    
    # Check 1: Required files exist
    print("\n1. Checking required files...")
    files_to_check = {
        'create_tables.py': 'Database setup script',
        'app.py': 'Main Flask application',
        'config.py': 'Configuration file',
        'templates/base.html': 'Base HTML template',
        'templates/chat_widget.html': 'Chat widget template',
        'static/css/chat.css': 'Chat styling',
        'static/js/chat.js': 'Chat JavaScript',
    }
    
    for filepath, description in files_to_check.items():
        exists = os.path.exists(filepath)
        if not check_requirement(f"{description} ({filepath})", exists):
            all_ok = False
    
    # Check 2: Config has API key
    print("\n2. Checking configuration...")
    try:
        with open('config.py', 'r') as f:
            config_content = f.read()
            has_gemini = 'GEMINI_API_KEY' in config_content
            has_real_key = 'AIzaSy' not in config_content or 'YOUR_ACTUAL_API_KEY' not in config_content
            
            if not check_requirement("GEMINI_API_KEY configured", has_gemini):
                all_ok = False
            
            if has_gemini and 'YOUR_ACTUAL_API_KEY' in config_content:
                print("    ⚠ WARNING: API key is still a placeholder!")
                print("    → Visit https://makersuite.google.com/app/apikey to get a real key")
            elif has_gemini:
                check_requirement("API key is set (non-placeholder)", has_real_key)
    except Exception as e:
        print(f"  ✗ Error reading config: {e}")
        all_ok = False
    
    # Check 3: Database setup
    print("\n3. Checking database...")
    db_path = 'database/smartcart.db'
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if chat tables exist
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='chat_messages'
        """)
        has_chat_messages = cursor.fetchone() is not None
        
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='chat_sessions'
        """)
        has_chat_sessions = cursor.fetchone() is not None
        
        conn.close()
        
        check_requirement("Database exists", os.path.exists(db_path))
        if not has_chat_messages or not has_chat_sessions:
            print("    ⚠ WARNING: Chat tables not created yet")
            print("    → Run: python create_tables.py")
        else:
            check_requirement("Chat tables created", True)
    except Exception as e:
        print(f"  ✗ Error checking database: {e}")
        print("  → Ensure database directory exists and SQLite is installed")
        all_ok = False
    
    # Check 4: Requirements
    print("\n4. Required Python packages...")
    required_packages = {
        'flask': 'Flask',
        'bcrypt': 'bcrypt',
        'google.generativeai': 'google-generativeai',
        'flask_mail': 'Flask-Mail',
        'razorpay': 'razorpay (for payments)',
    }
    
    missing_packages = []
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            check_requirement(package_name, True)
        except ImportError:
            check_requirement(package_name, False)
            missing_packages.append(package_name)
            all_ok = False
    
    if missing_packages:
        print("\n  Install missing packages with:")
        print(f"  pip install {' '.join(missing_packages)}")
    
    # Final status
    print_header("Setup Status")
    
    if all_ok and 'google.generativeai' not in missing_packages:
        print("\n✓ All checks passed! Your AI Chat is ready to use.")
        print("\nNext steps:")
        print("  1. Ensure database/smartcart.db tables are created:")
        print("     python create_tables.py")
        print("  2. Start the Flask application:")
        print("     python app.py")
        print("  3. Login to UrbanCart")
        print("  4. Click the chat button in the bottom-right corner")
        return 0
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        if 'google.generativeai' in missing_packages:
            print("\nTo fix missing packages:")
            print("  pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())
