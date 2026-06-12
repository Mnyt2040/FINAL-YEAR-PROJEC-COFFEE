# 📧 Email OTP Testing Guide

## 🎯 Goal: Test 2FA Login with Email OTP

Instead of displaying OTP on screen, you'll receive it via email!

---

## 📋 Step-by-Step Setup

### Step 1: Set Up Gmail App Password

**1.1 Enable 2-Step Verification:**
- Go to: https://myaccount.google.com/security
- Sign in to your Google account
- Click "2-Step Verification" → Enable it

**1.2 Generate App Password:**
- In Security settings, click "App passwords"
- Select "Mail" and "Windows Computer"
- Google generates a 16-character password: `xxxx xxxx xxxx xxxx`
- **Save this password!**

### Step 2: Configure Email in Your App

**2.1 Edit the setup file:**
- Open `setup_email.bat` in Notepad
- Replace these lines:
```batch
set YOUR_GMAIL_ADDRESS=your-email@gmail.com
set YOUR_APP_PASSWORD=xxxx-xxxx-xxxx-xxxx
```
- With your actual Gmail and app password

**2.2 Run the setup:**
```bash
# Double-click setup_email.bat or run:
.\setup_email.bat
```

**2.3 Verify configuration:**
```bash
python test_email_2fa.py
```

You should see:
```
✅ Email sent successfully!
📧 Check your email for the OTP code: 123456
```

---

## 🧪 Testing Email OTP Login

### Step 1: Start the App
```bash
streamlit run app.py
```

### Step 2: Login with 2FA
- **Username:** `admin`
- **Password:** `admin123`
- Click **Login**

### Step 3: Check Your Email
You'll see:
```
📧 Verification code sent! Check your email.
Code sent to: adm***@gmail.com
```

### Step 4: Enter OTP from Email
- Open your Gmail
- Find email from "Coffee Quality System"
- Copy the 6-digit code
- Paste it in the verification form
- Click **Verify**

### Step 5: Success! ✅
```
✅ 2FA verification successful! Welcome!
```

---

## 🔍 Troubleshooting

### Issue: "Email sending failed"
**Solutions:**
- ✅ Check Gmail credentials in `setup_email.bat`
- ✅ Verify 2-Step Verification is enabled
- ✅ Confirm App Password is correct (16 characters)
- ✅ Check Gmail spam folder

### Issue: "No email received"
**Solutions:**
- ⏰ Wait 1-2 minutes (email delivery time)
- 📧 Check spam/junk folder
- 🔄 Try "Resend Verification Code"
- 📧 Verify sender email in Gmail settings

### Issue: "SMTP Authentication failed"
**Solutions:**
- 🔑 Make sure you're using App Password, not regular password
- 🔄 Generate new App Password if needed
- 📧 Enable "Less secure app access" (if required)

### Issue: Still in development mode
**Solutions:**
- ✅ Run `.\setup_email.bat` first
- 🔄 Restart command prompt/terminal
- ✅ Check environment variables are set

---

## 📧 Email Template Preview

When you receive the OTP email, it looks like this:

```
Subject: ☕ Coffee Quality System - 2FA Verification Code

Hello admin (admin),

Your 2FA verification code is:

███████
743829

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

---
Coffee Quality Prediction System
Secure Authentication Protocol
```

---

## 🧪 Test Scenarios

| Scenario | Expected Result |
|----------|----------------|
| **Valid OTP** | ✅ Login successful |
| **Wrong OTP** | ❌ "Incorrect OTP" (up to 3 attempts) |
| **Expired OTP** | ❌ "OTP expired" (after 10 min) |
| **Max Attempts** | ⚠️ "Maximum attempts exceeded" |
| **Resend Code** | 📧 New OTP sent to email |

---

## 🔧 Quick Commands

```bash
# Setup email
.\setup_email.bat

# Test email
python test_email_2fa.py

# Start app
streamlit run app.py

# Run full test suite
python test_2fa.py
```

---

## ✅ Success Checklist

- [ ] Gmail 2-Step Verification enabled
- [ ] App Password generated (16 characters)
- [ ] `setup_email.bat` configured with your credentials
- [ ] Setup script run successfully
- [ ] Email test passed (`python test_email_2fa.py`)
- [ ] App started (`streamlit run app.py`)
- [ ] Login with admin/admin123
- [ ] OTP received in email
- [ ] OTP entered correctly
- [ ] Login successful! 🎉

---

## 📞 Need Help?

1. **Check the logs** - Look for error messages in terminal
2. **Verify credentials** - Double-check Gmail and App Password
3. **Test email separately** - Run `python test_email_2fa.py`
4. **Check Gmail settings** - Ensure App Password is active

---

**Ready to test email OTP? Follow the steps above!** 🚀
