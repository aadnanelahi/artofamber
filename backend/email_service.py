from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import os

class EmailService:
    def __init__(self):
        self.api_key = os.getenv('SENDGRID_API_KEY')
        self.sender_email = os.getenv('SENDER_EMAIL', 'noreply@amberdevelopments.com')
        self.sg = SendGridAPIClient(self.api_key) if self.api_key else None

    async def send_payment_reminder(self, recipient_email: str, client_name: str, property_unit: str, amount: float, due_date: str):
        if not self.sg:
            print(f"SendGrid not configured. Would send reminder to {recipient_email}")
            return False
        
        html_content = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: 'Inter', sans-serif; background-color: #FAFAF9; padding: 20px; }}
                    .container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                    .header {{ background: linear-gradient(135deg, #8B1538 0%, #4A0E2A 100%); color: white; padding: 30px; text-align: center; }}
                    .content {{ padding: 30px; }}
                    .amount {{ font-size: 32px; color: #8B1538; font-weight: bold; margin: 20px 0; }}
                    .button {{ display: inline-block; background-color: #8B1538; color: white; padding: 12px 30px; text-decoration: none; border-radius: 8px; margin-top: 20px; }}
                    .footer {{ background-color: #F5F5F4; padding: 20px; text-align: center; font-size: 12px; color: #57534E; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Payment Reminder</h1>
                        <p>Amber Developments</p>
                    </div>
                    <div class="content">
                        <p>Dear {client_name},</p>
                        <p>This is a friendly reminder that you have an upcoming payment for your property <strong>{property_unit}</strong>.</p>
                        <p><strong>Due Date:</strong> {due_date}</p>
                        <div class="amount">${amount:,.2f} USD</div>
                        <p>Please ensure payment is made by the due date to avoid any late fees.</p>
                        <a href="#" class="button">Make Payment</a>
                    </div>
                    <div class="footer">
                        <p>Amber Developments - Premium Real Estate Solutions</p>
                        <p>This is an automated message. Please do not reply to this email.</p>
                    </div>
                </div>
            </body>
        </html>
        """

        message = Mail(
            from_email=self.sender_email,
            to_emails=recipient_email,
            subject=f'Payment Reminder - {property_unit}',
            html_content=html_content
        )

        try:
            response = self.sg.send(message)
            return response.status_code == 202
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False

email_service = EmailService()
