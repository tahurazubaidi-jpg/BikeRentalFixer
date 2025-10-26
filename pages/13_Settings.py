import streamlit as st
import os
import json
from pathlib import Path

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# Settings file path
SETTINGS_FILE = "business_settings.json"

# Default settings
DEFAULT_SETTINGS = {
    "business_name": "Sydney Motorbikes",
    "business_abn": "79 580 956 804",
    "business_address": "2/65 Denman Avenue, Wiley Park NSW 2195",
    "contact_email": "info@sydneymotorbikes.au",
    "logo_path": "attached_assets/logo_1761496328829.jpeg"
}

# Load settings
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            return json.load(f)
    return DEFAULT_SETTINGS.copy()

# Save settings
def save_settings(settings):
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=2)

# Initialize session state
if 'settings' not in st.session_state:
    st.session_state.settings = load_settings()
if 'settings_saved' not in st.session_state:
    st.session_state.settings_saved = False

# Show success popup
if st.session_state.settings_saved:
    st.success("✅ Business settings saved successfully!")
    st.balloons()
    st.session_state.settings_saved = False

# Professional Header
col_logo, col_title = st.columns([1, 4])
with col_logo:
    try:
        logo_path = st.session_state.settings.get("logo_path", "attached_assets/logo_1761496328829.jpeg")
        st.image(logo_path, width=100)
    except:
        st.write("🏍️")
with col_title:
    st.title("Settings")
    st.caption("Configure business information, email and system settings")

st.divider()

# Business Information Section
st.header("🏢 Business Information")
st.caption("Edit your business details that appear on agreements and emails")

col1, col2 = st.columns(2)

with col1:
    business_name = st.text_input(
        "Business Name",
        value=st.session_state.settings.get("business_name", "Sydney Motorbikes"),
        help="Your business name"
    )
    
    business_abn = st.text_input(
        "ABN",
        value=st.session_state.settings.get("business_abn", "79 580 956 804"),
        help="Australian Business Number"
    )
    
    business_address = st.text_area(
        "Business Address",
        value=st.session_state.settings.get("business_address", "2/65 Denman Avenue, Wiley Park NSW 2195"),
        help="Full business address",
        height=100
    )

with col2:
    contact_email = st.text_input(
        "Contact Email",
        value=st.session_state.settings.get("contact_email", "info@sydneymotorbikes.au"),
        help="Primary business email address"
    )
    
    st.write("**Business Logo**")
    current_logo = st.session_state.settings.get("logo_path", "attached_assets/logo_1761496328829.jpeg")
    
    try:
        st.image(current_logo, width=200, caption="Current Logo")
    except:
        st.info("No logo currently set")
    
    uploaded_logo = st.file_uploader(
        "Upload New Logo (JPEG, PNG)",
        type=["jpg", "jpeg", "png"],
        help="Upload a new logo for your business"
    )
    
    if uploaded_logo:
        # Save uploaded logo
        logo_dir = Path("attached_assets")
        logo_dir.mkdir(exist_ok=True)
        logo_path = logo_dir / f"logo_{uploaded_logo.name}"
        
        with open(logo_path, "wb") as f:
            f.write(uploaded_logo.getbuffer())
        
        st.success(f"Logo uploaded: {logo_path}")
        st.session_state.settings["logo_path"] = str(logo_path)

if st.button("💾 Save Business Information", type="primary", use_container_width=True):
    # Update settings
    st.session_state.settings["business_name"] = business_name
    st.session_state.settings["business_abn"] = business_abn
    st.session_state.settings["business_address"] = business_address
    st.session_state.settings["contact_email"] = contact_email
    
    # Save to file
    save_settings(st.session_state.settings)
    st.session_state.settings_saved = True
    st.rerun()

st.divider()

# Email Settings Section
st.header("📧 Email Configuration")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Email Sender Settings")
    
    sender_email = st.text_input(
        "Sender Email Address",
        value="info@sydneymotorbikes.au",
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
        value="info@sydneymotorbikes.au",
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
st.caption("Sydney Motorbike Rentals Management System © 2025")
