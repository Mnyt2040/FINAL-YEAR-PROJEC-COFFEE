# auth_utils.py
"""
Authentication utilities for 2FA and OTP management
"""

import secrets
import string
import smtplib
import logging
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Tuple, Optional
from config import EMAIL_ENABLED, EMAIL_HOST, EMAIL_PORT, EMAIL_USERNAME, EMAIL_PASSWORD, EMAIL_FROM_ADDRESS

logger = logging.getLogger(__name__)


def _smtp_looks_unconfigured() -> bool:
    """True if default/placeholder Gmail values are still in use."""
    u = (EMAIL_USERNAME or "").strip().lower()
    p = (EMAIL_PASSWORD or "").strip()
    return (
        not u
        or u == "your-email@gmail.com"
        or not p
        or p == "your-app-password"
    )


def generate_otp(length: int = 6) -> str:
    """Generate a random OTP of specified length using digits only.
    
    Args:
        length: Length of OTP (default 6 digits)
        
    Returns:
        A string of random digits
    """
    return ''.join(secrets.choice(string.digits) for _ in range(length))


def send_otp_email(
    email: str, otp: str, username: str, role: str = "user"
) -> Tuple[bool, str, Optional[str]]:
    """Send OTP via email.

    Returns:
        (success, message, otp_for_ui). When SMTP is skipped or fails, ``otp_for_ui`` is set
        so the Streamlit app can show the code (dev / fallback). On pure SMTP success it is None.
    """

    if not EMAIL_ENABLED:
        logger.info("EMAIL_ENABLED=false; OTP delivery via app UI for %s", email)
        return True, "email_disabled_dev_mode", otp

    if _smtp_looks_unconfigured():
        logger.warning(
            "SMTP not configured (placeholder or empty COFFEE_EMAIL_*); OTP via app UI for %s",
            email,
        )
        return True, "smtp_not_configured", otp

    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = '☕ Coffee Quality System - 2FA Verification Code'
        msg['From'] = EMAIL_FROM_ADDRESS
        msg['To'] = email
        
        # HTML content
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h2 style="color: #6f4e37; text-align: center;">☕ Coffee Quality System</h2>
                    <h3 style="color: #333;">Two-Factor Authentication</h3>
                    
                    <p style="color: #555; font-size: 14px;">
                        Hello <strong>{username or email}</strong> ({role.title()}),
                    </p>
                    
                    <p style="color: #555; font-size: 14px;">
                        Your 2FA verification code is:
                    </p>
                    
                    <div style="background-color: #f0f0f0; padding: 20px; text-align: center; margin: 20px 0; border-radius: 8px; border-left: 4px solid #6f4e37;">
                        <h1 style="color: #6f4e37; letter-spacing: 5px; margin: 0; font-family: 'Courier New', monospace;">
                            {otp}
                        </h1>
                    </div>
                    
                    <p style="color: #999; font-size: 12px;">
                        <strong>This code will expire in 10 minutes.</strong>
                    </p>
                    
                    <p style="color: #555; font-size: 14px;">
                        If you didn't request this code, please ignore this email and contact your administrator.
                    </p>
                    
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    
                    <p style="color: #999; font-size: 12px; text-align: center;">
                        Coffee Quality Prediction System<br>
                        Secure Authentication Protocol
                    </p>
                </div>
            </body>
        </html>
        """
        
        # Plain text fallback
        text = f"""
Coffee Quality System - 2FA Verification

Hello {username or email} ({role.title()}),

Your 2FA verification code is: {otp}

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

---
Coffee Quality Prediction System
"""
        
        part1 = MIMEText(text, 'plain')
        part2 = MIMEText(html, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        # Send email
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            if EMAIL_PORT == 587:  # TLS
                server.starttls()
            server.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            server.send_message(msg)
        
        logger.info("OTP email sent successfully to %s", email)
        return True, "OTP email sent successfully", None

    except Exception as e:
        err = str(e)
        logger.warning(
            "SMTP failed for %s (%s); falling back to in-app OTP display",
            email,
            err,
        )
        # Still return success so login can continue; UI shows the OTP.
        return True, err, otp


def verify_otp(stored_otp: str, provided_otp: str, otp_timestamp: Optional[str], 
               max_age_minutes: int = 10) -> Tuple[bool, str]:
    """Verify OTP against stored OTP.
    
    Args:
        stored_otp: The OTP stored in database
        provided_otp: The OTP provided by user
        otp_timestamp: Timestamp when OTP was generated
        max_age_minutes: Maximum age of OTP in minutes (default 10)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    
    # Check if OTP exists
    if not stored_otp:
        return False, "No OTP found. Please request a new one."
    
    # Check if OTP has expired
    if otp_timestamp:
        try:
            otp_time = datetime.fromisoformat(otp_timestamp)
            expiration_time = otp_time + timedelta(minutes=max_age_minutes)
            if datetime.utcnow() > expiration_time:
                return False, f"OTP expired. Please request a new code."
        except Exception as e:
            logger.error(f"Error parsing OTP timestamp: {str(e)}")
            return False, "Invalid OTP timestamp."
    
    # Verify OTP (case-insensitive, whitespace-tolerant)
    provided_clean = provided_otp.strip().upper() if provided_otp else ""
    stored_clean = stored_otp.strip().upper() if stored_otp else ""
    
    if provided_clean == stored_clean:
        return True, ""
    else:
        return False, "Incorrect OTP. Please try again."


def is_valid_email(email: str) -> bool:
    """Basic email validation.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email format is valid
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None
