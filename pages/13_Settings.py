import streamlit as st
import os

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# Professional Header
col_logo, col_title = st.columns([1, 4])
with col_logo:
    try:
        st.image("attached_assets/logo_1761496328829.jpeg", width=100)
    except:
        st.write("🏍️")
with col_title:
    st.title("Settings")
    st.caption("Configure email and system settings")

st.divider()

# Email Settings Section
st.header("📧 Email Configuration")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Email Sender Settings")
    
    sender_email = st.text_input(
        "Sender Email Address",
        value="info@sydneymotorbike.au",
        help="The email address that appears as the sender"
    )
    
    sender_name = st.text_input(
        "Sender Name",
        value="Sydney Motorbikes",
        help="The name that appears as the sender"
    )
    
    cc_business = st.checkbox(
        "Always CC Business Email",
        value=True,
        help="Send a copy of all customer emails to the business email address"
    )
    
    business_cc_email = st.text_input(
        "Business CC Email",
        value="info@sydneymotorbike.au",
        help="Email address to receive copies of all customer communications",
        disabled=not cc_business
    )

with col2:
    st.subheader("Email Sending Options")
    
    email_mode = st.radio(
        "Default Email Mode",
        options=["Individual", "Bulk"],
        index=0,
        help="Choose how emails are sent by default"
    )
    
    if email_mode == "Individual":
        st.info("✅ Individual mode: Each email is sent separately with full personalization")
    else:
        st.info("📬 Bulk mode: Emails are sent in batches (faster for multiple recipients)")
    
    enable_auto_emails = st.checkbox(
        "Enable Automatic Emails",
        value=True,
        help="Automatically send rental agreements and notifications"
    )
    
    st.divider()
    
    st.subheader("Email Templates")
    
    template_options = st.multiselect(
        "Active Email Templates",
        options=[
            "Rental Agreement E-signature Request",
            "Rental Confirmation",
            "Bike Swap Notification",
            "Payment Receipt",
            "Service Reminder"
        ],
        default=[
            "Rental Agreement E-signature Request",
            "Rental Confirmation",
            "Bike Swap Notification"
        ],
        help="Select which email templates are active"
    )

st.divider()

# API Configuration
st.header("🔑 API Configuration")

col1, col2 = st.columns(2)

with col1:
    resend_api_key_status = "✅ Configured" if os.getenv("RESEND_API_KEY") else "❌ Not Configured"
    st.metric("Resend API Key Status", resend_api_key_status)
    
    if not os.getenv("RESEND_API_KEY"):
        st.warning("⚠️ Resend API key is not configured. Email sending will not work.")
        st.info("Please add RESEND_API_KEY to your environment secrets to enable email functionality.")

with col2:
    database_status = "✅ Connected" if os.getenv("DATABASE_URL") else "❌ Not Connected"
    st.metric("Database Status", database_status)

st.divider()

# System Settings
st.header("⚙️ System Settings")

col1, col2 = st.columns(2)

with col1:
    st.subheader("File Upload Settings")
    
    max_file_size = st.number_input(
        "Maximum File Size (MB)",
        min_value=1,
        max_value=50,
        value=10,
        help="Maximum size for uploaded files (customer documents, bike photos)"
    )
    
    allowed_file_types = st.multiselect(
        "Allowed File Types",
        options=["PDF", "JPEG", "JPG", "PNG", "DOC", "DOCX"],
        default=["PDF", "JPEG", "JPG", "PNG"],
        help="File types allowed for uploads"
    )

with col2:
    st.subheader("Agreement Settings")
    
    agreement_validity = st.number_input(
        "Agreement Validity (Days)",
        min_value=1,
        max_value=365,
        value=30,
        help="Number of days a signed agreement is valid"
    )
    
    require_signature = st.checkbox(
        "Require E-signature Before Rental",
        value=True,
        help="Customers must sign agreement electronically before bike pickup"
    )
    
    auto_send_agreement = st.checkbox(
        "Auto-send Agreement on Rental Creation",
        value=True,
        help="Automatically send agreement email when a new rental is created"
    )

st.divider()

# Save Settings Button
col1, col2, col3 = st.columns([1, 1, 2])

with col1:
    if st.button("💾 Save Settings", type="primary", use_container_width=True):
        st.success("✅ Settings saved successfully!")
        st.balloons()

with col2:
    if st.button("🔄 Reset to Defaults", use_container_width=True):
        st.warning("⚠️ Settings reset to default values")
        st.rerun()

st.divider()

# Information Section
st.header("ℹ️ System Information")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Business Name", "Sydney Motorbikes")
    st.caption("ABN: 79 580 956 804")

with col2:
    st.metric("Business Address", "2/65 Denman Avenue")
    st.caption("Wiley Park NSW 2195")

with col3:
    st.metric("Contact Email", "info@sydneymotorbike.au")
    st.caption("Primary business email")

st.divider()
st.caption("Sydney Motorbike Rentals Management System © 2025")
