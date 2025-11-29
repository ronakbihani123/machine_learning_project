import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(to_email, subject, html_body, app_config):
    """Send email using SMTP."""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = app_config['MAIL_DEFAULT_SENDER']
        msg['To'] = to_email
        
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        # Connect to SMTP server
        with smtplib.SMTP(app_config['MAIL_SERVER'], app_config['MAIL_PORT']) as server:
            server.starttls()
            server.login(app_config['MAIL_USERNAME'], app_config['MAIL_PASSWORD'])
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Email sending failed: {e}")
        return False

def send_verification_email(to_email, name, token, app_config):
    """Send verification email."""
    verification_url = f"http://127.0.0.1:5000/auth/verify/{token}"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
            <h2 style="color: #4f46e5;">Welcome to Health Risk Analyzer!</h2>
            <p>Hello {name},</p>
            <p>Thank you for registering with our Multi-Disease Prediction System.</p>
            <p>Please click the button below to verify your email address:</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{verification_url}" 
                   style="background-color: #4f46e5; color: white; padding: 12px 30px; 
                          text-decoration: none; border-radius: 5px; display: inline-block;">
                    Verify Email
                </a>
            </div>
            <p>Or copy this link: <a href="{verification_url}">{verification_url}</a></p>
            <p>If you didn't create an account, please ignore this email.</p>
            <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
            <p style="font-size: 12px; color: #666;">
                This is an automated email. Please do not reply.
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, "Verify Your Email - Health Risk Analyzer", html_body, app_config)

def send_password_reset_email(to_email, name, token, app_config):
    """Send password reset email."""
    reset_url = f"http://127.0.0.1:5000/auth/reset-password/{token}"
    
    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
            <h2 style="color: #4f46e5;">Password Reset Request</h2>
            <p>Hello {name},</p>
            <p>We received a request to reset your password.</p>
            <p>Click the button below to reset your password:</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{reset_url}" 
                   style="background-color: #ef4444; color: white; padding: 12px 30px; 
                          text-decoration: none; border-radius: 5px; display: inline-block;">
                    Reset Password
                </a>
            </div>
            <p>Or copy this link: <a href="{reset_url}">{reset_url}</a></p>
            <p><strong>This link will expire in 1 hour.</strong></p>
            <p>If you didn't request a password reset, please ignore this email.</p>
            <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
            <p style="font-size: 12px; color: #666;">
                This is an automated email. Please do not reply.
            </p>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, "Password Reset - Health Risk Analyzer", html_body, app_config)