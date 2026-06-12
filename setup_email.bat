@echo off
echo ☕ Coffee Quality System - Email 2FA Setup
echo ==================================================
echo.
echo 📧 This will enable email OTP for 2FA login
echo    OTP codes will be sent to your email instead of displayed on screen
echo.
echo 🔧 Gmail Setup Required:
echo    1. Go to: https://myaccount.google.com/security
echo    2. Enable '2-Step Verification'
echo    3. Go to 'App passwords'
echo    4. Select 'Mail' and 'Windows Computer'
echo    5. Google gives you a 16-character password
echo.
echo 📝 Replace the values below with your Gmail credentials:
echo.

REM ===== CONFIGURE THESE VALUES =====
set YOUR_GMAIL_ADDRESS=your-email@gmail.com
set YOUR_APP_PASSWORD=xxxx-xxxx-xxxx-xxxx

REM ===== DO NOT EDIT BELOW THIS LINE =====
set COFFEE_EMAIL_ENABLED=true
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME=%YOUR_GMAIL_ADDRESS%
set COFFEE_EMAIL_PASSWORD=%YOUR_APP_PASSWORD%
set COFFEE_EMAIL_FROM=%YOUR_GMAIL_ADDRESS%

echo ✅ Email 2FA configured!
echo 📧 OTP codes will be sent to: %YOUR_GMAIL_ADDRESS%
echo.
echo 🚀 To test, run:
echo    streamlit run app.py
echo.
echo Then login with:
echo    Username: admin
echo    Password: admin123
echo.
echo Check your email for the OTP code!
echo.
pause