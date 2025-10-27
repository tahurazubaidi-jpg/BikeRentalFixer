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
                    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{rego.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{rego.id}'] = True
                            st.rerun()
                    with col2:
                        if rego.payment_status == "pending" and st.button(f"✅ Mark Paid", key=f"paid_{rego.id}", use_container_width=True):
                            rego.payment_status = "paid"
                            db.commit()
                            st.success("Marked as paid!")
                            st.rerun()
                    with col3:
                        if st.button(f"🗑️ Delete", key=f"del_{rego.id}", use_container_width=True):
                            db.delete(rego)
                            db.commit()
                            st.success("Rego fee deleted!")
                            st.rerun()
                    with col4:
                        st.caption(f"ID: {rego.id}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{rego.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Rego Fee: {bike_name}")
                        
                        with st.form(key=f"edit_form_{rego.id}"):
                            st.write("**Select Bike**")
                            
                            # Prepare bike options
                            all_bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
                            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in all_bikes}
                            bike_list = list(bike_options.keys())
                            
                            # Find current bike index
                            current_bike_key = f"{bike.make} {bike.model} ({bike.rego})" if bike else bike_list[0]
                            current_bike_index = bike_list.index(current_bike_key) if current_bike_key in bike_list else 0
                            
                            edit_bike = st.selectbox("Bike *", options=bike_list, index=current_bike_index, key=f"edit_bike_{rego.id}")
                            
                            st.divider()
                            st.write("**Registration Details**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_rego_number = st.text_input("Rego Number *", value=rego.rego_number, key=f"edit_rego_{rego.id}")
                                edit_renewal_date = st.date_input("Renewal Date *", value=rego.renewal_date, key=f"edit_renewal_{rego.id}")
                            with col2:
                                edit_expiry_date = st.date_input("Expiry Date *", value=rego.expiry_date, key=f"edit_expiry_{rego.id}")
                                edit_cost = st.number_input("Cost ($) *", min_value=0.0, value=float(rego.cost) if rego.cost else 0.0, step=10.0, key=f"edit_cost_{rego.id}")
                            
                            payment_statuses = ["pending", "paid"]
                            current_status_index = payment_statuses.index(rego.payment_status) if rego.payment_status in payment_statuses else 0
                            edit_payment_status = st.selectbox("Payment Status", payment_statuses, index=current_status_index, key=f"edit_status_{rego.id}")
                            
                            edit_notes = st.text_area("Notes", value=rego.notes or "", key=f"edit_notes_{rego.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if not edit_rego_number:
                                    st.error("❌ Registration number is required!")
                                else:
                                    # Update rego fee
                                    rego.bike_id = bike_options[edit_bike]
                                    rego.rego_number = edit_rego_number
                                    rego.renewal_date = edit_renewal_date
                                    rego.expiry_date = edit_expiry_date
                                    rego.cost = edit_cost if edit_cost > 0 else None
                                    rego.payment_status = edit_payment_status
                                    rego.notes = edit_notes if edit_notes else None
                                    
                                    db.commit()
                                    st.success(f"✅ Rego fee updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_form_{rego.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{rego.id}'] = False
                                st.rerun()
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
