# Admin Account Creation Flow - Permission-Based System

## Overview
Only existing admins can approve new admin registrations. This prevents unauthorized admin account creation.

---

## Complete User Journey

### **Phase 1: New Admin Registration Request**

#### Step 1: Access Admin Signup Page
- User clicks "Admin Register" link from login page or navigation
- URL: `/admin-signup`
- Page displays: Name field, Email field, Submit button

#### Step 2: Submit Registration Form
- User fills in Name and Email
- System checks:
  - Is the email already an admin? → If YES, show "Email already registered as Admin!"
  - Does this email have a pending request? → If YES, show "Request already pending for this email"
- If OK, system:
  - Saves to `session`: name, email, role='admin'
  - Generates random 6-digit OTP (100000-999999)
  - Saves OTP to session with timestamp
  - **Sends OTP to admin's email**
  - Redirects to `/verify-otp` page

#### Step 3: Verify OTP & Set Password
- User receives OTP in email
- User enters OTP on verify page
- User sets their password (shown as input field during admin verification)
- System verifies:
  - OTP exists in session
  - OTP hasn't expired (5 minutes = 300 seconds)
  - OTP matches entered OTP
- If all valid:
  - Password is hashed using bcrypt
  - **Creates record in `admin_requests` table**, NOT admin table (KEY DIFFERENCE!)
  - Status set to: `'pending'`
  - Shows: "✓ Registration request submitted! Waiting for host approval."
  - Cleared all signup session data
  - Redirects to `/admin-login`

**At this point, the account does NOT exist yet - it's a pending request waiting for approval.**

---

### **Phase 2: Admin Approval (Host Only)**

#### Step 4: Host Reviews Pending Requests
- Existing admin (host) logs in normally
- Goes to Dashboard → Clicks "🔐 Admin Approvals" card
- URL: `/admin/approval-requests`
- Page shows 3 sections:
  1. **⏳ Pending Approval** - List of all pending requests
  2. **✓ Approved** - Recently approved admins
  3. **✗ Rejected** - Recently rejected requests

#### Step 5: Host Approves Request
- Host clicks **"✓ Approve"** button on a pending request
- Confirmation dialog appears: "Approve this admin?"
- If confirmed:
  - **Creates new admin account** in `admin` table with:
    - name, email, password_hash (from request)
  - Updates `admin_requests` record:
    - status → `'approved'`
    - approved_by → current admin_id
    - approved_at → timestamp
  - **Sends approval email** to new admin:
    ```
    Subject: Admin Account Approved
    Body: "Your admin account has been approved! 
           You can now login using your email and password."
    ```
  - Shows flash: "✓ Admin account approved for [email]"

**Now the new admin can login at `/admin-login`**

#### Step 6: Host Rejects Request
- Host clicks **"✗ Reject"** button on a pending request
- Modal popup appears asking for rejection reason
- Host enters reason (optional but recommended)
- If submitted:
  - Updates `admin_requests` record:
    - status → `'rejected'`
    - approved_by → current admin_id
    - approved_at → timestamp
    - rejection_reason → reason entered
  - **Sends rejection email** to applicant explaining reason
  - Shows flash: "✓ Request rejected for [email]"
  - Request moves to "Rejected" section

**The rejected applicant must submit a new request if they want to retry**

---

## Database Schema

### **admin_requests Table** (NEW)
```
request_id         INTEGER PRIMARY KEY
name              TEXT
email             TEXT UNIQUE
password_hash     TEXT (bcrypt hashed)
status            TEXT (Default: 'pending')
                  Options: 'pending', 'approved', 'rejected'
created_at        TIMESTAMP (auto)
approved_by       INTEGER (FK to admin.admin_id)
approved_at       TIMESTAMP
rejection_reason  TEXT
```

### **admin Table** (EXISTING - Updated)
```
admin_id          INTEGER PRIMARY KEY
name              TEXT
email             TEXT UNIQUE
password          TEXT (hashed)
profile_image     TEXT

Note: Admin accounts are only created AFTER approval
```

---

## Security Features

### ✅ What's Protected:
1. **Email Verification**: OTP sent to email proves ownership
2. **Password Hashing**: bcrypt with salt
3. **Two-Stage Creation**: Request → Approval → Account
4. **Admin-Only Approval**: Only logged-in admins can approve
5. **Audit Trail**: 
   - Who approved/rejected
   - When approval happened
   - Rejection reason recorded
