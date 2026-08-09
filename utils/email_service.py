"""
utils/email_service.py
------------------------
Composes and sends the personalized recruitment email with the offer
letter PDF attached.

Supports two modes (controlled by EMAIL_MODE env var):
  - "demo": simulates sending. No real SMTP connection is made, so the
    app is fully demoable without email credentials.
  - "live": sends a real email via SMTP using the configured credentials.
"""

import smtplib
import ssl
from email.message import EmailMessage
import os


def build_email_content(candidate, company_name, hr_name):
    """Builds the subject and personalized body text for the recruitment email."""
    subject = f"Your Offer Letter from {company_name} - {candidate['job_role']} Position"
    body = f"""Dear {candidate['full_name']},

Congratulations! We are delighted to inform you that you have been selected
for the position of {candidate['job_role']} at {company_name}.

Please find your official offer letter attached to this email. It contains
the complete details of your offer, including your position, joining date,
and other relevant information.

We kindly request you to review the offer letter and confirm your
acceptance by replying to this email at your earliest convenience.

If you have any questions, feel free to reach out to our HR team.

We are excited to welcome you aboard and look forward to a great journey
together.

Warm regards,
{hr_name}
HR Recruitment Team
{company_name}
"""
    return subject, body


def send_offer_email(candidate, pdf_path, config):
    """
    Sends the recruitment email with the offer letter attached.
    Returns a tuple: (success: bool, status_message: str)
    """
    subject, body = build_email_content(candidate, config.COMPANY_NAME, config.HR_SIGNATORY_NAME)

    if config.EMAIL_MODE == "demo":
        # Demo mode: no real email is sent. This lets the app be fully
        # demoed/presented without needing live email credentials.
        return True, "Sent (Demo Mode)"

    if not config.MAIL_USERNAME or not config.MAIL_PASSWORD:
        return False, "Failed (Missing email credentials)"

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{config.MAIL_SENDER_NAME} <{config.MAIL_USERNAME}>"
        msg["To"] = candidate["email"]
        msg.set_content(body)

        with open(pdf_path, "rb") as f:
            pdf_data = f.read()
        filename = os.path.basename(pdf_path)
        msg.add_attachment(pdf_data, maintype="application", subtype="pdf", filename=filename)

        context = ssl.create_default_context()
        with smtplib.SMTP(config.MAIL_SERVER, config.MAIL_PORT) as server:
            if config.MAIL_USE_TLS:
                server.starttls(context=context)
            server.login(config.MAIL_USERNAME, config.MAIL_PASSWORD)
            server.send_message(msg)

        return True, "Sent"

    except Exception as e:
        return False, f"Failed ({str(e)[:120]})"
