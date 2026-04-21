import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Dict
import os


class EmailSender:
    def __init__(self, config: Dict):
        self.config = config
        self.smtp_server = config.get('smtp_server')
        self.smtp_port = config.get('smtp_port', 587)
        self.sender_email = config.get('sender_email')
        self.password = config.get('email_password')

    def send_email(self, subject: str, body: str, html_file: str = None, recipients: List[str] = None):
        if not recipients:
            print("No email recipients specified. Skipping email.")
            return
        if not self.smtp_server or not self.sender_email:
            print("Email configuration incomplete. Skipping email.")
            return

        print(f"Sending email to {len(recipients)} recipients...")

        msg = MIMEMultipart('alternative')
        msg['From'] = self.sender_email
        msg['To'] = ', '.join(recipients)
        msg['Subject'] = subject
        html_body = f"""
        <html>
            <head></head>
            <body>
                {body}
            </body>
        </html>
        """
        msg.attach(MIMEText(html_body, 'html'))

        if html_file and os.path.exists(html_file):
            with open(html_file, 'rb') as f:
                attachment = MIMEBase('application', 'octet-stream')
                attachment.set_payload(f.read())
                encoders.encode_base64(attachment)
                attachment.add_header('Content-Disposition', f'attachment; filename={os.path.basename(html_file)}')
                msg.attach(attachment)

        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                if self.password:
                    server.login(self.sender_email, self.password)
                server.send_message(msg)
            print(f"Email sent successfully to: {', '.join(recipients)}")
        except Exception as e:
            print(f"Failed to send email: {str(e)}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print("Usage: python email_sender.py <html_file> <recipient_email>")
        sys.exit(1)
    config = {
        'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
        'smtp_port': int(os.getenv('SMTP_PORT', '587')),
        'sender_email': os.getenv('SENDER_EMAIL'),
        'email_password': os.getenv('EMAIL_PASSWORD')
    }
    sender = EmailSender(config)
    sender.send_email(
        subject="Test Report",
        body="<h2>Test report attached</h2>",
        html_file=sys.argv[1],
        recipients=[sys.argv[2]]
    )
