# 2FA Setup Guide for Coffee Quality System

## Overview
This document provides instructions for setting up and configuring Two-Factor Authentication (2FA) for the Coffee Quality Prediction System.

## Features
- ✅ **Email-based OTP (One-Time Password)** - 6-digit codes sent to user email
- ✅ **Automatic Expiration** - OTP valid for 10 minutes by default
- ✅ **Rate Limiting** - Maximum 3 failed attempts per code
- ✅ **Fallback Mode** - Development/testing mode displays OTP on screen if email not configured
- ✅ **User & Admin Rollout** - 2FA enforced for both users and admins
- ✅ **Secure Design** - No plain-text OTPs in database, timestamp-based expiration

---

## Prerequisites
All required packages are already in `requirements.txt`:
- `bcrypt` - Password hashing
- `smtplib` - Built-in Python email sending
- `email` - Built-in Python email utilities

No additional installations needed!

---

## Configuration

### 1. Enable 2FA (Optional - Enabled by Default)

**In `config.py`:**
```python
ENABLE_2FA = os.getenv("COFFEE_ENABLE_2FA", "true").lower() == "true"
```

Or set environment variable:
```bash
set COFFEE_ENABLE_2FA=true
```

### 2. Configure Email (SMTP) - For Production

The system works in **development mode without email** - OTP is displayed on the login page for testing.
To send OTP via email in production, configure your email provider:

#### Option A: Gmail with App Password (Recommended)

1. **Enable 2-Step Verification in Google Account:**
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification
   - Go back to Security

2. **Generate App Password:**
   - In Security settings, create "App passwords"
   - Select "Mail" and "Windows Computer"
   - Google generates a 16-character password

3. **Configure environment variables or `config.py`:**

**Using environment variables (recommended for deployment):**
```bash
set COFFEE_EMAIL_ENABLED=true
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME=your-email@gmail.com
set COFFEE_EMAIL_PASSWORD=your-app-password-16-chars
set COFFEE_EMAIL_FROM=your-email@gmail.com
```

**Or update `config.py`:**
```python
EMAIL_ENABLED = True
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USERNAME = "your-email@gmail.com"
EMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"  # 16-char app password
EMAIL_FROM_ADDRESS = "your-email@gmail.com"
```

#### Option B: Other SMTP Services

- **Outlook/Office 365:**
  ```
  HOST: smtp.office365.com
  PORT: 587
  ```

- **SendGrid:**
  ```
  HOST: smtp.sendgrid.net
  PORT: 587
  USERNAME: apikey
  PASSWORD: SG.your-api-key
  ```

- **Custom SMTP Server:**
  Configure HOST and PORT accordingly

### 3. OTP Settings (Optional)

**In `config.py`:**
```python
OTP_LENGTH = int(os.getenv("COFFEE_OTP_LENGTH", "6"))              # 6-digit by default
OTP_EXPIRY_MINUTES = int(os.getenv("COFFEE_OTP_EXPIRY_MINUTES", "10"))  # 10 minutes
MAX_OTP_ATTEMPTS = int(os.getenv("COFFEE_MAX_OTP_ATTEMPTS", "3"))  # 3 attempts per code
```

---

## Testing 2FA (Without Email)

### Test Accounts
Pre-configured admin account:
- **Email:** ashrafmutebi891@gmail.com
- **Password:** Mnyt2040

New registrations automatically have 2FA enabled.

### Development Mode (No Email Required)

1. **Start the app:**
   ```bash
   streamlit run app.py
   ```

2. **At login, enter credentials:**
   - Email: ashrafmutebi891@gmail.com
   - Password: Mnyt2040

3. **OTP display (development mode):**
   ```
   ⚠️ Email system not configured. Development mode active.
   OTP for testing: 123456
   ```

4. **Enter the displayed OTP code** in the verification form

5. **Login complete!**

---

## Production Deployment

### Environment Variables Setup

**Windows Command Prompt:**
```bash
set COFFEE_ENABLE_2FA=true
set COFFEE_EMAIL_ENABLED=true
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME=your-email@gmail.com
set COFFEE_EMAIL_PASSWORD=your-app-password
set COFFEE_EMAIL_FROM=your-email@gmail.com
```

**Windows PowerShell:**
```powershell
$env:COFFEE_ENABLE_2FA = "true"
$env:COFFEE_EMAIL_ENABLED = "true"
$env:COFFEE_EMAIL_HOST = "smtp.gmail.com"
$env:COFFEE_EMAIL_PORT = "587"
$env:COFFEE_EMAIL_USERNAME = "your-email@gmail.com"
$env:COFFEE_EMAIL_PASSWORD = "your-app-password"
$env:COFFEE_EMAIL_FROM = "your-email@gmail.com"
```

**Linux/Mac (`~/.bashrc` or `~/.bash_profile`):**
```bash
export COFFEE_ENABLE_2FA=true
export COFFEE_EMAIL_ENABLED=true
export COFFEE_EMAIL_HOST=smtp.gmail.com
export COFFEE_EMAIL_PORT=587
export COFFEE_EMAIL_USERNAME=your-email@gmail.com
export COFFEE_EMAIL_PASSWORD=your-app-password
export COFFEE_EMAIL_FROM=your-email@gmail.com
```

