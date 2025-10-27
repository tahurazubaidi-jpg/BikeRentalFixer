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
                    
                    col1, col2, col3, col4, col5 = st.columns(5)
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{inquiry.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{inquiry.id}'] = True
                            st.rerun()
                    with col2:
                        if inquiry.status != "contacted" and st.button(f"📞 Contacted", key=f"contacted_{inquiry.id}", use_container_width=True):
                            inquiry.status = "contacted"
                            db.commit()
                            st.success("Status updated to contacted!")
                            st.rerun()
                    with col3:
                        if inquiry.status != "converted" and st.button(f"✅ Converted", key=f"converted_{inquiry.id}", use_container_width=True):
                            inquiry.status = "converted"
                            db.commit()
                            st.success("Status updated to converted!")
                            st.rerun()
                    with col4:
                        if inquiry.status != "closed" and st.button(f"❌ Close", key=f"close_{inquiry.id}", use_container_width=True):
                            inquiry.status = "closed"
                            db.commit()
                            st.success("Inquiry closed!")
                            st.rerun()
                    with col5:
                        if st.button(f"🗑️ Delete", key=f"del_{inquiry.id}", use_container_width=True):
                            db.delete(inquiry)
                            db.commit()
                            st.success("Inquiry deleted!")
                            st.rerun()
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{inquiry.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Inquiry: {inquiry.customer_name}")
                        
                        with st.form(key=f"edit_form_{inquiry.id}"):
                            st.write("**Customer Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_customer_name = st.text_input("Customer Name *", value=inquiry.customer_name, key=f"edit_name_{inquiry.id}")
                                edit_email = st.text_input("Email", value=inquiry.email or "", key=f"edit_email_{inquiry.id}")
                            with col2:
                                edit_phone = st.text_input("Phone", value=inquiry.phone or "", key=f"edit_phone_{inquiry.id}")
                                inquiry_types = ["rental", "purchase", "service", "other"]
                                current_type_index = inquiry_types.index(inquiry.inquiry_type) if inquiry.inquiry_type in inquiry_types else 0
                                edit_inquiry_type = st.selectbox("Inquiry Type *", inquiry_types, index=current_type_index, key=f"edit_type_{inquiry.id}")
                            
                            st.divider()
                            st.write("**Inquiry Details**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_inquiry_date = st.date_input("Inquiry Date *", value=inquiry.inquiry_date, key=f"edit_date_{inquiry.id}")
                            with col2:
                                edit_follow_up_date = st.date_input("Follow-up Date", value=inquiry.follow_up_date, key=f"edit_followup_{inquiry.id}")
                            
                            edit_message = st.text_area("Message/Inquiry *", value=inquiry.message or "", key=f"edit_message_{inquiry.id}")
                            
                            statuses = ["new", "contacted", "converted", "closed"]
                            current_status_index = statuses.index(inquiry.status) if inquiry.status in statuses else 0
                            edit_status = st.selectbox("Status", statuses, index=current_status_index, key=f"edit_status_{inquiry.id}")
                            
                            edit_notes = st.text_area("Internal Notes", value=inquiry.notes or "", key=f"edit_notes_{inquiry.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if not edit_customer_name or not edit_message:
                                    st.error("❌ Customer name and message are required!")
                                else:
                                    # Update inquiry
                                    inquiry.customer_name = edit_customer_name
                                    inquiry.email = edit_email if edit_email else None
                                    inquiry.phone = edit_phone if edit_phone else None
                                    inquiry.inquiry_date = edit_inquiry_date
                                    inquiry.inquiry_type = edit_inquiry_type
                                    inquiry.message = edit_message
                                    inquiry.status = edit_status
                                    inquiry.follow_up_date = edit_follow_up_date if edit_follow_up_date else None
                                    inquiry.notes = edit_notes if edit_notes else None
                                    
                                    db.commit()
                                    st.success(f"✅ Inquiry updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_form_{inquiry.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{inquiry.id}'] = False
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
