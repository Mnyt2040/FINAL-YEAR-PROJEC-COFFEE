#!/usr/bin/env python
"""
configure_email.py - Configure email settings for 2FA
Run with: python configure_email.py
"""

import os
import sys

def configure_email():
    """Configure email settings for 2FA"""

    print("☕ Coffee Quality System - Email Configuration for 2FA")
    print("=" * 60)
    print("\n📧 This will configure email delivery for 2FA codes")
    print("   Users will receive OTP codes via email instead of on-screen display")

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
    if not app_password or len(app_password.replace(' ', '')) < 10:
        print("❌ Please enter a valid app password")
        return False

    # Create environment variables file
    env_content = f'''# Email configuration for Coffee Quality System 2FA
# Set these environment variables before running the app

# Enable email delivery for 2FA codes
set COFFEE_EMAIL_ENABLED=true

# Gmail SMTP settings
set COFFEE_EMAIL_HOST=smtp.gmail.com
set COFFEE_EMAIL_PORT=587
set COFFEE_EMAIL_USERNAME={email}
set COFFEE_EMAIL_PASSWORD={app_password}
set COFFEE_EMAIL_FROM={email}

# Alternative format for PowerShell:
# $env:COFFEE_EMAIL_ENABLED = "true"
# $env:COFFEE_EMAIL_HOST = "smtp.gmail.com"
# $env:COFFEE_EMAIL_PORT = "587"
# $env:COFFEE_EMAIL_USERNAME = "{email}"
# $env:COFFEE_EMAIL_PASSWORD = "{app_password}"
# $env:COFFEE_EMAIL_FROM = "{email}"
'''

    with open('email_config.bat', 'w') as f:
        f.write(env_content)

    print("\n✅ Email configuration saved to 'email_config.bat'")
    print(f"📧 OTP codes will be sent to: {email}")
    print("\n🚀 Next steps:")
    print("   1. Run: email_config.bat")
    print("   2. Then run: streamlit run app.py")
    print("   3. Users will now receive 2FA codes via email!")

    return True

if __name__ == "__main__":
    try:
        configure_email()
    except KeyboardInterrupt:
        print("\n❌ Configuration cancelled")
    except Exception as e:
        print(f"\n❌ Error: {e}")