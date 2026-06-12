#!/usr/bin/env python
"""
setup_email_2fa.py - Quick email setup for 2FA testing
Run with: python setup_email_2fa.py
"""

import os
import sys
import subprocess

def setup_gmail_2fa():
    """Guide user through Gmail 2FA setup"""

    print("☕ Coffee Quality System - Email 2FA Setup")
    print("=" * 50)

    print("\n📧 This will enable email OTP for 2FA login")
    print("   OTP codes will be sent to your email instead of displayed on screen")

    print("\n🔧 Gmail Setup Required:")
    print("   1. Go to: https://myaccount.google.com/security")
    print("   2. Enable '2-Step Verification'")
    print("   3. Go to 'App passwords'")
    print("   4. Select 'Mail' and 'Windows Computer'")
    print("   5. Google gives you a 16-character password")

    # Get user input
    email = input("\n📧 Enter your Gmail address: ").strip()
    if not email or '@gmail.com' not in email:
        print("❌ Please enter a valid Gmail address")
        return False

    app_password = input("🔑 Enter your 16-character App Password: ").strip()
    if not app_password or len(app_password) != 16:
        print("❌ App password should be 16 characters")
        return False

    # Set environment variables
    print("\n⚙️ Setting up environment variables...")

    # Windows PowerShell command
    ps_command = f'''
$env:COFFEE_EMAIL_ENABLED = "true"
$env:COFFEE_EMAIL_HOST = "smtp.gmail.com"
$env:COFFEE_EMAIL_PORT = "587"
$env:COFFEE_EMAIL_USERNAME = "{email}"
$env:COFFEE_EMAIL_PASSWORD = "{app_password}"
$env:COFFEE_EMAIL_FROM = "{email}"
Write-Host "✅ Email 2FA configured!"
Write-Host "📧 OTP codes will be sent to: {email}"
Write-Host ""
Write-Host "🚀 To test, run:"
Write-Host "   streamlit run app.py"
Write-Host ""
Write-Host "Then login with:"
Write-Host "   Username: admin"
Write-Host "   Password: admin123"
Write-Host ""
Write-Host "Check your email for the OTP code!"
'''

    # Create a PowerShell script
    with open('set_email_env.ps1', 'w') as f:
        f.write(ps_command)

    print("✅ Created set_email_env.ps1")
    print("✅ Email configuration saved")

    # Also create a batch file for cmd
    batch_command = f'''@echo off
set COFFEE_EMAIL_ENABLED=true
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME={email}
set COFFEE_EMAIL_PASSWORD={app_password}
set COFFEE_EMAIL_FROM={email}
echo ✅ Email 2FA configured!
echo 📧 OTP codes will be sent to: {email}
echo.
echo 🚀 To test, run:
echo    streamlit run app.py
echo.
echo Then login with:
echo    Username: admin
echo    Password: admin123
echo.
echo Check your email for the OTP code!
pause
'''

    with open('set_email_env.bat', 'w') as f:
        f.write(batch_command)

    print("✅ Created set_email_env.bat")
    print("\n" + "=" * 50)
    print("🎉 Email 2FA Setup Complete!")
    print("=" * 50)
    print(f"📧 OTP codes will be sent to: {email}")
    print("\n🚀 Next steps:")
    print("   1. Run: .\\set_email_env.bat (or .\\set_email_env.ps1)")
    print("   2. Then run: streamlit run app.py")
    print("   3. Login with admin/admin123")
    print("   4. Check your email for OTP code!")

    return True

def test_email_config():
    """Test current email configuration"""
    print("\n🧪 Testing Email Configuration...")

    from config import EMAIL_ENABLED, EMAIL_HOST, EMAIL_PORT, EMAIL_USERNAME

    print(f"📧 EMAIL_ENABLED: {EMAIL_ENABLED}")
    print(f"📧 EMAIL_HOST: {EMAIL_HOST}")
    print(f"📧 EMAIL_PORT: {EMAIL_PORT}")
    print(f"📧 EMAIL_USERNAME: {'***' + EMAIL_USERNAME[-10:] if EMAIL_USERNAME != 'your-email@gmail.com' else 'Not configured'}")

    if EMAIL_ENABLED:
        print("✅ Email system is ENABLED - OTP will be sent via email")
        return True
    else:
        print("⚠️  Email system is DISABLED - OTP will be displayed on screen")
        print("   Run setup to enable email OTP")
        return False

def main():
    """Main setup function"""
    print("☕ Coffee Quality System - 2FA Email Setup")
    print("=" * 50)

    # Check current status
    test_email_config()

    choice = input("\n🔧 Do you want to set up Gmail for email OTP? (y/n): ").strip().lower()

    if choice == 'y':
        if setup_gmail_2fa():
            print("\n🎯 Ready to test!")
            print("   Run the batch file, then start the app")
        else:
            print("❌ Setup failed. Please try again.")
    else:
        print("ℹ️  Staying in development mode (OTP displayed on screen)")
        print("   To enable email later, run this script again")

if __name__ == "__main__":
    main()