6. **Duplicate Prevention**: 
   - Email already exists check
   - Pending request check

### 🔒 Prevents:
- Unauthorized admin creation
- Anyone signing up as admin without permission
- Multiple requests from same email while pending
- Forgotten passwords (need approval process restart)

---

## User Flows Visualized

### **Successful Approval Flow:**
```
1. User submits signup form
   ↓
2. OTP sent to email
   ↓
3. User verifies OTP + sets password
   ↓
4. Request created (status: pending)
   ↓ [User sees "Waiting for approval" message]
   ↓
5. [Host reviews in /admin/approval-requests]
   ↓
6. Host clicks "Approve"
   ↓
7. Admin account created in admin table
   ↓
8. Approval email sent to user
   ↓
9. [User can now login at /admin-login]
```

### **Rejection Flow:**
```
1-4. Same as above (request created, pending)
   ↓
5. [Host reviews in /admin/approval-requests]
   ↓
6. Host clicks "Reject" + enters reason
   ↓
7. Request status → 'rejected'
   ↓
8. Rejection email sent to user
   ↓
9. [User sees request in "Rejected" section]
   ↓
10. User must restart signup for new request
```

---

## Key Differences from Previous System

| Aspect | Before | After |
|--------|--------|-------|
| Admin Creation | Automatic after OTP | Requires approval |
| Who Can Create Admin | Anyone | Only approved by existing admin |
| Request Storage | N/A (direct creation) | `admin_requests` table stores all requests |
| Email Verification | Yes (OTP) | Yes (OTP) + Approval email |
| Audit Trail | None | Full history (who, when, why) |
| Can Retry | N/A | Yes, after rejection |
| Status Tracking | N/A | pending/approved/rejected |

---

## How to Use

### **For New Admin (Applicant):**
1. Click "Admin Register" on login page
2. Enter name and email
3. Check email for OTP
4. Enter OTP and set password
5. See message: "Request submitted! Waiting for approval"
6. Wait for host approval email

### **For Existing Admin (Host/Approver):**
1. Login to admin account
2. Go to Dashboard
3. Click "🔐 Admin Approvals"
4. Review pending requests
5. Click "✓ Approve" or "✗ Reject"
6. If reject, enter reason
7. Approval/rejection email auto-sent

---

## Technical Endpoints

```
GET/POST  /admin-signup           - New admin registration form
GET/POST  /verify-otp             - OTP verification (includes password for admin)
GET       /admin/approval-requests - View all requests (admin only)
POST      /admin/approve-request/<id> - Approve request (admin only)
POST      /admin/reject-request/<id>  - Reject request (admin only)
```

---

## Database Queries Used

### Create Request (after OTP verification):
```sql
INSERT INTO admin_requests(name, email, password_hash, status)
VALUES(?, ?, ?, 'pending')
```

### Fetch Pending:
```sql
SELECT * FROM admin_requests 
WHERE status='pending' 
ORDER BY created_at DESC
```

### Approve Request:
```sql
-- Create admin
INSERT INTO admin(name, email, password)
VALUES(?, ?, ?)

-- Update request
UPDATE admin_requests 
SET status='approved', approved_by=?, approved_at=CURRENT_TIMESTAMP 
WHERE request_id=?
```

---

## Testing the System

1. **Create First Admin**: 
   - Must be done manually in database OR first signup doesn't need approval
   - INSERT INTO admin(name, email, password) VALUES(...) 

2. **Test New Admin Signup**:
   - Go to `/admin-signup`
   - Use test email
   - Verify OTP (check console/email)
   - Set password
   - See "Request pending" message

3. **Test Approval**:
   - Login as first admin
   - Go to approval page
   - Approve the request
   - Check that new admin exists in admin table
   - Try login as new admin

4. **Test Rejection**:
   - Create another request
   - Go to approval page
   - Click reject, enter reason
   - Verify rejection email sent

---

## Important Notes

⚠️ **First Admin Setup**: The very first admin account might need manual creation in the database since there's no admin to approve it. After that, all signups require approval.

✅ **Email Testing**: Make sure `MAIL_USERNAME` and email credentials are configured in `config.py` for emails to send.

🔐 **Security**: Always ensure bcrypt password hashing is used. Never store plain passwords.

✓ **Session Management**: Admin sessions last until logout. Stored in Flask session.
