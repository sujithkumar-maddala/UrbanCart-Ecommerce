from flask import make_response
from SmartCart.utils.pdf_generator import generate_pdf
from flask import Flask, render_template, request, redirect, session, url_for, flash, jsonify
from flask_mail import Mail, Message
import sqlite3
import bcrypt
import random
import os
import time
import base64
import json
from werkzeug.utils import secure_filename
import config
import razorpay
import google.generativeai as genai
from datetime import datetime


app = Flask(__name__)
razorpay_client = razorpay.Client(
    auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET)
)
app.secret_key = config.SECRET_KEY

# ---------------- MAIL CONFIG ----------------
app.config['MAIL_SERVER'] = config.MAIL_SERVER
app.config['MAIL_PORT'] = config.MAIL_PORT
app.config['MAIL_USE_TLS'] = config.MAIL_USE_TLS
app.config['MAIL_USERNAME'] = config.MAIL_USERNAME
app.config['MAIL_PASSWORD'] = config.MAIL_PASSWORD
mail = Mail(app)

# ---------------- GEMINI AI CONFIG ----------------
genai.configure(api_key=config.GEMINI_API_KEY)
try:
    # Use the latest available Gemini model
    model = genai.GenerativeModel('gemini-2.5-flash')
    print("Using gemini-2.5-flash model")
except Exception as e:
    print(f"Gemini model error: {e}")
    model = None

UPLOAD_FOLDER = "static/uploads/product_images"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ADMIN_PROFILE_FOLDER = "static/uploads/admin_profiles"
app.config['ADMIN_PROFILE_FOLDER'] = ADMIN_PROFILE_FOLDER
OTP_EXPIRY_SECONDS = 300


def send_email(subject, recipient, body):
    """Send email without crashing the request flow if SMTP is misconfigured."""
    try:
        msg = Message(subject, sender=config.MAIL_USERNAME, recipients=[recipient])
        msg.body = body
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email delivery failed for {recipient}: {e}")
        return False


# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    # Create or open sqlite3 DB and return a thin wrapper compatible
    # with existing code that expects conn.cursor(dictionary=True)
    class _SQLiteCursor:
        def __init__(self, cur, dict_rows=False):
            self._cur = cur
            self._dict = dict_rows

        def execute(self, query, params=None):
            q = query.replace('%s', '?')
            if params is None:
                params = ()
            return self._cur.execute(q, params)

        def fetchone(self):
            row = self._cur.fetchone()
            if row is None:
                return None
            return dict(row) if self._dict else row

        def fetchall(self):
            rows = self._cur.fetchall()
            if self._dict:
                return [dict(r) for r in rows]
            return rows

        def close(self):
            try:
                self._cur.close()
            except Exception:
                pass

        def __getattr__(self, name):
            return getattr(self._cur, name)

    class _SQLiteConn:
        def __init__(self, conn):
            self._conn = conn

        def cursor(self, dictionary=False):
            if dictionary:
                self._conn.row_factory = sqlite3.Row
            cur = self._conn.cursor()
            return _SQLiteCursor(cur, dict_rows=dictionary)

        def commit(self):
            return self._conn.commit()

        def close(self):
            return self._conn.close()

    # ensure DB file exists; sqlite3 will create it on connect
    db_path = getattr(config, 'DB_PATH', 'smartcart.db')
    conn = sqlite3.connect(db_path, check_same_thread=False)
    return _SQLiteConn(conn)


def _normalize_hash(db_value):
    if isinstance(db_value, memoryview):
        return db_value.tobytes()
    if isinstance(db_value, bytearray):
        return bytes(db_value)
    if isinstance(db_value, bytes):
        return db_value
    return str(db_value).encode('utf-8')


def _verify_password(plain_text, db_hash):
    return bcrypt.checkpw(plain_text.encode('utf-8'), _normalize_hash(db_hash))

# =====================================================
# HOME
# =====================================================
@app.route('/')
def home():
    return render_template("index.html")

# =====================================================
# ---------------- ADMIN MODULE ------------------------
# =====================================================

# ADMIN SIGNUP (SEND OTP)
@app.route('/admin-signup', methods=['GET','POST'])
def admin_signup():
    if request.method == 'GET':
        return render_template("admin/admin_signup.html")

    name = request.form['name']
    email = request.form['email']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Check if already an admin or already has a pending request
    cursor.execute("SELECT * FROM admin WHERE email=?", (email,))
    if cursor.fetchone():
        flash("Email already registered as Admin!")
        cursor.close()
        conn.close()
        return redirect('/admin-signup')
    
    cursor.execute("SELECT * FROM admin_requests WHERE email=? AND status='pending'", (email,))
    if cursor.fetchone():
        flash("Request already pending for this email. Wait for approval.")
        cursor.close()
        conn.close()
        return redirect('/admin-signup')

    cursor.close()
    conn.close()

    session['signup_name'] = name
    session['signup_email'] = email
    session['signup_role'] = 'admin'

    otp = random.randint(100000, 999999)
    session['otp'] = str(otp)
    session['otp_created_at'] = int(time.time())

    email_sent = send_email(
        "UrbanCart Admin Registration OTP",
        email,
        f"Your OTP for admin registration is {otp}. This OTP will expire in 5 minutes."
    )

    if not email_sent:
        flash("OTP was generated, but email delivery failed. Please continue with the OTP shown in the terminal or contact support.", "warning")
    else:
        flash("OTP sent to email")
    return redirect('/verify-otp')

