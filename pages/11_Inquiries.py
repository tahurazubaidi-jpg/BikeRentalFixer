import streamlit as st
import pandas as pd
from datetime import date
from database import get_db, close_db, Inquiry

st.set_page_config(page_title="Customer Inquiries", page_icon="📧", layout="wide")

st.title("📧 Customer Inquiry Management")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Inquiries", "Add Inquiry"])
    
    with tab1:
        st.subheader("Customer Inquiries")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search", placeholder="Search by name, email, phone...")
        with col2:
            status_filter = st.selectbox("Filter by Status", ["All", "new", "contacted", "converted", "closed"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        inquiries_query = db.query(Inquiry)
        
        if search:
            search_term = f"%{search}%"
            from sqlalchemy import or_
            inquiries_query = inquiries_query.filter(
                or_(
                    Inquiry.customer_name.ilike(search_term),
                    Inquiry.email.ilike(search_term),
                    Inquiry.phone.ilike(search_term)
                )
            )
        
        if status_filter != "All":
            inquiries_query = inquiries_query.filter(Inquiry.status == status_filter)
        
        inquiries = inquiries_query.order_by(Inquiry.inquiry_date.desc()).all()
        
        if inquiries:
            st.write(f"Found {len(inquiries)} inquiry(ies)")
            
            new_inquiries = len([i for i in inquiries if i.status == "new"])
            if new_inquiries > 0:
                st.info(f"📬 {new_inquiries} new inquiry(ies) waiting for response!")
            
            for inquiry in inquiries:
                status_colors = {
                    "new": "🔵",
                    "contacted": "🟡",
                    "converted": "🟢",
                    "closed": "⚫"
                }
                status_icon = status_colors.get(inquiry.status, "⚪")
                
                with st.expander(f"{status_icon} {inquiry.customer_name} - {inquiry.inquiry_type} - {inquiry.inquiry_date}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Customer Information**")
                        st.write(f"Name: {inquiry.customer_name}")
                        st.write(f"Email: {inquiry.email or 'N/A'}")
                        st.write(f"Phone: {inquiry.phone or 'N/A'}")
                    
                    with col2:
                        st.write("**Inquiry Details**")
                        st.write(f"Date: {inquiry.inquiry_date}")
                        st.write(f"Type: {inquiry.inquiry_type}")
                        st.write(f"Status: {inquiry.status}")
                    
                    with col3:
                        st.write("**Follow-up**")
                        if inquiry.follow_up_date:
                            st.write(f"Follow-up Date: {inquiry.follow_up_date}")
                            days_until_followup = (inquiry.follow_up_date - date.today()).days
                            if days_until_followup < 0:
                                st.write(f"⚠️ **Overdue by {abs(days_until_followup)} days**")
                            elif days_until_followup == 0:
                                st.write("⚠️ **Follow-up today!**")
                            elif days_until_followup <= 3:
                                st.write(f"🔔 Follow-up in {days_until_followup} days")
                        else:
                            st.write("No follow-up scheduled")
                    
                    st.write("**Message:**")
                    st.write(inquiry.message or "N/A")
                    
                    if inquiry.notes:
                        st.write("**Notes:**")
                        st.write(inquiry.notes)
                    
                    st.divider()
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        if inquiry.status != "contacted" and st.button(f"📞 Contacted", key=f"contacted_{inquiry.id}"):
                            inquiry.status = "contacted"
                            db.commit()
                            st.success("Status updated to contacted!")
                            st.rerun()
                    with col2:
                        if inquiry.status != "converted" and st.button(f"✅ Converted", key=f"converted_{inquiry.id}"):
                            inquiry.status = "converted"
                            db.commit()
                            st.success("Status updated to converted!")
                            st.rerun()
                    with col3:
                        if inquiry.status != "closed" and st.button(f"❌ Close", key=f"close_{inquiry.id}"):
                            inquiry.status = "closed"
                            db.commit()
                            st.success("Inquiry closed!")
                            st.rerun()
                    with col4:
                        if st.button(f"🗑️ Delete", key=f"del_{inquiry.id}"):
                            db.delete(inquiry)
                            db.commit()
                            st.success("Inquiry deleted!")
                            st.rerun()
        else:
            st.info("No inquiries found.")
    
    with tab2:
        st.subheader("Add New Inquiry")
        
        with st.form("add_inquiry_form"):
            st.write("**Customer Information**")
            col1, col2 = st.columns(2)
            with col1:
                customer_name = st.text_input("Customer Name *", key="customer_name")
                email = st.text_input("Email", key="email")
            with col2:
                phone = st.text_input("Phone", key="phone")
                inquiry_type = st.selectbox("Inquiry Type *", ["rental", "purchase", "service", "other"], key="inquiry_type")
            
            st.divider()
            st.write("**Inquiry Details**")
            col1, col2 = st.columns(2)
            with col1:
                inquiry_date = st.date_input("Inquiry Date *", value=date.today(), key="inquiry_date")
            with col2:
                follow_up_date = st.date_input("Follow-up Date", value=None, key="follow_up_date")
            
            message = st.text_area("Message/Inquiry *", key="message")
            notes = st.text_area("Internal Notes", key="notes")
            status = st.selectbox("Status", ["new", "contacted", "converted", "closed"], key="status")
            
            submitted = st.form_submit_button("Add Inquiry", type="primary", use_container_width=True)
            
            if submitted:
                if not customer_name or not message:
                    st.error("Customer name and message are required!")
                else:
                    new_inquiry = Inquiry(
                        customer_name=customer_name,
                        email=email if email else None,
                        phone=phone if phone else None,
                        inquiry_date=inquiry_date,
                        inquiry_type=inquiry_type,
                        message=message,
                        status=status,
                        follow_up_date=follow_up_date if follow_up_date else None,
                        notes=notes if notes else None
                    )
                    db.add(new_inquiry)
                    db.commit()
                    st.success("Inquiry added successfully!")
                    st.rerun()

finally:
    close_db(db)
