import os
import resend

def send_rental_agreement_email(customer_email, customer_name, rental_details, attachment_path=None):
    """Send rental agreement email to customer"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        params = {
            "from": "Sydney Motorbikes <onboarding@resend.dev>",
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
            <p>If you have any questions, please contact us.</p>
            <p>Best regards,<br>Sydney Motorbikes Team</p>
            """
        }
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                file_content = f.read()
            params["attachments"] = [{
                "filename": os.path.basename(attachment_path),
                "content": list(file_content)
            }]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_bike_swap_notification(customer_email, customer_name, swap_details):
    """Send bike swap notification email"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        params = {
            "from": "Sydney Motorbikes <onboarding@resend.dev>",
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
            <p>Please inspect your new bike and contact us if you have any concerns.</p>
            <p>Best regards,<br>Sydney Motorbikes Team</p>
            """
        }
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}


def send_payment_receipt(customer_email, customer_name, payment_details, attachment_path=None):
    """Send payment receipt email"""
    resend.api_key = os.environ.get("RESEND_API_KEY")
    
    if not resend.api_key:
        return {"success": False, "error": "RESEND_API_KEY not configured"}
    
    try:
        params = {
            "from": "Sydney Motorbikes <onboarding@resend.dev>",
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
            <p>Best regards,<br>Sydney Motorbikes Team</p>
            """
        }
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                file_content = f.read()
            params["attachments"] = [{
                "filename": os.path.basename(attachment_path),
                "content": list(file_content)
            }]
        
        email = resend.Emails.send(params)
        return {"success": True, "id": email.get("id")}
    except Exception as e:
        return {"success": False, "error": str(e)}
