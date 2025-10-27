import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import get_db, close_db, YearlyInsurance, Bike

st.set_page_config(page_title="Insurance", page_icon="🛡️", layout="wide")

st.title("🛡️ Yearly Insurance Tracking")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Insurance", "Add Insurance"])
    
    with tab1:
        st.subheader("Insurance Records")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search", placeholder="Search by policy number, company...")
        with col2:
            status_filter = st.selectbox("Payment Status", ["All", "pending", "paid"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        insurance_query = db.query(YearlyInsurance).join(Bike, YearlyInsurance.bike_id == Bike.id)
        
        if search:
            search_term = f"%{search}%"
            from sqlalchemy import or_
            insurance_query = insurance_query.filter(
                or_(
                    YearlyInsurance.policy_number.ilike(search_term),
                    YearlyInsurance.insurance_company.ilike(search_term)
                )
            )
        
        if status_filter != "All":
            insurance_query = insurance_query.filter(YearlyInsurance.payment_status == status_filter)
        
        insurance_records = insurance_query.order_by(YearlyInsurance.end_date).all()
        
        if insurance_records:
            st.write(f"Found {len(insurance_records)} insurance record(s)")
            
            thirty_days = date.today() + timedelta(days=30)
            expiring_soon = [i for i in insurance_records if i.end_date and i.end_date <= thirty_days and i.payment_status == "pending"]
            if expiring_soon:
                st.warning(f"⚠️ {len(expiring_soon)} insurance policies expiring within 30 days!")
            
            for insurance in insurance_records:
                bike = db.query(Bike).filter(Bike.id == insurance.bike_id).first()
                bike_name = f"{bike.make} {bike.model} ({bike.rego})" if bike else "Unknown Bike"
                
                status_icon = "✅" if insurance.payment_status == "paid" else "⏳"
                
                with st.expander(f"{status_icon} {bike_name} - {insurance.insurance_company} - Ends: {insurance.end_date}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Bike & Provider**")
                        st.write(f"Bike: {bike_name}")
                        st.write(f"Company: {insurance.insurance_company}")
                        st.write(f"Policy #: {insurance.policy_number}")
                    
                    with col2:
                        st.write("**Policy Period**")
                        st.write(f"Start Date: {insurance.start_date}")
                        st.write(f"End Date: {insurance.end_date}")
                        if insurance.end_date:
                            days_until_end = (insurance.end_date - date.today()).days
                            if days_until_end < 0:
                                st.write(f"⚠️ **EXPIRED {abs(days_until_end)} days ago**")
                            elif days_until_end <= 30:
                                st.write(f"⚠️ **Expires in {days_until_end} days**")
                    
                    with col3:
                        st.write("**Coverage & Payment**")
                        st.write(f"Premium: ${insurance.premium_amount:.2f}" if insurance.premium_amount else "Premium: N/A")
                        st.write(f"Coverage: {insurance.coverage_type or 'N/A'}")
                        st.write(f"Status: {insurance.payment_status}")
                    
                    if insurance.notes:
                        st.write("**Notes:**")
                        st.write(insurance.notes)
                    
                    st.divider()
                    col1, col2, col3, col4 = st.columns([1, 1, 1, 2])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{insurance.id}", use_container_width=True):
                            st.session_state[f'show_edit_insurance_{insurance.id}'] = True
                            st.rerun()
                    with col2:
                        if insurance.payment_status == "pending" and st.button(f"✅ Mark Paid", key=f"paid_{insurance.id}", use_container_width=True):
                            insurance.payment_status = "paid"
                            db.commit()
                            st.success("Marked as paid!")
                            st.rerun()
                    with col3:
                        if st.button(f"🗑️ Delete", key=f"del_{insurance.id}", use_container_width=True):
                            db.delete(insurance)
                            db.commit()
                            st.success("Insurance record deleted!")
                            st.rerun()
                    with col4:
                        st.caption(f"ID: {insurance.id}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_insurance_{insurance.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Insurance: {insurance.insurance_company} - {bike_name}")
                        
                        # Get bikes for dropdown
                        edit_bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
                        if edit_bikes:
                            edit_bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in edit_bikes}
                            
                            # Find current bike selection
                            current_bike_key = list(edit_bike_options.keys())[0]
                            if insurance.bike_id:
                                for key, val in edit_bike_options.items():
                                    if val == insurance.bike_id:
                                        current_bike_key = key
                                        break
                            
                            with st.form(key=f"edit_insurance_form_{insurance.id}"):
                                st.write("**Select Bike**")
                                edit_selected_bike = st.selectbox("Bike *", options=list(edit_bike_options.keys()), index=list(edit_bike_options.keys()).index(current_bike_key), key=f"edit_bike_{insurance.id}")
                                
                                st.divider()
                                st.write("**Insurance Details**")
                                col1, col2 = st.columns(2)
                                with col1:
                                    edit_insurance_company = st.text_input("Insurance Company *", value=insurance.insurance_company, key=f"edit_company_{insurance.id}")
                                    edit_policy_number = st.text_input("Policy Number *", value=insurance.policy_number, key=f"edit_policy_{insurance.id}")
                                with col2:
                                    edit_coverage_type = st.text_input("Coverage Type", value=insurance.coverage_type or "", placeholder="e.g., Comprehensive, Third Party", key=f"edit_coverage_{insurance.id}")
                                    edit_premium_amount = st.number_input("Premium Amount ($) *", min_value=0.0, value=float(insurance.premium_amount or 0), step=50.0, key=f"edit_premium_{insurance.id}")
                                
                                st.divider()
                                st.write("**Policy Period**")
                                col1, col2 = st.columns(2)
                                with col1:
                                    edit_start_date = st.date_input("Start Date *", value=insurance.start_date, key=f"edit_start_{insurance.id}")
                                with col2:
                                    edit_end_date = st.date_input("End Date *", value=insurance.end_date, key=f"edit_end_{insurance.id}")
                                
                                payment_statuses = ["pending", "paid"]
                                payment_index = payment_statuses.index(insurance.payment_status) if insurance.payment_status in payment_statuses else 0
                                edit_payment_status = st.selectbox("Payment Status", payment_statuses, index=payment_index, key=f"edit_status_{insurance.id}")
                                edit_notes = st.text_area("Notes", value=insurance.notes or "", key=f"edit_notes_{insurance.id}")
                                
                                col1, col2 = st.columns([1, 1])
                                with col1:
                                    save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                                with col2:
                                    cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                                
                                if save_btn:
                                    if not edit_insurance_company or not edit_policy_number:
                                        st.error("❌ Insurance company and policy number are required!")
                                    else:
                                        # Update insurance
                                        insurance.bike_id = edit_bike_options[edit_selected_bike]
                                        insurance.insurance_company = edit_insurance_company
                                        insurance.policy_number = edit_policy_number
                                        insurance.start_date = edit_start_date
                                        insurance.end_date = edit_end_date
                                        insurance.premium_amount = edit_premium_amount if edit_premium_amount > 0 else None
                                        insurance.coverage_type = edit_coverage_type if edit_coverage_type else None
                                        insurance.payment_status = edit_payment_status
                                        insurance.notes = edit_notes if edit_notes else None
                                        
                                        db.commit()
                                        st.success(f"✅ Insurance policy '{edit_insurance_company}' updated successfully!")
                                        st.balloons()
                                        st.session_state[f'show_edit_insurance_{insurance.id}'] = False
                                        st.rerun()
                                
                                if cancel_btn:
                                    st.session_state[f'show_edit_insurance_{insurance.id}'] = False
                                    st.rerun()
                        else:
                            st.warning("No bikes available for editing this insurance record.")
        else:
            st.info("No insurance records found.")
    
    with tab2:
        st.subheader("Add Insurance Record")
        
        bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
        
        if not bikes:
            st.warning("No bikes available. Please add bikes first.")
        else:
            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in bikes}
            
            with st.form("add_insurance_form"):
                st.write("**Select Bike**")
                selected_bike = st.selectbox("Bike *", options=list(bike_options.keys()), key="bike_select")
                
                st.divider()
                st.write("**Insurance Details**")
                col1, col2 = st.columns(2)
                with col1:
                    insurance_company = st.text_input("Insurance Company *", key="insurance_company")
                    policy_number = st.text_input("Policy Number *", key="policy_number")
                with col2:
                    coverage_type = st.text_input("Coverage Type", placeholder="e.g., Comprehensive, Third Party", key="coverage_type")
                    premium_amount = st.number_input("Premium Amount ($) *", min_value=0.0, value=0.0, step=50.0, key="premium_amount")
                
                st.divider()
                st.write("**Policy Period**")
                col1, col2 = st.columns(2)
                with col1:
                    start_date = st.date_input("Start Date *", value=date.today(), key="start_date")
                with col2:
                    end_date = st.date_input("End Date *", value=date.today() + timedelta(days=365), key="end_date")
                
                payment_status = st.selectbox("Payment Status", ["pending", "paid"], key="payment_status")
                notes = st.text_area("Notes", key="notes")
                
                submitted = st.form_submit_button("Add Insurance", type="primary", use_container_width=True)
                
                if submitted:
                    if not insurance_company or not policy_number:
                        st.error("Insurance company and policy number are required!")
                    else:
                        bike_id = bike_options[selected_bike]
                        
                        new_insurance = YearlyInsurance(
                            bike_id=bike_id,
                            insurance_company=insurance_company,
                            policy_number=policy_number,
                            start_date=start_date,
                            end_date=end_date,
                            premium_amount=premium_amount if premium_amount > 0 else None,
                            coverage_type=coverage_type if coverage_type else None,
                            payment_status=payment_status,
                            notes=notes if notes else None
                        )
                        db.add(new_insurance)
                        db.commit()
                        st.success("Insurance record added successfully!")
                        st.rerun()

finally:
    close_db(db)