# VERIFY OTP
@app.route('/verify-otp',methods=['GET','POST'])
def verify_otp():

    if request.method=='GET':
        return render_template("admin/verify_otp.html")

    user_otp=request.form['otp']
    # optional password field (used for admin signup)
    password=request.form.get('password')

    # check otp presence and expiry
    if not session.get('otp') or not session.get('otp_created_at'):
        flash("OTP session missing. Please start signup again.")
        return redirect('/register')

    elapsed = int(time.time()) - int(session.get('otp_created_at'))
    if elapsed > OTP_EXPIRY_SECONDS:
        # clear signup session keys
        session.pop('signup_name', None)
        session.pop('signup_email', None)
        session.pop('signup_role', None)
        session.pop('signup_password', None)
        session.pop('otp', None)
        session.pop('otp_created_at', None)
        flash("OTP expired. Please start signup again.")
        return redirect('/register')

    if str(session.get('otp'))!=str(user_otp):
        flash("Invalid OTP")
        return redirect('/verify-otp')

    role = session.get('signup_role')

    conn=get_db_connection()
    cursor=conn.cursor()

    if role == 'admin':
        # admin provides password on verify page
        if not password:
            flash("Password required for admin registration")
            return redirect('/verify-otp')

        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Create an admin request instead of direct admin creation
        cursor.execute("""INSERT INTO admin_requests(name, email, password_hash, status) 
                         VALUES(?, ?, ?, 'pending')""",
            (session['signup_name'], session['signup_email'], hashed.decode('utf-8')))
        conn.commit()
        cursor.close()
        conn.close()

        # clear only signup-related session keys
        session.pop('signup_name', None)
        session.pop('signup_email', None)
        session.pop('signup_role', None)
        session.pop('otp', None)
        session.pop('otp_created_at', None)

        flash("✓ Registration request submitted! Waiting for host approval.")
        return redirect('/admin-login')

    else:
        # assume user signup
        # retrieve hashed password stored in session (base64-encoded)
        b64pwd = session.get('signup_password')
        if not b64pwd:
            flash("Session missing password. Please register again.")
            return redirect('/register')

        hashed = base64.b64decode(b64pwd)

        cursor.execute("INSERT INTO users (full_name, email, password_hash) VALUES (?, ?, ?)",
                   (session.get('signup_name'), session.get('signup_email'), hashed))
        conn.commit()
        cursor.close()
        conn.close()

        # clear signup session keys
        session.pop('signup_name', None)
        session.pop('signup_email', None)
        session.pop('signup_role', None)
        session.pop('signup_password', None)
        session.pop('otp', None)
        session.pop('otp_created_at', None)

        flash("Registration successful! Please login.", "success")
        return redirect('/login')

# ADMIN LOGIN
@app.route('/admin-login',methods=['GET','POST'])
def admin_login():

    if request.method=='GET':
        return render_template("admin/admin_login.html")

    email=request.form['email']
    password=request.form['password']

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admin WHERE email=?",(email,))
    admin=cursor.fetchone()
    conn.close()

    if not admin:
        flash("Admin not found")
        return redirect('/admin-login')

    if not _verify_password(password, admin['password']):
        flash("Wrong password")
        return redirect('/admin-login')

    session['admin_id']=admin['admin_id']
    session['admin_name']=admin['name']
    return redirect('/admin-dashboard')


@app.route('/admin-forgot-password', methods=['GET', 'POST'])
def admin_forgot_password():
    if request.method == 'GET':
        return render_template("admin/forgot_password.html")

    email = request.form['email']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT admin_id FROM admin WHERE email=?", (email,))
    admin = cursor.fetchone()
    cursor.close()
    conn.close()

    if not admin:
        flash("Admin account not found", "danger")
        return redirect('/admin-forgot-password')

    otp = random.randint(100000, 999999)
    session['admin_reset_email'] = email
    session['admin_reset_otp'] = str(otp)
    session['admin_reset_otp_created_at'] = int(time.time())

    email_sent = send_email(
        "Admin Password Reset OTP",
        email,
        f"Your admin password reset OTP is {otp}"
    )

    if email_sent:
        flash("OTP sent to your admin email", "success")
    else:
        flash(f"OTP generated successfully: {otp}. Email delivery failed, so use this code manually.", "warning")
    return redirect('/admin-reset-password')


@app.route('/admin-reset-password', methods=['GET', 'POST'])
def admin_reset_password():
    if request.method == 'GET':
        return render_template("admin/reset_password.html")

    otp = request.form['otp']
    new_password = request.form['password']
    confirm_password = request.form['confirm_password']

    if (
        not session.get('admin_reset_email')
        or not session.get('admin_reset_otp')
        or not session.get('admin_reset_otp_created_at')
    ):
        flash("Session expired. Please request a new OTP.", "danger")
        return redirect('/admin-forgot-password')

    if new_password != confirm_password:
        flash("Passwords do not match", "danger")
        return redirect('/admin-reset-password')

    elapsed = int(time.time()) - int(session.get('admin_reset_otp_created_at'))
    if elapsed > OTP_EXPIRY_SECONDS:
        session.pop('admin_reset_email', None)
        session.pop('admin_reset_otp', None)
        session.pop('admin_reset_otp_created_at', None)
        flash("OTP expired. Please request a new one.", "danger")
        return redirect('/admin-forgot-password')

    if str(otp) != str(session.get('admin_reset_otp')):
        flash("Invalid OTP", "danger")
        return redirect('/admin-reset-password')

    hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE admin SET password=? WHERE email=?",
        (hashed_password, session['admin_reset_email'])
    )
    conn.commit()
    cursor.close()
    conn.close()

    session.pop('admin_reset_email', None)
    session.pop('admin_reset_otp', None)
    session.pop('admin_reset_otp_created_at', None)

    flash("Admin password reset successful. Please login.", "success")
    return redirect('/admin-login')

