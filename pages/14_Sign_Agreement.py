import streamlit as st
from database import get_db, close_db, Rental, Customer, Bike
from datetime import datetime
import os
from file_utils import save_uploaded_file
from esignature_handler import generate_rental_agreement_pdf, validate_signing_token, mark_token_used
from streamlit_drawable_canvas import st_canvas
from PIL import Image
import io

st.set_page_config(page_title="Sign Agreement", page_icon="✍️", layout="wide", initial_sidebar_state="collapsed")

# CRITICAL SECURITY: Hide sidebar completely so customers can't access admin pages
st.markdown("""
<style>
    [data-testid="stSidebar"] {
        display: none;
    }
    [data-testid="collapsedControl"] {
        display: none;
    }
    .main .block-container {
        max-width: 100%;
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Get rental_id and token from URL parameters
query_params = st.query_params
rental_id = query_params.get("rental_id", None)
token = query_params.get("token", None)

if not rental_id or not token:
    # Show informative message when page is accessed without parameters (e.g., from sidebar)
    col_logo, col_title = st.columns([1, 4])
    with col_logo:
        try:
            st.image("attached_assets/logo_1761496328829.jpeg", width=120)
        except:
            st.write("✍️")
    with col_title:
        st.title("Sydney Motorbikes")
        st.caption("Electronic Agreement Signing")
    
    st.divider()
    
    st.info("🔐 **This Page is For Customers Only**")
    
    st.markdown("""
    ### How to Access This Page:
    
    This page is used by customers to electronically sign their rental agreements.
    
    **For Customers:**
    - You will receive an email with a unique signing link
    - Click the "SIGN AGREEMENT NOW" button in your email
    - The link will bring you to this page with your rental details
    
    **For Staff:**
    - This page cannot be accessed from the sidebar menu
    - To send an agreement to a customer:
      1. Go to the **Rentals** page
      2. Find the rental
      3. Click the **"📧 Send Agreement"** button
      4. The customer will receive an email with their unique signing link
    
    ---
    
    📧 **Questions?** Contact us at info@sydneymotorbikes.au
    """)
    
    st.divider()
    st.caption("Sydney Motorbike Rentals Management System © 2025")
    st.stop()

db = get_db()

try:
    # Validate token
    is_valid, result = validate_signing_token(int(rental_id), token, db)
    
    if not is_valid:
        st.error(f"❌ {result}")
        st.info("Please contact Sydney Motorbikes at info@sydneymotorbikes.au if you need assistance.")
        st.stop()
    
    signing_token_record = result
    
    # Fetch rental details
    rental = db.query(Rental).filter(Rental.id == int(rental_id)).first()
    
    if not rental:
        st.error("❌ Rental not found. Please contact Sydney Motorbikes.")
        st.stop()
    
    # Check if already signed
    if rental.agreement_signed:
        st.success("✅ This agreement has already been signed!")
        st.info(f"Signed on: {rental.agreement_signed_date.strftime('%d %B %Y at %I:%M %p')}")
        st.balloons()
        st.stop()
    
    # Fetch customer and bike details
    customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
    bike = db.query(Bike).filter(Bike.id == rental.bike_id).first()
    
    if not customer or not bike:
        st.error("❌ Unable to load rental details. Please contact Sydney Motorbikes.")
        st.stop()
    
    # Professional Header
    col_logo, col_title = st.columns([1, 4])
    with col_logo:
        try:
            st.image("attached_assets/logo_1761496328829.jpeg", width=120)
        except:
            st.write("🏍️")
    with col_title:
        st.title("Sydney Motorbikes")
        st.caption("Electronic Rental Agreement Signature")
    
    st.divider()
    
    # Display Rental Information
    st.header("📋 Your Rental Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Customer Name", f"{customer.first_name} {customer.last_name}")
        st.metric("Email", customer.email)
        st.metric("Phone", customer.phone)
    
    with col2:
        st.metric("Vehicle", f"{bike.make} {bike.model}")
        st.metric("Registration", bike.rego)
        st.metric("Vehicle Type", bike.vehicle_type.title())
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Start Date", rental.start_date.strftime("%d %B %Y"))
    
    with col2:
        if rental.end_date:
            st.metric("End Date", rental.end_date.strftime("%d %B %Y"))
        else:
            st.metric("End Date", "Open-ended")
    
    with col3:
        if rental.end_date:
            days = (rental.end_date - rental.start_date).days + 1
            st.metric("Duration", f"{days} days")
        else:
            st.metric("Duration", "Ongoing")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Daily Rate", f"${rental.daily_rate:.2f}")
    
    with col2:
        st.metric("Total Amount", f"${rental.total_amount:.2f}")
    
    with col3:
        st.metric("Deposit", f"${rental.deposit_amount:.2f}" if rental.deposit_amount else "$0.00")
    
    st.divider()
    
    # Display Agreement Terms
    st.header("📄 Rental Agreement Terms & Conditions")
    
    # Get custom agreement text if exists, otherwise use default
    agreement_text = rental.agreement_text if rental.agreement_text else """
### SYDNEY MOTORBIKES — ABN: 79 580 956 804
**Scooter & E-Bike Hire Agreement**

**Business Address:** 2/65 Denman Avenue, Wiley Park NSW 2195  
**Email:** info@sydneymotorbikes.au

---

#### 1. Purpose
This agreement sets out the conditions under which Sydney Motorbikes ("the Owner") rents scooters and e-bikes to the hirer ("the Customer"). The Customer accepts these terms upon signing or electronically confirming the hire form.

#### 2. Hire Period
The hire period begins when the vehicle is collected and ends when it is returned and accepted by Sydney Motorbikes staff. Extensions must be approved before the original return time. Daily or weekly rates apply as quoted; partial-day use may still be charged as a full day.

#### 3. Payments & Bond
A refundable bond may be required before hire. Hire fees, bond and any additional charges must be paid in advance. Bonds are returned once the vehicle is inspected and found undamaged. Outstanding balances, fines or damages may be deducted from the bond.

#### 4. Condition of Vehicle
Vehicles are provided in clean and roadworthy condition. The Customer must inspect the vehicle and note any pre-existing damage before leaving. The Customer must return the vehicle in the same condition, allowing for fair wear and tear.

#### 5. Use of Vehicle
The vehicle must not be used for racing, off-road, unlawful activity, by unlisted drivers, under influence of alcohol/drugs, or to carry passengers or loads beyond legal limits. Helmets are mandatory.

#### 6. Loss, Damage & Liability
The Customer is liable for all loss or damage to the vehicle, accessories, tyres, and equipment during the hire period. In the event of accident, theft, or mechanical issue, contact Sydney Motorbikes immediately and provide a police report number if required. The Owner is not liable for personal injury or property loss.

#### 7. Maintenance & Breakdowns
Basic maintenance (oil, tyres, chain tension) is managed by Sydney Motorbikes. If a breakdown occurs through no fault of the Customer, repair or replacement will be arranged. Misuse-related faults or flat tyres may incur a call-out charge.

#### 8. Fines & Penalties
The Customer is responsible for all traffic, toll, parking or infringement notices incurred during the hire. Administrative fees may apply if the Owner receives penalty notices.

#### 9. Cancellations & Refunds
Cancellations made before collection may incur a handling fee. No refund applies for early returns. Bond refunds are processed within 3–5 business days after return inspection.

#### 10. Insurance
Sydney Motorbikes maintains Compulsory Third Party (CTP) insurance for all registered vehicles as required under NSW law. CTP insurance covers personal injury to other people involved in an accident caused by the vehicle. CTP does not cover the rider's own injuries, any property damage, or provide cover if the rider is at fault.

Sydney Motorbikes also provides Third Party Property Damage insurance, which covers damage to other people's property only. This insurance does not cover damage to the hired vehicle itself or the Customer's personal belongings.

**If the rider is at fault, an insurance excess fee of AUD $2,750 will apply.** If the hired vehicle is lost, stolen, or not returned, the Customer must pay AUD $2,750 towards the cost of replacement.

Sydney Motorbikes does not list individual riders on its insurance policy. The Customer acknowledges full financial responsibility for any loss, theft, or damage not covered by insurance.

#### 11. Data & Privacy
Customer information is collected solely for hire management and will not be shared except as required by law or insurance claims.

#### 12. Governing Law
This agreement is governed by the laws of New South Wales, Australia. Disputes will be handled in NSW courts or tribunals.

#### 13. Acknowledgement
By hiring from Sydney Motorbikes, the Customer confirms they hold a valid licence, understand safety requirements, and agree to pay all applicable fees, charges, and penalties.
"""
    
    with st.expander("🔍 Click to Read Full Agreement Terms", expanded=True):
        st.markdown(agreement_text)
    
    st.divider()
    
    # Signature Section
    st.header("✍️ Electronic Signature")
    
    st.info("📝 By signing below, you confirm that you have read and agree to all the terms and conditions outlined in this rental agreement.")
    
    # Customer Name
    signature_name = st.text_input(
        "Full Name",
        value=f"{customer.first_name} {customer.last_name}",
        help="Confirm your full name"
    )
    
    # Signature Drawing Pad
    st.write("**Draw Your Signature Below:**")
    st.caption("Use your mouse or touchscreen to sign in the box below")
    
    canvas_result = st_canvas(
        fill_color="rgba(255, 255, 255, 0)",
        stroke_width=3,
        stroke_color="#000000",
        background_color="#FFFFFF",
        height=150,
        width=600,
        drawing_mode="freedraw",
        key=f"signature_canvas_{rental.id}",
    )
    
    # Agreement checkbox
    agree_checkbox = st.checkbox(
        "✅ I have read and agree to the terms and conditions",
        help="You must check this box to sign the agreement"
    )
    
    st.divider()
    
    # Check if signature was drawn
    has_signature = canvas_result.image_data is not None and canvas_result.image_data.max() > 0
    
    # Submit Button
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("🖊️ SIGN AGREEMENT", type="primary", use_container_width=True, disabled=not agree_checkbox or not signature_name or not has_signature):
            if signature_name.strip().lower() != f"{customer.first_name} {customer.last_name}".strip().lower():
                st.error("❌ The signature name must match the customer name on file.")
            else:
                try:
                    # Create directories
                    os.makedirs("uploads/signed_agreements", exist_ok=True)
                    os.makedirs("uploads/signatures", exist_ok=True)
                    
                    # Save signature image
                    signature_filename = f"signature_rental_{rental.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    signature_path = os.path.join("uploads/signatures", signature_filename)
                    
                    # Convert canvas to image
                    signature_img = Image.fromarray(canvas_result.image_data.astype('uint8'), 'RGBA')
                    signature_img.save(signature_path)
                    
                    # Copy PDF template to signed agreements folder
                    import shutil
                    pdf_template = "attached_assets/Sydney_Motorbikes_Terms_Conditions_v6_1761559188686.pdf"
                    pdf_filename = f"signed_agreement_rental_{rental.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    pdf_path = os.path.join("uploads/signed_agreements", pdf_filename)
                    
                    if os.path.exists(pdf_template):
                        # Use PyPDF2 to add signature to PDF
                        from PyPDF2 import PdfReader, PdfWriter
                        from reportlab.pdfgen import canvas as pdf_canvas
                        from reportlab.lib.pagesizes import letter
                        
                        # Create an overlay with signature, name, and date
                        packet = io.BytesIO()
                        can = pdf_canvas.Canvas(packet, pagesize=letter)
                        
                        # Add customer name
                        can.drawString(150, 110, f"{customer.first_name} {customer.last_name}")
                        # Add date
                        can.drawString(150, 85, datetime.now().strftime("%d/%m/%Y"))
                        # Add signature image
                        can.drawImage(signature_path, 150, 130, width=200, height=50, preserveAspectRatio=True, mask='auto')
                        can.save()
                        
                        # Read template PDF
                        template_pdf = PdfReader(pdf_template)
                        output = PdfWriter()
                        
                        # Get overlay
                        packet.seek(0)
                        overlay_pdf = PdfReader(packet)
                        
                        # Merge last page with signature
                        for i, page in enumerate(template_pdf.pages):
                            if i == len(template_pdf.pages) - 1:  # Last page
                                page.merge_page(overlay_pdf.pages[0])
                            output.add_page(page)
                        
                        # Write output
                        with open(pdf_path, "wb") as output_file:
                            output.write(output_file)
                    else:
                        # Fallback: Use old method
                        rental_data = {
                            'start_date': rental.start_date.strftime("%d %B %Y"),
                            'daily_rate': rental.daily_rate,
                            'total_amount': rental.total_amount,
                            'deposit_amount': rental.deposit_amount or 0
                        }
                        customer_data = {
                            'first_name': customer.first_name,
                            'last_name': customer.last_name
                        }
                        bike_data = {
                            'make': bike.make,
                            'model': bike.model,
                            'rego': bike.rego
                        }
                        generate_rental_agreement_pdf(rental_data, customer_data, bike_data, pdf_path)
                    
                    # Update rental record
                    rental.agreement_signed = True
                    rental.signed_agreement_file = pdf_path
                    rental.agreement_signed_date = datetime.now()
                    
                    # Mark token as used
                    mark_token_used(signing_token_record, db)
                    
                    db.commit()
                    
                    st.success("✅ **Agreement signed successfully!**")
                    st.balloons()
                    
                    st.info(f"""
**Thank you, {customer.first_name}!**

Your rental agreement has been signed and saved.

You can now proceed to pick up your **{bike.make} {bike.model}** on **{rental.start_date.strftime("%d %B %Y")}**.

**Important Reminders:**
- Bring your driver's license
- Arrive on time for your booking
- Inspect the vehicle before departure
- Contact us at **info@sydneymotorbikes.au** if you have any questions

Have a great ride! 🏍️
                    """)
                    
                    st.divider()
                    st.caption("✅ You can close this window now.")
                    
                except Exception as e:
                    st.error(f"❌ Error signing agreement: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
                    st.info("Please contact Sydney Motorbikes at **info@sydneymotorbikes.au** for assistance.")
    
    if not agree_checkbox:
        st.warning("⚠️ Please read the agreement terms and check the box to proceed with signing.")

finally:
    close_db(db)

st.divider()
st.caption("Sydney Motorbike Rentals Management System © 2025")
