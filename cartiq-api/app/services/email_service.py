from fastapi.templating import Jinja2Templates
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiosmtplib
import uuid
from datetime import datetime
from config import SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM_EMAIL, SMTP_TLS
import asyncio

templates = Jinja2Templates(directory="templates")

async def send_email(
    to_email: str,
    subject: str,
    template: str,
    context: dict
):
    """Send an email using SMTP asynchronously"""
    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = SMTP_FROM_EMAIL
    msg['To'] = to_email
    
    # Generate unique Message-ID
    message_id = f"<{uuid.uuid4()}@cartiq.local>"
    msg['Message-ID'] = message_id
    
    # Add headers to prevent threading
    msg['X-Entity-Ref-ID'] = str(uuid.uuid4())
    msg['X-Auto-Response-Suppress'] = 'All'
    msg['Precedence'] = 'bulk'
    msg['Auto-Submitted'] = 'auto-generated'
    
    # Render email template
    html_content = templates.get_template(template).render(context)
    
    # Attach HTML content
    msg.attach(MIMEText(html_content, 'html'))

    print(f"Sending email to {to_email} with subject {subject} and template {template}")
    
    # Send email asynchronously
    await aiosmtplib.send(
        msg,
        hostname=SMTP_HOST,
        port=SMTP_PORT,
        username=SMTP_USERNAME,
        password=SMTP_PASSWORD,
        use_tls=False,  # Don't use TLS initially for STARTTLS
        start_tls=SMTP_TLS  # Enable STARTTLS upgrade if configured
    )

if __name__ == "__main__":
    asyncio.run(send_email(
        to_email="test@test.com",
        subject="Test Email",
        template="test.html",
        context={}
    )) 