import os
import resend
import base64

BUSINESS_EMAIL = "info@sydneymotorbikes.au"

def send_rental_agreement_email(customer_email, customer_name, rental_details, attachment_path=None, cc_business=True):
    """Send rental agreement email to customer"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        sender_email = "Sydney Motorbikes <info@sydneymotorbikes.au>"
        
        params = {
            "from": sender_email,
            "to": [customer_email],
            "subject": f"Rental Agreement - {rental_details.get('bike_name')}",
            "html": f"""
            <h2>Rental Agreement Confirmation</h2>
            <p>Dear {customer_name},</p>
            <p>Thank you for renting with Sydney Motorbikes!</p>
            <h3>Rental Details:</h3>
            <ul>
                <li><strong>Bike:</strong> {rental_details.get('bike_name')}</li>
                <li><strong>Start Date:</strong> {rental_details.get('start_date')}</li>
                <li><strong>End Date:</strong> {rental_details.get('end_date')}</li>
                <li><strong>Daily Rate:</strong> ${rental_details.get('daily_rate', 0):.2f}</li>
                <li><strong>Total Amount:</strong> ${rental_details.get('total_amount', 0):.2f}</li>
            </ul>
            <p>Please review the attached rental agreement.</p>
            <p>If you have any questions, please contact us at {BUSINESS_EMAIL}.</p>
            <p>Best regards,<br>Sydney Motorbikes Team<br>ABN: 79 580 956 804</p>
            """
        }
        
        if cc_business:
            params["cc"] = [BUSINESS_EMAIL]
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                file_content = f.read()
            params["attachments"] = [{
                "filename": os.path.basename(attachment_path),
                "content": base64.b64encode(file_content).decode('utf-8')
            }]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_esignature_request(customer_email, customer_name, rental_id, rental_details, signing_url):
    """Send e-signature request email to customer with link to sign agreement"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        # Use verified sender email - update this to your verified domain in Resend
        sender_email = "Sydney Motorbikes <info@sydneymotorbikes.au>"
        
        params = {
            "from": sender_email,
            "to": [customer_email],
            "cc": [BUSINESS_EMAIL],
            "subject": f"Sign Your Rental Agreement - {rental_details.get('bike_name')}",
            "html": f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #2c3e50; color: white; padding: 20px; text-align: center; }}
                    .content {{ background-color: #f9f9f9; padding: 30px; border-radius: 5px; margin-top: 20px; }}
                    .button {{ display: inline-block; background-color: #3498db; color: white; padding: 15px 30px; 
                               text-decoration: none; border-radius: 5px; margin: 20px 0; font-weight: bold; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #777; }}
                    .details {{ background-color: white; padding: 15px; border-left: 4px solid #3498db; margin: 20px 0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Sydney Motorbikes</h1>
                        <p>ABN: 79 580 956 804</p>
                    </div>
                    <div class="content">
                        <h2>Sign Your Rental Agreement</h2>
                        <p>Dear {customer_name},</p>
                        <p>Thank you for choosing Sydney Motorbikes! Your rental is almost ready.</p>
                        <p>Please review and electronically sign your rental agreement by clicking the button below:</p>
                        
                        <div style="text-align: center;">
                            <a href="{signing_url}" class="button">SIGN AGREEMENT NOW</a>
                        </div>
                        
                        <div class="details">
                            <h3>Rental Details:</h3>
                            <ul>
                                <li><strong>Bike:</strong> {rental_details.get('bike_name')}</li>
                                <li><strong>Start Date:</strong> {rental_details.get('start_date')}</li>
                                <li><strong>End Date:</strong> {rental_details.get('end_date')}</li>
                                <li><strong>Daily Rate:</strong> ${rental_details.get('daily_rate', 0):.2f}</li>
                                <li><strong>Total Amount:</strong> ${rental_details.get('total_amount', 0):.2f}</li>
                            </ul>
                        </div>
                        
                        <p><strong>Important:</strong> You'll need to sign the agreement before picking up your bike.</p>
                        <p>If you have any questions, please contact us at {BUSINESS_EMAIL} or call us.</p>
                    </div>
                    <div class="footer">
                        <p>Sydney Motorbikes<br>
                        2/65 Denman Avenue, Wiley Park NSW 2195<br>
                        Email: {BUSINESS_EMAIL}</p>
                    </div>
                </div>
            </body>
            </html>
            """
        }
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_bike_swap_notification(customer_email, customer_name, swap_details, cc_business=True):
    """Send bike swap notification email"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        sender_email = "Sydney Motorbikes <info@sydneymotorbikes.au>"
        
        params = {
            "from": sender_email,
            "to": [customer_email],
            "subject": "Bike Swap Confirmation",
            "html": f"""
            <h2>Bike Swap Confirmation</h2>
            <p>Dear {customer_name},</p>
            <p>Your bike swap has been processed successfully.</p>
            <h3>Swap Details:</h3>
            <ul>
                <li><strong>Previous Bike:</strong> {swap_details.get('old_bike')}</li>
                <li><strong>New Bike:</strong> {swap_details.get('new_bike')}</li>
                <li><strong>Swap Date:</strong> {swap_details.get('swap_date')}</li>
                <li><strong>Reason:</strong> {swap_details.get('reason')}</li>
            </ul>
            <p>Please inspect your new bike and contact us at {BUSINESS_EMAIL} if you have any concerns.</p>
            <p>Best regards,<br>Sydney Motorbikes Team<br>ABN: 79 580 956 804</p>
            """
        }
        
        if cc_business:
            params["cc"] = [BUSINESS_EMAIL]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_payment_receipt(customer_email, customer_name, payment_details, attachment_path=None, cc_business=True):
    """Send payment receipt email"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        sender_email = "Sydney Motorbikes <info@sydneymotorbikes.au>"
        
        params = {
            "from": sender_email,
            "to": [customer_email],
            "subject": f"Payment Receipt - ${payment_details.get('amount', 0):.2f}",
            "html": f"""
            <h2>Payment Receipt</h2>
            <p>Dear {customer_name},</p>
            <p>Thank you for your payment!</p>
            <h3>Payment Details:</h3>
            <ul>
                <li><strong>Amount:</strong> ${payment_details.get('amount', 0):.2f}</li>
                <li><strong>Payment Date:</strong> {payment_details.get('payment_date')}</li>
                <li><strong>Payment Type:</strong> {payment_details.get('payment_type')}</li>
                <li><strong>Payment Method:</strong> {payment_details.get('payment_method')}</li>
                <li><strong>Reference:</strong> {payment_details.get('reference', 'N/A')}</li>
            </ul>
            <p>Please keep this receipt for your records.</p>
            <p>Best regards,<br>Sydney Motorbikes Team<br>ABN: 79 580 956 804<br>Email: {BUSINESS_EMAIL}</p>
            """
        }
        
        if cc_business:
            params["cc"] = [BUSINESS_EMAIL]
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                file_content = f.read()
            params["attachments"] = [{
                "filename": os.path.basename(attachment_path),
                "content": base64.b64encode(file_content).decode('utf-8')
            }]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_custom_email(to_email, to_name, subject, message, attachment_path=None, cc_business=True):
    """Send a custom email with optional attachment"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        sender_email = "Sydney Motorbikes <info@sydneymotorbikes.au>"
        
        # Format message as HTML with proper styling
        html_message = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; text-align: center; }}
                .content {{ background-color: #f9f9f9; padding: 30px; border-radius: 5px; margin-top: 20px; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #777; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Sydney Motorbikes</h1>
                    <p>ABN: 79 580 956 804</p>
                </div>
                <div class="content">
                    <p>Dear {to_name},</p>
                    {message.replace(chr(10), '<br>')}
                </div>
                <div class="footer">
                    <p>Sydney Motorbikes<br>
                    2/65 Denman Avenue, Wiley Park NSW 2195<br>
                    Email: {BUSINESS_EMAIL}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        params = {
            "from": sender_email,
            "to": [to_email],
            "subject": subject,
            "html": html_message
        }
        
        if cc_business:
            params["cc"] = [BUSINESS_EMAIL]
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                file_content = f.read()
            params["attachments"] = [{
                "filename": os.path.basename(attachment_path),
                "content": base64.b64encode(file_content).decode('utf-8')
            }]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}
