import streamlit as st
import pandas as pd
from datetime import date
from database import get_db, close_db, Customer
from sqlalchemy import or_
from file_utils import save_uploaded_file
import os

st.set_page_config(page_title="Customers", page_icon="👥", layout="wide")

# Professional Header with Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    try:
        st.image("attached_assets/logo_1761496328829.jpeg", width=100)
    except:
        st.write("👥")
with col_title:
    st.title("Customer Management")
    st.caption("Manage customer information and documents")

st.divider()

# Email setup instructions
if 'show_email_setup' not in st.session_state:
    st.session_state.show_email_setup = False

if st.button("📧 Email Setup Instructions"):
    st.session_state.show_email_setup = not st.session_state.show_email_setup

if st.session_state.show_email_setup:
    with st.expander("📧 How to Set Up Email Sending", expanded=True):
        st.markdown("""
        ### Setting Up Resend for Email Sending
        
        Your system uses **Resend** for sending professional emails. To send emails, you need to verify your domain.
        
        #### Steps to Verify Your Domain:
        
        1. **Go to Resend Dashboard**
           - Visit: https://resend.com
           - Log in to your account
        
        2. **Add Your Domain**
           - Navigate to **Domains** section
           - Click **Add Domain**
           - Enter: `sydneymotorbikes.au` (or use a subdomain like `mail.sydneymotorbikes.au`)
        
        3. **Get DNS Records**
           - Resend will provide you with DNS records (SPF and DKIM)
           - Copy these records
        
        4. **Add DNS Records to Your Domain Provider**
           - Go to your domain provider (GoDaddy, Namecheap, Cloudflare, etc.)
           - Add the DNS records Resend provided
           - This usually takes 5-15 minutes to verify
        
        5. **Verify Domain in Resend**
           - Click **Verify DNS Records** in Resend
           - Once verified, you can send emails!
        
        #### Current Sender Email:
        - **From:** Sydney Motorbikes <info@sydneymotorbikes.au>
        - **CC:** info@sydneymotorbikes.au (optional, can be disabled per email)
        
        #### Troubleshooting:
        - If emails fail to send, check if your domain is verified in Resend
        - Error messages will show if there's a domain verification issue
        - Contact Resend support if you need help with DNS setup
        """)
    st.divider()

# Initialize session state for success messages
if 'customer_saved' not in st.session_state:
    st.session_state.customer_saved = False
if 'customer_name' not in st.session_state:
    st.session_state.customer_name = ""

db = get_db()

# Show success popup if customer was just saved
if st.session_state.customer_saved:
    st.success(f"✅ Customer '{st.session_state.customer_name}' has been saved successfully!")
    st.balloons()
    st.session_state.customer_saved = False
    st.session_state.customer_name = ""

