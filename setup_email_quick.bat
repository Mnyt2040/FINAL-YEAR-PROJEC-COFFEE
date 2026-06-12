@echo off
REM Coffee Quality System - Email 2FA Configuration
REM Edit the values below with your Gmail credentials

REM ===== EDIT THESE VALUES =====
set YOUR_GMAIL=ashrafmutebi891@gmail.com
set YOUR_APP_PASSWORD=your-16-char-app-password

REM ===== DO NOT EDIT BELOW =====
set COFFEE_EMAIL_ENABLED=true
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME=%YOUR_GMAIL%
set COFFEE_EMAIL_PASSWORD=%YOUR_APP_PASSWORD%
set COFFEE_EMAIL_FROM=%YOUR_GMAIL%

echo.
echo ===============================================
echo ☕ EMAIL 2FA CONFIGURATION COMPLETE
echo ===============================================
echo.
echo 📧 OTP codes will be sent to: %YOUR_GMAIL%
echo 📱 Check your phone's Gmail app for codes!
echo.
echo 🚀 Ready to run the app:
echo    streamlit run app.py
echo.
echo 🔐 Login with:
echo    Email: ashrafmutebi891@gmail.com
echo    Password: Mnyt2040
echo    2FA Code: Check your email!
echo.
echo ⚠️  IMPORTANT: Edit YOUR_APP_PASSWORD above with your real Gmail app password
echo.
pause