**Docker or `.env` file:**
Create `.env` file in project root and add variables above. Load in your deployment script.

---

## Troubleshooting

### Issue: "Email system is not configured"

**Solution 1:** Set environment variables (see Production Deployment section)

**Solution 2:** Update `config.py` directly (development only):
```python
EMAIL_ENABLED = True
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USERNAME = "your-email@gmail.com"
EMAIL_PASSWORD = "your-app-password"
EMAIL_FROM_ADDRESS = "your-email@gmail.com"
```

### Issue: "Could not send OTP email to user"

**Check:**
1. Email address in database is correct (user profile)
2. SMTP credentials are correct
3. Gmail/Outlook account allows less secure apps (if applicable)
4. Firewall isn't blocking port 587
5. Check application logs for detailed error messages

### Issue: OTP not received in email after 5 minutes

**Solutions:**
1. Check spam/junk folder
2. Verify sender email address is in EMAIL_FROM_ADDRESS config
3. Check email account's activity log for bounce/failure
4. Try resending OTP (Red button in verification form)

### Issue: "Maximum OTP verification attempts exceeded"

**Solution:** User must click "Resend Verification Code" to get a new OTP

---

## Security Features

✅ **OTP Security:**
- Unique 6-digit code per login attempt
- Timestamp-based expiration (10 min default)
- Failed attempt limit (3 attempts)
- Cleared from database after successful verification

✅ **Account Security:**
- Bcrypt password hashing (not plaintext)
- Account lockout after 5 failed password attempts
- Last login tracking
- 2FA enforced for all users/admins

✅ **Email Security:**
- Masked email address displayed (abc***@email.com)
- OTP not stored in emails, only database timestamp
- SMTP TLS 587 encryption

---

## File Structure

```
CoffeeQualitySystem/
├── app.py                 # Main Streamlit app (updated with 2FA UI)
├── database.py            # Updated with 2FA database methods
├── config.py              # Updated with 2FA configuration
├── auth_utils.py          # NEW: OTP generation, email sending, verification
├── models.py              # ML model wrapper (unchanged)
├── requirements.txt       # Dependencies (unchanged)
└── 2FA_SETUP_GUIDE.md    # This file
```

---

## Flow Diagram

```
┌─────────────────┐
│  Login Page     │
│  Username/PWD   │
└────────┬────────┘
         │
    Enter Credentials
         │
         ▼
┌─────────────────┐
│ Verify Password │─────► Invalid ──► Show Error
└────────┬────────┘
         │ Valid
         │
    Generate OTP
    Store in DB
         │
         ▼
┌────────────────────┐
│  2FA Verification  │
│  - Send OTP Email  │
│  - Show Resend Btn │
└────────┬───────────┘
         │
    User enters OTP
         │
         ▼
┌────────────────────┐
│  Verify OTP Code   │─────► Invalid ──► Show Error
│  Check Timestamp   │                  Increment Attempts
│  Check Attempts    │
└────────┬───────────┘
         │ Valid
         │
    Clear OTP from DB
    Set authenticated
         │
         ▼
┌──────────────────┐
│  Dashboard       │
│  Logged In ✅    │
└──────────────────┘
```

---

## API Reference

### auth_utils.py Functions

```python
# Generate OTP
otp = generate_otp(length=6)  # Returns "123456"

# Send OTP email
success = send_otp_email(
    email="user@example.com",
    otp="123456",
    username="john_doe",
    role="admin"
)

# Verify OTP
is_valid, error_msg = verify_otp(
    stored_otp="123456",
    provided_otp="123456",
    otp_timestamp="2024-03-26T10:30:00",
    max_age_minutes=10
)

# Email validation
valid = is_valid_email("user@example.com")
```

### database.py Methods

```python
# Set OTP for user
db.set_user_otp(user_id, otp)

# Get 2FA data
data = db.get_user_2fa_data(user_id)

# Verify OTP
is_valid, msg = db.verify_user_otp(user_id, provided_otp)

# Clear OTP
db.clear_user_otp(user_id)

# Enable/Disable 2FA
db.enable_2fa_for_user(user_id)
db.disable_2fa_for_user(user_id)
```

---

## Disabling 2FA Temporarily

If you need to disable 2FA for testing:

**In `config.py`:**
```python
ENABLE_2FA = False  # Set to False
```

Or environment variable:
```bash
set COFFEE_ENABLE_2FA=false
```

**Note:** Users can still login without 2FA if disabled globally, but registration still enables it for new accounts.

---

## Support & Logs

Check logs for debugging:
```python
# Logs are written to console/file
# Look for messages starting with:
# - "[INFO]" - Success events
# - "[WARNING]" - Rate limit/lockout events  
# - "[ERROR]" - Email/parsing failures
```

---

## License
Integrated as part of Coffee Quality Prediction System v2.0.0

---

**Last Updated:** March 26, 2024
**Version:** 2FA Implementation v1.0