# ADMIN DASHBOARD
@app.route('/admin-dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect('/admin-login')
    return render_template("admin/dashboard.html", admin_name=session.get('admin_name'))

# ADMIN LOGOUT
@app.route('/admin-logout')
def admin_logout():
    session.pop('admin_id',None)
    session.pop('admin_name',None)
    return redirect('/admin-login')

# ADMIN REQUEST APPROVALS PAGE
@app.route('/admin/approval-requests')
def admin_approval_requests():
    # Only super admins (first admin) can approve
    if 'admin_id' not in session:
        flash("Please login first")
        return redirect('/admin-login')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Fetch all pending admin requests
    cursor.execute("""SELECT * FROM admin_requests WHERE status='pending' 
                     ORDER BY created_at DESC""")
    pending_requests = cursor.fetchall()
    
    # Fetch all approved admin requests
    cursor.execute("""SELECT ar.*, a.name as approved_by_name FROM admin_requests ar
                     LEFT JOIN admin a ON ar.approved_by = a.admin_id
                     WHERE ar.status='approved' 
                     ORDER BY ar.approved_at DESC LIMIT 10""")
    approved_requests = cursor.fetchall()
    
    # Fetch all rejected admin requests
    cursor.execute("""SELECT * FROM admin_requests WHERE status='rejected' 
                     ORDER BY approved_at DESC LIMIT 10""")
    rejected_requests = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template("admin/approval_requests.html", 
                         pending_requests=pending_requests,
                         approved_requests=approved_requests,
                         rejected_requests=rejected_requests)

# APPROVE ADMIN REQUEST
@app.route('/admin/approve-request/<int:request_id>', methods=['POST'])
def approve_admin_request(request_id):
    if 'admin_id' not in session:
        return redirect('/admin-login')
    
    admin_id = session['admin_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get the request
    cursor.execute("SELECT * FROM admin_requests WHERE request_id=?", (request_id,))
    req = cursor.fetchone()
    
    if not req:
        flash("Request not found")
        cursor.close()
        conn.close()
        return redirect('/admin/approval-requests')
    
    if req['status'] != 'pending':
        flash("This request has already been processed")
        cursor.close()
        conn.close()
        return redirect('/admin/approval-requests')
    
    try:
        # Create the admin account
        cursor.execute("""INSERT INTO admin(name, email, password) 
                         VALUES(?, ?, ?)""",
                      (req['name'], req['email'], req['password_hash']))
        
        # Update the request status to approved
        cursor.execute("""UPDATE admin_requests 
                         SET status='approved', approved_by=?, approved_at=CURRENT_TIMESTAMP 
                         WHERE request_id=?""",
                      (admin_id, request_id))
        
        conn.commit()
        
        # Send approval email
        msg = Message("Admin Account Approved",
            sender=config.MAIL_USERNAME,
            recipients=[req['email']])
        msg.body = f"""Hello {req['name']},

Your admin account has been approved! You can now login using your email and password.

Best regards,
UrbanCart Team"""
        mail.send(msg)
        
        flash(f"✓ Admin account approved for {req['email']}")
    
    except Exception as e:
        conn.rollback()
        flash(f"✗ Error approving request: {str(e)}")
    
    finally:
        cursor.close()
        conn.close()
    
    return redirect('/admin/approval-requests')

# REJECT ADMIN REQUEST
@app.route('/admin/reject-request/<int:request_id>', methods=['POST'])
def reject_admin_request(request_id):
    if 'admin_id' not in session:
        return redirect('/admin-login')
    
    reason = request.form.get('reason', 'No specific reason provided')
    admin_id = session['admin_id']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get the request
    cursor.execute("SELECT * FROM admin_requests WHERE request_id=?", (request_id,))
    req = cursor.fetchone()
    
    if not req:
        flash("Request not found")
        cursor.close()
        conn.close()
        return redirect('/admin/approval-requests')
    
    if req['status'] != 'pending':
        flash("This request has already been processed")
        cursor.close()
        conn.close()
        return redirect('/admin/approval-requests')
    
    try:
        # Update the request status to rejected
        cursor.execute("""UPDATE admin_requests 
                         SET status='rejected', approved_by=?, approved_at=CURRENT_TIMESTAMP, 
                             rejection_reason=?
                         WHERE request_id=?""",
                      (admin_id, reason, request_id))
        
        conn.commit()
        
        # Send rejection email
        msg = Message("Admin Account Request Rejected",
            sender=config.MAIL_USERNAME,
            recipients=[req['email']])
        msg.body = f"""Hello {req['name']},

Unfortunately, your admin account request has been rejected.

Reason: {reason}

If you believe this is a mistake, please contact the administrator.

Best regards,
UrbanCart Team"""
        mail.send(msg)
        
        flash(f"✓ Request rejected for {req['email']}")
    
    except Exception as e:
        conn.rollback()
        flash(f"✗ Error rejecting request: {str(e)}")
    
    finally:
        cursor.close()
        conn.close()
    
    return redirect('/admin/approval-requests')

# ADD PRODUCT
@app.route('/admin/add-item',methods=['GET','POST'])
def add_item():
    if 'admin_id' not in session:
        return redirect('/admin-login')

    if request.method=='GET':
        return render_template("admin/add_item.html")

    name=request.form['name']
    description=request.form['description']
    category=request.form['category']
    price=request.form['price']
    image=request.files['image']

    filename=secure_filename(image.filename)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    image.save(os.path.join(app.config['UPLOAD_FOLDER'],filename))

    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute("INSERT INTO products(name,description,category,price,image) VALUES(?,?,?,?,?)",
                   (name,description,category,price,filename))
    conn.commit()
    conn.close()

    flash("Product added")
    return redirect('/admin-dashboard')

# VIEW PRODUCTS (ADMIN)
@app.route('/admin/products')
@app.route('/admin/item-list')
def item_list():
    if 'admin_id' not in session:
        return redirect('/admin-login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products=cursor.fetchall()
    conn.close()

    return render_template("admin/item_list.html",products=products)


@app.route('/admin/view-item/<int:item_id>')
def view_item(item_id):
    if 'admin_id' not in session:
        return redirect('/admin-login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE product_id=?",(item_id,))
    product=cursor.fetchone()
    conn.close()

    if not product:
        flash("Product not found")
        return redirect('/admin/item-list')

    return render_template("admin/view_item.html",product=product)


@app.route('/admin/update-item/<int:item_id>', methods=['GET','POST'])
def update_item_page(item_id):
    if 'admin_id' not in session:
        return redirect('/admin-login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE product_id=?",(item_id,))
    product=cursor.fetchone()

    if not product:
        conn.close()
        flash("Product not found")
        return redirect('/admin/item-list')

    if request.method == 'GET':
        conn.close()
        return render_template("admin/update_item.html",product=product)

    name=request.form['name']
    description=request.form['description']
    category=request.form['category']
    price=request.form['price']
    image=request.files.get('image')

    filename=product['image']
    if image and image.filename:
        filename=secure_filename(image.filename)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        old_path=os.path.join(app.config['UPLOAD_FOLDER'], product['image'])
        if os.path.exists(old_path):
            os.remove(old_path)

    cursor.execute(
        "UPDATE products SET name=?, description=?, category=?, price=?, image=? WHERE product_id=?",
        (name, description, category, price, filename, item_id)
    )
    conn.commit()
    conn.close()

    flash("Product updated")
    return redirect('/admin/item-list')

# DELETE PRODUCT
@app.route('/admin/delete/<int:item_id>')
def delete_item(item_id):
    if 'admin_id' not in session:
        return redirect('/admin-login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute("SELECT image FROM products WHERE product_id=?",(item_id,))
    p=cursor.fetchone()

    if p:
        path=os.path.join(app.config['UPLOAD_FOLDER'],p['image'])
        if os.path.exists(path):
            os.remove(path)

    cursor.execute("DELETE FROM products WHERE product_id=?",(item_id,))
    conn.commit()
    conn.close()
@app.route('/admin/profile', methods=['GET'])
def admin_profile():
    if 'admin_id' not in session:
        return redirect('/admin-login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admin WHERE admin_id=?",(session['admin_id'],))
    admin=cursor.fetchone()
    conn.close()

    if not admin:
        flash("Admin not found")
        return redirect('/admin-login')

    return render_template("admin/admin_profile.html", admin=admin)


@app.route('/admin/profile', methods=['POST'])
def admin_profile_update():
    if 'admin_id' not in session:
        return redirect('/admin-login')

    name=request.form['name']
    email=request.form['email']
    password=request.form.get('password')
    profile_image=request.files.get('profile_image')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admin WHERE admin_id=?",(session['admin_id'],))
    admin=cursor.fetchone()

    if not admin:
        conn.close()
        flash("Admin not found")
        return redirect('/admin-login')

    image_name=admin.get('profile_image')
    if profile_image and profile_image.filename:
        image_name=secure_filename(profile_image.filename)
        os.makedirs(app.config['ADMIN_PROFILE_FOLDER'], exist_ok=True)
        profile_image.save(os.path.join(app.config['ADMIN_PROFILE_FOLDER'], image_name))

    password_hash=admin.get('password')
    if password:
        password_hash=bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())

    cursor.execute(
        "UPDATE admin SET name=?, email=?, password=?, profile_image=? WHERE admin_id=?",
        (name, email, password_hash, image_name, session['admin_id'])
    )
    conn.commit()
    conn.close()

    session['admin_name']=name
    flash("Profile updated")
    return redirect('/admin/profile')

    flash("Product deleted")
    return redirect('/admin/products')

# =====================================================
# ---------------- USER MODULE ------------------------
# =====================================================

# USER REGISTER
@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'GET':
        return render_template("register.html")

    full_name = request.form['name']
    email = request.form['email']
    password = request.form['password']

    # hash password and store in session (base64 encoded) until OTP verification
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # check existing user
    cursor.execute("SELECT user_id FROM users WHERE email=?", (email,))
    existing_user = cursor.fetchone()

    if existing_user:
        flash("Email already registered. Please login.", "danger")
        cursor.close()
        conn.close()
        return redirect('/register')

    # store signup info in session and send OTP
    session['signup_name'] = full_name
    session['signup_email'] = email
    session['signup_role'] = 'user'
    session['signup_password'] = base64.b64encode(hashed_password).decode('utf-8')

    otp = random.randint(100000, 999999)
    session['otp'] = str(otp)
    session['otp_created_at'] = int(time.time())

    email_sent = send_email("UrbanCart OTP", email, f"Your OTP is {otp}")

    cursor.close()
    conn.close()

    if email_sent:
        flash("OTP sent to email. Please verify to complete registration.")
    else:
        flash(f"OTP generated successfully: {otp}. Email delivery failed, so use this code manually to continue.", "warning")
    return redirect('/verify-otp')
# USER LOGIN
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'GET':
        return render_template("login.html")

    email = request.form['email']
    password = request.form['password']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        flash("Account not found. Please register.", "danger")
        return redirect('/login')

    # verify password
    if not _verify_password(password, user['password_hash']):
        flash("Incorrect password!", "danger")
        return redirect('/login')

    # create session
    session['user_id'] = user['user_id']
    session['user_name'] = user['full_name']

    flash("Login successful!", "success")
    return redirect('/user/products')


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'GET':
        return render_template("forgot_password.html")

    email = request.form['email']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT user_id FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user:
        flash("Account not found", "danger")
        return redirect('/forgot-password')

    otp = random.randint(100000, 999999)
    session['user_reset_email'] = email
    session['user_reset_otp'] = str(otp)
    session['user_reset_otp_created_at'] = int(time.time())

    email_sent = send_email(
        "User Password Reset OTP",
        email,
        f"Your user password reset OTP is {otp}"
    )

    if email_sent:
        flash("OTP sent to your email", "success")
    else:
        flash(f"OTP generated successfully: {otp}. Email delivery failed, so use this code manually.", "warning")
    return redirect('/reset-password')


@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if request.method == 'GET':
        return render_template("reset_password.html")

    otp = request.form['otp']
    new_password = request.form['password']
    confirm_password = request.form['confirm_password']

    if (
        not session.get('user_reset_email')
        or not session.get('user_reset_otp')
        or not session.get('user_reset_otp_created_at')
    ):
        flash("Session expired. Please request a new OTP.", "danger")
        return redirect('/forgot-password')

    if new_password != confirm_password:
        flash("Passwords do not match", "danger")
        return redirect('/reset-password')

    elapsed = int(time.time()) - int(session.get('user_reset_otp_created_at'))
    if elapsed > OTP_EXPIRY_SECONDS:
        session.pop('user_reset_email', None)
        session.pop('user_reset_otp', None)
        session.pop('user_reset_otp_created_at', None)
        flash("OTP expired. Please request a new one.", "danger")
        return redirect('/forgot-password')

    if str(otp) != str(session.get('user_reset_otp')):
        flash("Invalid OTP", "danger")
        return redirect('/reset-password')

    hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash=? WHERE email=?",
        (hashed_password, session['user_reset_email'])
    )
    conn.commit()
    cursor.close()
    conn.close()

    session.pop('user_reset_email', None)
    session.pop('user_reset_otp', None)
    session.pop('user_reset_otp_created_at', None)

    flash("Password reset successful. Please login.", "success")
    return redirect('/login')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    return redirect('/')

# USER PRODUCTS
@app.route('/user/products')
def user_products():

    if 'user_id' not in session:
        return redirect('/login')

    search=request.args.get('search', '').strip()
    category=request.args.get('category', '').strip()

    query="SELECT * FROM products WHERE 1=1"
    params=[]
    if search:
        query+=" AND name LIKE ?"
        params.append(f"%{search}%")
    if category:
        query+=" AND category=?"
        params.append(category)

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute(query, tuple(params))
    products=cursor.fetchall()

    cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
    categories=cursor.fetchall()
    conn.close()

    return render_template("user/user_products.html",products=products,categories=categories)

# PRODUCT DETAILS
@app.route('/user/product/<int:product_id>')
def user_product_details(product_id):

    if 'user_id' not in session:
        return redirect('/login')

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE product_id=?",(product_id,))
    product=cursor.fetchone()
    conn.close()

    if not product:
        flash("Product not found")
        return redirect('/user/products')

    return render_template("user/product_details.html",product=product)

@app.route('/user/add-to-cart-ajax/<int:product_id>')
def add_to_cart_ajax(product_id):

    if 'user_id' not in session:
        return {"error":"login_required"}

    if 'cart' not in session:
        session['cart']={}

    cart=session['cart']

    conn=get_db_connection()
    cursor=conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE product_id=?",(product_id,))
    product=cursor.fetchone()
    conn.close()

    if not product:
        return {"error":"not_found"}, 404

    pid=str(product_id)

    if pid in cart:
        cart[pid]['quantity']+=1
    else:
        cart[pid]={
            "name":product['name'],
            "price":float(product['price']),
            "image":product['image'],
            "quantity":1
        }

    session['cart']=cart

    return {"message":"✔ Added to Cart","cart_count":len(cart)}
# VIEW CART
@app.route('/user/cart')
def view_cart():
    if 'user_id' not in session:
        return redirect('/login')

    cart=session.get('cart',{})
    grand_total=sum(item['price']*item['quantity'] for item in cart.values())

    return render_template("user/cart.html",cart=cart,grand_total=grand_total)
#increase quantity
@app.route('/user/cart/increase/<pid>')
def increase_quantity(pid):
    if 'user_id' not in session:
        return redirect('/login')
    cart=session.get('cart',{})
    if pid in cart:
        cart[pid]['quantity']+=1
    session['cart']=cart
    return redirect('/user/cart')
#decrease quantity
@app.route('/user/cart/decrease/<pid>')
def decrease_quantity(pid):
    if 'user_id' not in session:
        return redirect('/login')
    cart=session.get('cart',{})
    if pid in cart:
        cart[pid]['quantity']-=1
        if cart[pid]['quantity'] <= 0:
            cart.pop(pid)
    session['cart']=cart
    return redirect('/user/cart')
#remove from cart
@app.route('/user/cart/remove/<pid>')
def remove_from_cart(pid):
    if 'user_id' not in session:
        return redirect('/login')
    cart=session.get('cart',{})
    if pid in cart:
        cart.pop(pid)
    session['cart']=cart
    return redirect('/user/cart')

# =====================================================
# payment route
#======================================================
@app.route('/user/pay', methods=['GET', 'POST'])
def user_pay():

    if 'user_id' not in session:
        flash("Please login first!")
        return redirect('/login')

    cart = session.get('cart', {})

    if not cart:
        flash("Your cart is empty!")
        return redirect('/user/products')

    # If POST, save shipping address from form into session
    if request.method == 'POST':
        address = {
            'full_name': request.form.get('full_name', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'line1': request.form.get('line1', '').strip(),
            'line2': request.form.get('line2', '').strip(),
            'city': request.form.get('city', '').strip(),
            'state': request.form.get('state', '').strip(),
            'zip': request.form.get('zip', '').strip(),
            'country': request.form.get('country', '').strip(),
        }
        session['shipping_address'] = address

    # Require that shipping address exists before showing payment page
    if not session.get('shipping_address'):
        flash('Please provide a shipping address before proceeding to payment')
        return redirect('/user/cart')

    # calculate total in rupees
    total_amount = 0
    for item in cart.values():
        total_amount += float(item['price']) * int(item['quantity'])

    # IMPORTANT: convert to paise and make integer
    razorpay_amount = int(round(total_amount * 100))

    # create razorpay order
    razorpay_order = razorpay_client.order.create({
        "amount": razorpay_amount,
        "currency": "INR",
        "payment_capture": 1
    })

    # store order id
    session['razorpay_order_id'] = razorpay_order['id']

    return render_template(
        "user/payment.html",
        amount=total_amount,
        key_id=config.RAZORPAY_KEY_ID,
        order_id=razorpay_order['id'],
        shipping_address=session.get('shipping_address')
    )


# ==========================================================
# PAYMENT SUCCESS → STORE ORDER → SHOW ORDER SUCCESS PAGE
# ==========================================================
@app.route('/payment-success')
def payment_success():

    if 'user_id' not in session:
        flash("Session expired. Please login again.", "danger")
        return redirect('/login')

    payment_id = request.args.get('payment_id')
    order_id = request.args.get('order_id')

    if not payment_id:
        flash("Payment failed!", "danger")
        return redirect('/user/cart')

    cart = session.get('cart', {})
    if not cart:
        flash("Cart empty!", "danger")
        return redirect('/user/products')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # 1️⃣ Calculate total amount
    total_amount = sum(item['price'] * item['quantity'] for item in cart.values())

    # 2️⃣ Store order (include shipping_address JSON if available)
    shipping = session.get('shipping_address')
    shipping_json = json.dumps(shipping) if shipping else None

    try:
        cursor.execute("""
            INSERT INTO orders (user_id, amount, payment_id, payment_status, shipping_address)
            VALUES (?, ?, ?, ?, ?)
        """, (session['user_id'], total_amount, payment_id, "Paid", shipping_json))

    except Exception as e:
        # If orders table doesn't have shipping_address column, try to add it then retry
        err = str(e).lower()
        if 'unknown column' in err or '1054' in err or 'column' in err and 'shipping_address' in err:
            try:
                cursor.execute("ALTER TABLE orders ADD COLUMN shipping_address TEXT")
                cursor.execute("""
                    INSERT INTO orders (user_id, amount, payment_id, payment_status, shipping_address)
                    VALUES (?, ?, ?, ?, ?)
                """, (session['user_id'], total_amount, payment_id, "Paid", shipping_json))
            except Exception:
                conn.rollback()
                cursor.close()
                conn.close()
                flash("Error saving order address", "danger")
                return redirect('/user/cart')
        else:
            cursor.close()
            conn.close()
            raise

    conn.commit()
    new_order_id = cursor.lastrowid

    # 3️⃣ Store order items
    for pid, item in cart.items():
        cursor.execute("""
            INSERT INTO order_items (order_id, product_id, quantity)
            VALUES (?, ?, ?)
        """, (new_order_id, pid, item['quantity']))

    conn.commit()

    cursor.close()
    conn.close()

    # 4️⃣ Clear cart
    session.pop('cart', None)

    # 5️⃣ Redirect to order success page
    return redirect(f'/user/order-success/{new_order_id}')


# Edit shipping address
@app.route('/user/edit-address', methods=['GET', 'POST'])
def edit_address():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'GET':
        return render_template('user/edit_address.html', address=session.get('shipping_address'))

    # POST — update session address and redirect back to payment page
    address = {
        'full_name': request.form.get('full_name', '').strip(),
        'phone': request.form.get('phone', '').strip(),
        'line1': request.form.get('line1', '').strip(),
        'line2': request.form.get('line2', '').strip(),
        'city': request.form.get('city', '').strip(),
        'state': request.form.get('state', '').strip(),
        'zip': request.form.get('zip', '').strip(),
        'country': request.form.get('country', '').strip(),
    }
    session['shipping_address'] = address
    flash('Shipping address updated', 'success')
    return redirect('/user/pay')
#======================================================
#Orders details for user
#======================================================
@app.route('/user/order-details/<int:order_id>')
def order_details(order_id):

    if 'user_id' not in session:
        return redirect('/login')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # fetch order and ensure it belongs to current user
    cursor.execute("SELECT * FROM orders WHERE order_id=? AND user_id=?", (order_id, session['user_id']))
    order = cursor.fetchone()
    if not order:
        conn.close()
        flash('Order not found', 'danger')
        return redirect('/user/my-orders')

    # parse shipping address JSON if present
    shipping = None
    if order.get('shipping_address'):
        try:
            shipping = json.loads(order['shipping_address'])
        except Exception:
            shipping = None

    # fetch order items
    cursor.execute("""
        SELECT p.product_id, p.name, p.price, p.image, oi.quantity
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id = ?
    """, (order_id,))

    items = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("user/order_details.html", items=items, order=order, shipping=shipping)


@app.route('/user/my-orders')
def user_orders():

    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT order_id, amount, payment_status, created_at FROM orders WHERE user_id = ? ORDER BY created_at DESC",
        (session['user_id'],)
    )
    orders = cursor.fetchall()
    conn.close()

    return render_template('user/my_orders.html', orders=orders)


# Allow a user to confirm delivery (mark order as Delivered)
@app.route('/user/confirm-delivery/<int:order_id>', methods=['POST'])
def confirm_delivery(order_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor()

    # Ensure the order belongs to the user
    cursor.execute("SELECT order_status FROM orders WHERE order_id=? AND user_id=?", (order_id, session['user_id']))
    row = cursor.fetchone()
    if not row:
        cursor.close()
        conn.close()
        flash('Order not found', 'danger')
        return redirect('/user/my-orders')

    current_status = row[0]
    if current_status == 'Delivered':
        cursor.close()
        conn.close()
        flash('Order already marked delivered', 'info')
        return redirect(f'/user/order-details/{order_id}')

    cursor.execute("UPDATE orders SET order_status=? WHERE order_id=?", ('Delivered', order_id))
    conn.commit()
    cursor.close()
    conn.close()

    flash('Thank you — delivery confirmed.', 'success')
    return redirect(f'/user/order-details/{order_id}')
# ==========================================================
# DOWNLOAD INVOICE PDF
# ==========================================================
@app.route('/user/download-invoice/<int:order_id>')
def download_invoice(order_id):

    # Check login
    if 'user_id' not in session:
        flash("Please login first!", "danger")
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch order
    cursor.execute("""
        SELECT * FROM orders
        WHERE order_id=? AND user_id=?
    """, (order_id, session['user_id']))
    order = cursor.fetchone()

    if not order:
        flash("Order not found!", "danger")
        return redirect('/user/my-orders')

    # Fetch order items
    cursor.execute("""
        SELECT oi.quantity, p.price, p.name AS product_name
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id=?
    """, (order_id,))
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    # Render invoice HTML
    html = render_template(
        'user/invoice.html',
        order=order,
        items=items
    )

    # Generate PDF
    pdf = generate_pdf(html)

    if not pdf:
        flash("Error generating invoice!", "danger")
        return redirect('/user/my-orders')

    # Send PDF as download
    response = make_response(pdf.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=invoice_{order_id}.pdf'

    return response

# ==========================================================
# SHOW ORDER SUCCESS PAGE
# ==========================================================
@app.route('/user/order-success/<int:order_id>')
def order_success(order_id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM orders
        WHERE order_id=? AND user_id=?
    """, (order_id, session['user_id']))

    order = cursor.fetchone()

    cursor.close()
    conn.close()

    if not order:
        flash("Order not found!", "danger")
        return redirect('/user/my-orders')

    return render_template("user/order_success.html", order=order)

# ================================================================
# ADMIN: VIEW ALL ORDERS
# ================================================================
@app.route('/admin/orders')
def admin_orders():

    if 'admin_id' not in session:
        flash("Please login as admin!", "danger")
        return redirect('/admin-login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT o.order_id, o.user_id, o.amount,
               o.payment_status, o.order_status, o.created_at,
               u.full_name AS username
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.user_id
        ORDER BY o.created_at DESC
    """)

    orders = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/order_list.html", orders=orders)

# ================================================================
# ADMIN: VIEW SINGLE ORDER DETAILS
# ================================================================
@app.route('/admin/order/<int:order_id>')
def admin_order_details(order_id):

    if 'admin_id' not in session:
        flash("Please login!", "danger")
        return redirect('/admin-login')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch order info
    cursor.execute("SELECT * FROM orders WHERE order_id=?", (order_id,))
    order = cursor.fetchone()

    # Fetch items inside order
    cursor.execute("""
        SELECT oi.quantity, p.price, p.name AS product_name
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id=?
    """, (order_id,))
    items = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin/order_details.html", order=order, items=items)

# ================================================================
# ADMIN: UPDATE ORDER STATUS
# ================================================================
@app.route('/admin/update-order-status/<int:order_id>', methods=['POST'])
def update_order_status(order_id):

    if 'admin_id' not in session:
        flash("Please login!", "danger")
        return redirect('/admin-login')

    new_status = request.form.get('status')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE orders SET order_status=? WHERE order_id=?",
        (new_status, order_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    flash("Order status updated successfully!", "success")
    return redirect(f'/admin/order/{order_id}')

# =====================================================
# AI CHAT ROUTES FOR USER SUPPORT
# =====================================================

SUPPORT_SYSTEM_PROMPT = """You are a helpful e-commerce customer support assistant for UrbanCart. 
Your expertise is in helping users with:
1. Order related issues (tracking, delays, cancellations)
2. Payment problems (failed payments, refunds, invoice issues)
3. General product and shopping questions

Rules:
- Be professional, friendly, and empathetic
- Provide clear, concise solutions
- If you cannot resolve the issue, suggest contacting support@urbancart.com
- Keep responses to 2-3 sentences max
- Ask clarifying questions if needed
- Never ask for sensitive information like passwords or full card details"""

@app.route('/api/chat/init', methods=['POST'])
def init_chat_session():
    """Initialize a new chat session"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not logged in', 'status': 'error'}), 401
        
        data = request.json
        if not data:
            return jsonify({'error': 'No data sent', 'status': 'error'}), 400
            
        issue_type = data.get('issue_type', 'general')
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Create new chat session
        try:
            cursor.execute("""
                INSERT INTO chat_sessions (user_id, issue_type, status)
                VALUES (?, ?, 'active')
            """, (session['user_id'], issue_type))
            
            conn.commit()
            session_id = cursor.lastrowid
            print(f'✓ Chat session created: {session_id}')
        except Exception as db_error:
            print(f'✗ Database error: {db_error}')
            return jsonify({'error': f'Database error: {str(db_error)}', 'status': 'error'}), 500
        finally:
            cursor.close()
            conn.close()
        
        return jsonify({'session_id': session_id, 'status': 'success'}), 200
    except Exception as e:
        print(f'✗ Init error: {e}')
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'status': 'error'}), 500

@app.route('/api/chat/send', methods=['POST'])
def send_chat_message():
    """Send a message and get AI response"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not logged in', 'status': 'error'}), 401
        
        data = request.json
        if not data:
            return jsonify({'error': 'No data sent', 'status': 'error'}), 400
            
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')
        
        if not user_message:
            return jsonify({'error': 'Empty message', 'status': 'error'}), 400
        
        if not session_id:
            return jsonify({'error': 'No session ID', 'status': 'error'}), 400
        
        # Get user info for context
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT issue_type FROM chat_sessions
            WHERE session_id = ? AND user_id = ?
        """, (session_id, session['user_id']))
        
        session_data = cursor.fetchone()
        if not session_data:
            cursor.close()
            conn.close()
            return jsonify({'error': 'Invalid session', 'status': 'error'}), 400
        
        issue_type = session_data['issue_type'] if isinstance(session_data, dict) else session_data[0]
        
        # Get user's recent orders for context
        cursor.execute("""
            SELECT order_id, amount, payment_status, order_status, created_at
            FROM orders WHERE user_id = ?
            ORDER BY created_at DESC LIMIT 3
        """, (session['user_id'],))
        
        recent_orders = cursor.fetchall()
        
        # Build context for AI
        context = f"Customer issue: {issue_type}\n"
        if recent_orders:
            context += "Recent orders:\n"
            for order in recent_orders:
                if isinstance(order, dict):
                    context += f"- Order #{order['order_id']}: ${order['amount']} ({order['payment_status']}, {order['order_status']})\n"
                else:
                    context += f"- Order #{order[0]}: ${order[1]} ({order[2]}, {order[3]})\n"
        
        # Generate AI response using Gemini
        print(f"Generating response for: {user_message[:50]}...")
        try:
            prompt = f"{SUPPORT_SYSTEM_PROMPT}\n\n{context}\nCustomer: {user_message}\nAssistant:"
            response = model.generate_content(prompt)
            bot_response = response.text
            print(f"✓ AI Response generated")
        except Exception as ai_error:
            print(f"✗ AI Error: {ai_error}")
            bot_response = f"I'm having trouble connecting to AI. Error: {str(ai_error)}"
        
        # Save message to database
        try:
            cursor.execute("""
                INSERT INTO chat_messages (user_id, user_message, bot_response, issue_type)
                VALUES (?, ?, ?, ?)
            """, (session['user_id'], user_message, bot_response, issue_type))
            
            conn.commit()
            print(f"✓ Message saved to database")
        except Exception as db_error:
            print(f"✗ Database save error: {db_error}")
        finally:
            cursor.close()
            conn.close()
        
        return jsonify({
            'message': bot_response,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        print(f"✗ Send error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e), 'status': 'error'}), 500

@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """Get chat history for user"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not logged in'}), 401
        
        session_id = request.args.get('session_id')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if session_id:
            # Get specific session history
            cursor.execute("""
                SELECT cm.user_message, cm.bot_response, cm.created_at
                FROM chat_messages cm
                JOIN chat_sessions cs ON cm.user_id = cs.user_id
                WHERE cs.session_id = ? AND cs.user_id = ?
                ORDER BY cm.created_at ASC
            """, (session_id, session['user_id']))
        else:
            # Get all messages
            cursor.execute("""
                SELECT user_message, bot_response, created_at
                FROM chat_messages
                WHERE user_id = ?
                ORDER BY created_at DESC LIMIT 50
            """, (session['user_id'],))
        
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        
        result = []
        for msg in messages:
            if isinstance(msg, dict):
                result.append({
                    'user': msg['user_message'],
                    'bot': msg['bot_response'],
                    'timestamp': msg['created_at']
                })
            else:
                result.append({
                    'user': msg[0],
                    'bot': msg[1],
                    'timestamp': msg[2]
                })
        
        return jsonify({'messages': result, 'status': 'success'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/end-session', methods=['POST'])
def end_chat_session():
    """End chat session"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Not logged in'}), 401
        
        data = request.json
        session_id = data.get('session_id')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE chat_sessions SET status = 'closed'
            WHERE session_id = ? AND user_id = ?
        """, (session_id, session['user_id']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# =====================================================
# RUN SERVER
# =====================================================
if __name__ == "__main__":
    app.run(debug=True)
