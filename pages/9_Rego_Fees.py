import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import get_db, close_db, RegoFee, Bike

st.set_page_config(page_title="Registration Fees", page_icon="📋", layout="wide")

st.title("📋 Registration Fee Tracking")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Rego Fees", "Add Rego Fee"])
    
    with tab1:
        st.subheader("Registration Fee Records")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search", placeholder="Search by rego number...")
        with col2:
            status_filter = st.selectbox("Payment Status", ["All", "pending", "paid"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        rego_query = db.query(RegoFee).join(Bike, RegoFee.bike_id == Bike.id)
        
        if search:
            search_term = f"%{search}%"
            from sqlalchemy import or_
            rego_query = rego_query.filter(
                or_(
                    RegoFee.rego_number.ilike(search_term),
                    Bike.rego.ilike(search_term)
                )
            )
        
        if status_filter != "All":
            rego_query = rego_query.filter(RegoFee.payment_status == status_filter)
        
        rego_fees = rego_query.order_by(RegoFee.expiry_date).all()
        
        if rego_fees:
            st.write(f"Found {len(rego_fees)} registration fee(s)")
            
            thirty_days = date.today() + timedelta(days=30)
            expiring_soon = [r for r in rego_fees if r.expiry_date and r.expiry_date <= thirty_days and r.payment_status == "pending"]
            if expiring_soon:
                st.warning(f"⚠️ {len(expiring_soon)} registration(s) expiring within 30 days!")
            
            for rego in rego_fees:
                bike = db.query(Bike).filter(Bike.id == rego.bike_id).first()
                bike_name = f"{bike.make} {bike.model} ({bike.rego})" if bike else "Unknown Bike"
                
                status_icon = "✅" if rego.payment_status == "paid" else "⏳"
                
                with st.expander(f"{status_icon} {bike_name} - Expiry: {rego.expiry_date}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Bike Information**")
                        st.write(f"Bike: {bike_name}")
                        st.write(f"Rego Number: {rego.rego_number}")
                    
                    with col2:
                        st.write("**Registration Dates**")
                        st.write(f"Renewal Date: {rego.renewal_date}")
                        st.write(f"Expiry Date: {rego.expiry_date}")
                        if rego.expiry_date:
                            days_until_expiry = (rego.expiry_date - date.today()).days
                            if days_until_expiry < 0:
                                st.write(f"⚠️ **EXPIRED {abs(days_until_expiry)} days ago**")
                            elif days_until_expiry <= 30:
                                st.write(f"⚠️ **Expires in {days_until_expiry} days**")
                    
                    with col3:
                        st.write("**Payment Details**")
                        st.write(f"Cost: ${rego.cost:.2f}" if rego.cost else "Cost: N/A")
                        st.write(f"Status: {rego.payment_status}")
                    
                    if rego.notes:
                        st.write("**Notes:**")
                        st.write(rego.notes)
                    
                    st.divider()
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if rego.payment_status == "pending" and st.button(f"✅ Mark Paid", key=f"paid_{rego.id}"):
                            rego.payment_status = "paid"
                            db.commit()
                            st.success("Marked as paid!")
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Delete", key=f"del_{rego.id}"):
                            db.delete(rego)
                            db.commit()
                            st.success("Rego fee deleted!")
                            st.rerun()
                    with col3:
                        st.caption(f"ID: {rego.id}")
        else:
            st.info("No registration fee records found.")
    
    with tab2:
        st.subheader("Add Registration Fee")
        
        bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
        
        if not bikes:
            st.warning("No bikes available. Please add bikes first.")
        else:
            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in bikes}
            
            with st.form("add_rego_form"):
                st.write("**Select Bike**")
                selected_bike = st.selectbox("Bike *", options=list(bike_options.keys()), key="bike_select")
                
                bike_id = bike_options[selected_bike]
                bike = db.query(Bike).filter(Bike.id == bike_id).first()
                
                st.divider()
                st.write("**Registration Details**")
                col1, col2 = st.columns(2)
                with col1:
                    rego_number = st.text_input("Rego Number *", value=bike.rego if bike else "", key="rego_number")
                    renewal_date = st.date_input("Renewal Date *", value=date.today(), key="renewal_date")
                with col2:
                    expiry_date = st.date_input("Expiry Date *", value=date.today() + timedelta(days=365), key="expiry_date")
                    cost = st.number_input("Cost ($) *", min_value=0.0, value=0.0, step=10.0, key="cost")
                
                payment_status = st.selectbox("Payment Status", ["pending", "paid"], key="payment_status")
                notes = st.text_area("Notes", key="notes")
                
                submitted = st.form_submit_button("Add Registration Fee", type="primary", use_container_width=True)
                
                if submitted:
                    if not rego_number:
                        st.error("Registration number is required!")
                    else:
                        new_rego = RegoFee(
                            bike_id=bike_id,
                            rego_number=rego_number,
                            renewal_date=renewal_date,
                            expiry_date=expiry_date,
                            cost=cost if cost > 0 else None,
                            payment_status=payment_status,
                            notes=notes if notes else None
                        )
                        db.add(new_rego)
                        db.commit()
                        st.success("Registration fee record added successfully!")
                        st.rerun()

finally:
    close_db(db)