try:
    tab1, tab2 = st.tabs(["View Customers", "Add New Customer"])
    
    with tab1:
        st.subheader("Customer Directory")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            search = st.text_input("🔍 Search customers", placeholder="Search by name, email, phone...")
        
        with col2:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        customers_query = db.query(Customer)
        if search:
            search_term = f"%{search}%"
            customers_query = customers_query.filter(
                or_(
                    Customer.first_name.ilike(search_term),
                    Customer.last_name.ilike(search_term),
                    Customer.email.ilike(search_term),
                    Customer.phone.ilike(search_term)
                )
            )
        
        customers = customers_query.order_by(Customer.created_at.desc()).all()
        
        if customers:
            st.write(f"Found {len(customers)} customer(s)")
            
            for customer in customers:
                with st.expander(f"{customer.first_name} {customer.last_name} - {customer.email or 'No email'}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Personal Information**")
                        st.write(f"📧 Email: {customer.email or 'N/A'}")
                        st.write(f"📱 Phone: {customer.phone or 'N/A'}")
                        st.write(f"🎂 DOB: {customer.date_of_birth or 'N/A'}")
                    
                    with col2:
                        st.write("**Address**")
                        st.write(f"{customer.address or 'N/A'}")
                        st.write(f"{customer.city or ''} {customer.state or ''} {customer.postcode or ''}")
                        st.write(f"{customer.country or 'N/A'}")
                    
                    with col3:
                        st.write("**License & Passport**")
                        st.write(f"🪪 License: {customer.license_number or 'N/A'}")
                        st.write(f"Type: {customer.license_type or 'N/A'}")
                        st.write(f"Expires: {customer.license_expiry or 'N/A'}")
                        st.write(f"🛂 Passport: {customer.passport_number or 'N/A'}")
                    
                    if customer.license_file or customer.passport_file or customer.bank_details_file:
                        st.write("**📎 Documents**")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            if customer.license_file and os.path.exists(customer.license_file):
                                st.write("✅ License document uploaded")
                        with col2:
                            if customer.passport_file and os.path.exists(customer.passport_file):
                                st.write("✅ Passport document uploaded")
                        with col3:
                            if customer.bank_details_file and os.path.exists(customer.bank_details_file):
                                st.write("✅ Bank details uploaded")
                    
                    # Show signed rental agreements
                    from database import Rental
                    customer_rentals = db.query(Rental).filter(
                        Rental.customer_id == customer.id,
                        Rental.agreement_signed == True
                    ).order_by(Rental.agreement_signed_date.desc()).all()
                    
                    if customer_rentals:
                        st.write("**📄 Signed Rental Agreements**")
                        for rental in customer_rentals:
                            col1, col2, col3 = st.columns([2, 2, 1])
                            with col1:
                                st.write(f"Rental #{rental.id}")
                                st.caption(f"Signed: {rental.agreement_signed_date.strftime('%d %B %Y')}")
                            with col2:
                                st.write(f"Start: {rental.start_date.strftime('%d %b %Y')}")
                                st.caption(f"Amount: ${rental.total_amount:.2f}")
                            with col3:
                                if rental.signed_agreement_file and os.path.exists(rental.signed_agreement_file):
                                    with open(rental.signed_agreement_file, "rb") as pdf_file:
                                        st.download_button(
                                            "📥 PDF",
                                            pdf_file,
                                            file_name=f"agreement_rental_{rental.id}.pdf",
                                            mime="application/pdf",
                                            key=f"download_agreement_{customer.id}_{rental.id}",
                                            use_container_width=True
                                        )
                    
                    st.divider()
                    
                    # Action buttons
                    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{customer.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{customer.id}'] = True
                            st.rerun()
                    
                    with col2:
                        if st.button(f"📧 Email", key=f"email_{customer.id}", use_container_width=True):
                            st.session_state[f'show_email_form_{customer.id}'] = True
                            st.rerun()
                    
                    with col3:
                        if st.button(f"🗑️ Delete", key=f"del_{customer.id}", use_container_width=True):
                            db.delete(customer)
                            db.commit()
                            st.success(f"Deleted customer: {customer.first_name} {customer.last_name}")
                            st.rerun()
                    
                    with col4:
                        st.caption(f"Customer ID: {customer.id} | Created: {customer.created_at.strftime('%Y-%m-%d')}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{customer.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Customer: {customer.first_name} {customer.last_name}")
                        
                        with st.form(key=f"edit_form_{customer.id}"):
                            st.write("**Personal Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_first_name = st.text_input("First Name *", value=customer.first_name, key=f"edit_first_{customer.id}")
                                edit_last_name = st.text_input("Last Name *", value=customer.last_name, key=f"edit_last_{customer.id}")
                                edit_email = st.text_input("Email", value=customer.email or "", key=f"edit_email_{customer.id}")
                            with col2:
                                edit_phone = st.text_input("Phone", value=customer.phone or "", key=f"edit_phone_{customer.id}")
                                edit_dob = st.date_input("Date of Birth", value=customer.date_of_birth, key=f"edit_dob_{customer.id}")
                            
                            st.divider()
                            st.write("**Address**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_address = st.text_input("Street Address", value=customer.address or "", key=f"edit_address_{customer.id}")
                                edit_city = st.text_input("City", value=customer.city or "", key=f"edit_city_{customer.id}")
                            with col2:
                                edit_state = st.text_input("State", value=customer.state or "", key=f"edit_state_{customer.id}")
                                edit_postcode = st.text_input("Postcode", value=customer.postcode or "", key=f"edit_postcode_{customer.id}")
                                edit_country = st.text_input("Country", value=customer.country or "Australia", key=f"edit_country_{customer.id}")
                            
                            st.divider()
                            st.write("**License Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_license_number = st.text_input("License Number", value=customer.license_number or "", key=f"edit_license_{customer.id}")
                                license_types = ["", "Learner", "P1", "P2", "Full", "International"]
                                current_type_index = license_types.index(customer.license_type) if customer.license_type in license_types else 0
                                edit_license_type = st.selectbox("License Type", license_types, index=current_type_index, key=f"edit_license_type_{customer.id}")
                            with col2:
                                edit_license_state = st.text_input("License State", value=customer.license_state or "NSW", key=f"edit_license_state_{customer.id}")
                                edit_license_expiry = st.date_input("License Expiry", value=customer.license_expiry, key=f"edit_license_expiry_{customer.id}")
                            
                            st.divider()
                            st.write("**Passport Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_passport_number = st.text_input("Passport Number", value=customer.passport_number or "", key=f"edit_passport_{customer.id}")
                            with col2:
                                edit_passport_expiry = st.date_input("Passport Expiry", value=customer.passport_expiry, key=f"edit_passport_expiry_{customer.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if not edit_first_name or not edit_last_name:
                                    st.error("❌ First and Last name are required!")
                                else:
                                    # Update customer
                                    customer.first_name = edit_first_name
                                    customer.last_name = edit_last_name
                                    customer.email = edit_email if edit_email else None
                                    customer.phone = edit_phone if edit_phone else None
                                    customer.date_of_birth = edit_dob
                                    customer.address = edit_address if edit_address else None
                                    customer.city = edit_city if edit_city else None
                                    customer.state = edit_state if edit_state else None
                                    customer.postcode = edit_postcode if edit_postcode else None
                                    customer.country = edit_country if edit_country else None
                                    customer.license_number = edit_license_number if edit_license_number else None
                                    customer.license_type = edit_license_type if edit_license_type else None
                                    customer.license_state = edit_license_state if edit_license_state else None
                                    customer.license_expiry = edit_license_expiry
                                    customer.passport_number = edit_passport_number if edit_passport_number else None
                                    customer.passport_expiry = edit_passport_expiry
                                    
                                    db.commit()
                                    st.success(f"✅ Customer '{edit_first_name} {edit_last_name}' updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_form_{customer.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{customer.id}'] = False
                                st.rerun()
                    
                    # Show email form if button was clicked
                    if st.session_state.get(f'show_email_form_{customer.id}', False):
                        st.divider()
                        st.subheader(f"📧 Send Email to {customer.first_name} {customer.last_name}")
                        
                        with st.form(key=f"email_form_{customer.id}"):
                            subject = st.text_input("Subject *", key=f"subject_{customer.id}")
                            message = st.text_area("Message *", height=150, key=f"message_{customer.id}",
                                                   placeholder="Write your message here...")
                            
                            attachment = st.file_uploader("Attach File (optional)", 
                                                         type=['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx', 'txt'],
                                                         key=f"attachment_{customer.id}")
                            
                            cc_business = st.checkbox("CC info@sydneymotorbikes.au", value=True, key=f"cc_{customer.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                send_btn = st.form_submit_button("📤 Send Email", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if send_btn:
                                if not customer.email:
                                    st.error("❌ This customer doesn't have an email address!")
                                elif not subject or not message:
                                    st.error("❌ Please fill in both subject and message!")
                                else:
                                    from email_notifications import send_custom_email
                                    
                                    attachment_path = None
                                    if attachment:
                                        attachment_path = save_uploaded_file(attachment, "email_attachments")
                                    
                                    result = send_custom_email(
                                        to_email=customer.email,
                                        to_name=f"{customer.first_name} {customer.last_name}",
                                        subject=subject,
                                        message=message,
                                        attachment_path=attachment_path,
                                        cc_business=cc_business
                                    )
                                    
                                    if result["success"]:
                                        st.success(f"✅ Email sent successfully to {customer.email}!")
                                        st.balloons()
                                        st.session_state[f'show_email_form_{customer.id}'] = False
                                        st.rerun()
                                    else:
                                        st.error(f"❌ Failed to send email: {result['error']}")
                                        if "domain" in result['error'].lower() or "verify" in result['error'].lower():
                                            st.warning("⚠️ You need to verify your domain (sydneymotorbikes.au) in Resend. Check the instructions below.")
                            
                            if cancel_btn:
                                st.session_state[f'show_email_form_{customer.id}'] = False
                                st.rerun()
        else:
            st.info("No customers found. Add your first customer using the 'Add New Customer' tab.")
    
    with tab2:
        st.subheader("Add New Customer")
        
        with st.form("add_customer_form"):
            st.write("**Personal Information**")
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("First Name *", key="first_name")
                last_name = st.text_input("Last Name *", key="last_name")
                email = st.text_input("Email", key="email")
            with col2:
                phone = st.text_input("Phone", key="phone")
                date_of_birth = st.date_input("Date of Birth", value=None, key="dob")
            
            st.divider()
            st.write("**Address**")
            col1, col2 = st.columns(2)
            with col1:
                address = st.text_input("Street Address", key="address")
                city = st.text_input("City", key="city")
            with col2:
                state = st.text_input("State", key="state")
                postcode = st.text_input("Postcode", key="postcode")
                country = st.text_input("Country", value="Australia", key="country")
            
            st.divider()
            st.write("**License Information**")
            col1, col2 = st.columns(2)
            with col1:
                license_number = st.text_input("License Number", key="license_number")
                license_type = st.selectbox("License Type", ["", "Learner", "P1", "P2", "Full", "International"], key="license_type")
            with col2:
                license_state = st.text_input("License State", value="NSW", key="license_state")
                license_expiry = st.date_input("License Expiry", value=None, key="license_expiry")
            
            st.divider()
            st.write("**Passport Information**")
            col1, col2 = st.columns(2)
            with col1:
                passport_number = st.text_input("Passport Number", key="passport_number")
                passport_country = st.text_input("Passport Country", key="passport_country")
            with col2:
                passport_expiry = st.date_input("Passport Expiry", value=None, key="passport_expiry")
            
            st.divider()
            st.write("**Bank Details**")
            col1, col2 = st.columns(2)
            with col1:
                bank_name = st.text_input("Bank Name", key="bank_name")
                account_name = st.text_input("Account Name", key="account_name")
            with col2:
                bsb = st.text_input("BSB", key="bsb")
                account_number = st.text_input("Account Number", key="account_number")
            
            st.divider()
            st.write("**📎 Upload Documents (Optional)**")
            col1, col2, col3 = st.columns(3)
            with col1:
                license_file = st.file_uploader("License Document", type=["pdf", "jpg", "jpeg", "png"], key="license_file")
            with col2:
                passport_file = st.file_uploader("Passport Document", type=["pdf", "jpg", "jpeg", "png"], key="passport_file")
            with col3:
                bank_file = st.file_uploader("Bank Details", type=["pdf", "jpg", "jpeg", "png"], key="bank_file")
            
            submitted = st.form_submit_button("Add Customer", type="primary", use_container_width=True)
            
            if submitted:
                if not first_name or not last_name:
                    st.error("First Name and Last Name are required!")
                else:
                    new_customer = Customer(
                        first_name=first_name,
                        last_name=last_name,
                        email=email if email else None,
                        phone=phone if phone else None,
                        address=address if address else None,
                        city=city if city else None,
                        state=state if state else None,
                        postcode=postcode if postcode else None,
                        country=country if country else None,
                        date_of_birth=date_of_birth if date_of_birth else None,
                        license_number=license_number if license_number else None,
                        license_type=license_type if license_type else None,
                        license_state=license_state if license_state else None,
                        license_expiry=license_expiry if license_expiry else None,
                        passport_number=passport_number if passport_number else None,
                        passport_country=passport_country if passport_country else None,
                        passport_expiry=passport_expiry if passport_expiry else None,
                        bank_name=bank_name if bank_name else None,
                        account_name=account_name if account_name else None,
                        bsb=bsb if bsb else None,
                        account_number=account_number if account_number else None
                    )
                    db.add(new_customer)
                    db.commit()
                    db.refresh(new_customer)
                    
                    if license_file:
                        file_path = save_uploaded_file(license_file, "customers", f"customer_{new_customer.id}_license")
                        new_customer.license_file = file_path
                    
                    if passport_file:
                        file_path = save_uploaded_file(passport_file, "customers", f"customer_{new_customer.id}_passport")
                        new_customer.passport_file = file_path
                    
                    if bank_file:
                        file_path = save_uploaded_file(bank_file, "customers", f"customer_{new_customer.id}_bank")
                        new_customer.bank_details_file = file_path
                    
                    db.commit()
                    
                    # Set session state for success message
                    st.session_state.customer_saved = True
                    st.session_state.customer_name = f"{first_name} {last_name}"
                    st.rerun()

finally:
    close_db(db)
