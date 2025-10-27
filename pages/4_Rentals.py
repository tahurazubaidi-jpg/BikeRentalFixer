import streamlit as st
import pandas as pd
from datetime import date, datetime, timedelta
from database import get_db, close_db, Rental, Customer, Bike
from esignature_handler import generate_signing_url, generate_rental_agreement_pdf
from email_notifications import send_esignature_request
import os

st.set_page_config(page_title="Rentals", page_icon="📋", layout="wide")

# Professional Header with Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    try:
        st.image("attached_assets/logo_1761496328829.jpeg", width=100)
    except:
        st.write("📋")
with col_title:
    st.title("Rental Management")
    st.caption("Manage bike rentals and send electronic agreements")

st.divider()

# Initialize session state for success messages
if 'rental_saved' not in st.session_state:
    st.session_state.rental_saved = False
if 'rental_info' not in st.session_state:
    st.session_state.rental_info = ""
if 'agreement_sent' not in st.session_state:
    st.session_state.agreement_sent = False
if 'agreement_customer' not in st.session_state:
    st.session_state.agreement_customer = ""

db = get_db()

# Show success popups
if st.session_state.rental_saved:
    st.success(f"✅ Rental created successfully! {st.session_state.rental_info}")
    st.balloons()
    st.session_state.rental_saved = False
    st.session_state.rental_info = ""

if st.session_state.agreement_sent:
    st.success(f"✅ Agreement sent to {st.session_state.agreement_customer}! Customer will receive an email with a signing link.")
    st.balloons()
    st.session_state.agreement_sent = False
    st.session_state.agreement_customer = ""

try:
    tab1, tab2 = st.tabs(["View Rentals", "Create New Rental"])
    
    with tab1:
        st.subheader("Rental Records")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search", placeholder="Search by customer name, bike...")
        with col2:
            status_filter = st.selectbox("Filter by Status", ["All", "active", "completed", "cancelled"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        rentals_query = db.query(Rental)
        if status_filter != "All":
            rentals_query = rentals_query.filter(Rental.status == status_filter)
        
        rentals = rentals_query.order_by(Rental.created_at.desc()).all()
        
        filtered_rentals = []
        for rental in rentals:
            if search:
                customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
                bike = db.query(Bike).filter(Bike.id == rental.bike_id).first()
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else ""
                bike_name = f"{bike.make} {bike.model}" if bike else ""
                
                if search.lower() not in customer_name.lower() and search.lower() not in bike_name.lower():
                    continue
            filtered_rentals.append(rental)
        
        if filtered_rentals:
            st.write(f"Found {len(filtered_rentals)} rental(s)")
            
            for rental in filtered_rentals:
                customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
                bike = db.query(Bike).filter(Bike.id == rental.bike_id).first()
                
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else "Unknown Customer"
                bike_name = f"{bike.make} {bike.model} ({bike.rego})" if bike else "Unknown Bike"
                
                status_colors = {
                    "active": "🟢",
                    "completed": "⚫",
                    "cancelled": "🔴"
                }
                status_icon = status_colors.get(rental.status, "⚪")
                
                with st.expander(f"{status_icon} {customer_name} - {bike_name} | {rental.start_date} to {rental.end_date}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Customer & Bike**")
                        st.write(f"Customer: {customer_name}")
                        st.write(f"Bike: {bike_name}")
                        st.write(f"Status: {rental.status}")
                    
                    with col2:
                        st.write("**Rental Period**")
                        st.write(f"Start Date: {rental.start_date}")
                        st.write(f"End Date: {rental.end_date}")
                        if rental.actual_return_date:
                            st.write(f"Actual Return: {rental.actual_return_date}")
                        days_rented = (rental.end_date - rental.start_date).days + 1
                        st.write(f"Duration: {days_rented} day(s)")
                    
                    with col3:
                        st.write("**Financial**")
                        st.write(f"Daily Rate: ${rental.daily_rate:.2f}" if rental.daily_rate else "Daily Rate: N/A")
                        st.write(f"Total Amount: ${rental.total_amount:.2f}" if rental.total_amount else "Total: N/A")
                        st.write(f"Deposit: ${rental.deposit_amount:.2f}" if rental.deposit_amount else "Deposit: N/A")
                        st.write(f"Deposit Paid: {'✅' if rental.deposit_paid else '❌'}")
                        st.write(f"Rental Paid: {'✅' if rental.rental_paid else '❌'}")
                    
                    if rental.odometer_start:
                        st.write(f"**Odometer Start:** {rental.odometer_start:,} km")
                    if rental.odometer_end:
                        st.write(f"**Odometer End:** {rental.odometer_end:,} km")
                    
                    if rental.notes:
                        st.write("**Notes:**")
                        st.write(rental.notes)
                    
                    # Agreement Status
                    st.divider()
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        agreement_status = "✅ Signed" if rental.agreement_signed else ("📧 Sent" if rental.agreement_sent else "❌ Not Sent")
                        st.metric("Agreement Status", agreement_status)
                    with col2:
                        if rental.agreement_signed and rental.agreement_signed_date:
                            st.metric("Signed Date", rental.agreement_signed_date.strftime("%d %b %Y"))
                    with col3:
                        if rental.signed_agreement_file and os.path.exists(rental.signed_agreement_file):
                            st.write("📄 Signed document available")
                    
                    st.divider()
                    
                    col1, col2, col3, col4, col5 = st.columns(5)
                    
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{rental.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{rental.id}'] = True
                            st.rerun()
                    
                    with col2:
                        if not rental.agreement_signed:
                            # Store rental_id to avoid reference issues
                            current_rental_id = rental.id
                            if st.button(f"📧 Send Agreement", key=f"send_{current_rental_id}"):
                                # Re-query rental to ensure we have the correct object
                                try:
                                    fresh_rental = db.query(Rental).filter(Rental.id == current_rental_id).first()
                                    if not fresh_rental:
                                        st.error("Rental not found")
                                    else:
                                        signing_url, token = generate_signing_url(fresh_rental.id, db)
                                        
                                        # Prepare rental details
                                        rental_details = {
                                            'bike_name': bike_name,
                                            'start_date': fresh_rental.start_date.strftime("%d %B %Y"),
                                            'end_date': fresh_rental.end_date.strftime("%d %B %Y"),
                                            'daily_rate': fresh_rental.daily_rate,
                                            'total_amount': fresh_rental.total_amount
                                        }
                                        
                                        # Check if customer has email
                                        if not customer or not customer.email:
                                            st.error("Customer email is required to send agreement")
                                        else:
                                            # Send e-signature request email
                                            result = send_esignature_request(
                                                customer.email,
                                                customer_name,
                                                fresh_rental.id,
                                                rental_details,
                                                signing_url
                                            )
                                            
                                            if result.get('success'):
                                                fresh_rental.agreement_sent = True
                                                db.commit()
                                                st.session_state.agreement_sent = True
                                                st.session_state.agreement_customer = customer_name
                                                st.rerun()
                                            else:
                                                st.error(f"Failed to send agreement: {result.get('error')}")
                                except Exception as e:
                                    st.error(f"Error sending agreement: {str(e)}")
                    
                    with col3:
                        if rental.status == "active" and st.button(f"✅ Complete", key=f"complete_{rental.id}"):
                            rental.status = "completed"
                            rental.actual_return_date = date.today()
                            if bike:
                                bike.status = "available"
                            db.commit()
                            st.success("Rental completed!")
                            st.rerun()
                    
                    with col4:
                        if rental.status == "active" and st.button(f"❌ Cancel", key=f"cancel_{rental.id}"):
                            rental.status = "cancelled"
                            if bike:
                                bike.status = "available"
                            db.commit()
                            st.success("Rental cancelled!")
                            st.rerun()
                    
                    with col5:
                        if st.button(f"🗑️ Delete", key=f"del_{rental.id}"):
                            db.delete(rental)
                            db.commit()
                            st.success("Rental deleted!")
                            st.rerun()
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{rental.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Rental: {customer_name} - {bike_name}")
                        
                        with st.form(key=f"edit_form_{rental.id}"):
                            st.write("**Select Customer & Bike**")
                            
                            # Prepare customer and bike options
                            all_customers = db.query(Customer).all()
                            all_bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
                            
                            customer_options = {f"{c.first_name} {c.last_name} ({c.email or c.phone or 'No contact'})": c.id for c in all_customers}
                            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in all_bikes}
                            
                            # Find current indices
                            current_customer_key = f"{customer.first_name} {customer.last_name} ({customer.email or customer.phone or 'No contact'})" if customer else list(customer_options.keys())[0]
                            current_bike_key = f"{bike.make} {bike.model} ({bike.rego})" if bike else list(bike_options.keys())[0]
                            
                            customer_list = list(customer_options.keys())
                            bike_list = list(bike_options.keys())
                            
                            current_customer_index = customer_list.index(current_customer_key) if current_customer_key in customer_list else 0
                            current_bike_index = bike_list.index(current_bike_key) if current_bike_key in bike_list else 0
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_customer = st.selectbox("Customer *", options=customer_list, index=current_customer_index, key=f"edit_customer_{rental.id}")
                            with col2:
                                edit_bike = st.selectbox("Bike *", options=bike_list, index=current_bike_index, key=f"edit_bike_{rental.id}")
                            
                            st.divider()
                            st.write("**Rental Period**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_start_date = st.date_input("Start Date *", value=rental.start_date, key=f"edit_start_{rental.id}")
                            with col2:
                                edit_end_date = st.date_input("End Date *", value=rental.end_date, key=f"edit_end_{rental.id}")
                            
                            st.divider()
                            st.write("**Pricing & Payment**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_daily_rate = st.number_input("Daily Rate ($) *", min_value=0.0, value=float(rental.daily_rate) if rental.daily_rate else 0.0, step=10.0, key=f"edit_daily_{rental.id}")
                                edit_deposit_amount = st.number_input("Deposit Amount ($)", min_value=0.0, value=float(rental.deposit_amount) if rental.deposit_amount else 0.0, step=50.0, key=f"edit_deposit_{rental.id}")
                            with col2:
                                edit_total_amount = st.number_input("Total Amount ($) *", min_value=0.0, value=float(rental.total_amount) if rental.total_amount else 0.0, step=10.0, key=f"edit_total_{rental.id}")
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_deposit_paid = st.checkbox("Deposit Paid", value=rental.deposit_paid, key=f"edit_dep_paid_{rental.id}")
                            with col2:
                                edit_rental_paid = st.checkbox("Rental Paid", value=rental.rental_paid, key=f"edit_rent_paid_{rental.id}")
                            
                            st.divider()
                            st.write("**Notes**")
                            edit_notes = st.text_area("Notes", value=rental.notes or "", key=f"edit_notes_{rental.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                # Update rental
                                rental.customer_id = customer_options[edit_customer]
                                rental.bike_id = bike_options[edit_bike]
                                rental.start_date = edit_start_date
                                rental.end_date = edit_end_date
                                rental.daily_rate = edit_daily_rate
                                rental.total_amount = edit_total_amount
                                rental.deposit_amount = edit_deposit_amount if edit_deposit_amount > 0 else None
                                rental.deposit_paid = edit_deposit_paid
                                rental.rental_paid = edit_rental_paid
                                rental.notes = edit_notes if edit_notes else None
                                
                                db.commit()
                                st.success(f"✅ Rental updated successfully!")
                                st.balloons()
                                st.session_state[f'show_edit_form_{rental.id}'] = False
                                st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{rental.id}'] = False
                                st.rerun()
        else:
            st.info("No rentals found. Create a new rental using the 'Create New Rental' tab.")
    
    with tab2:
        st.subheader("Create New Rental")
        
        customers = db.query(Customer).all()
        bikes = db.query(Bike).filter(Bike.is_deleted == False, Bike.status == "available").all()
        
        if not customers:
            st.warning("No customers available. Please add customers first.")
        elif not bikes:
            st.warning("No available bikes. Please add bikes or make existing bikes available.")
        else:
            customer_options = {f"{c.first_name} {c.last_name} ({c.email or c.phone or 'No contact'})": c.id for c in customers}
            bike_options = {f"{b.make} {b.model} ({b.rego}) - ${b.daily_rate:.2f}/day" if b.daily_rate else f"{b.make} {b.model} ({b.rego})": b.id for b in bikes}
            
            with st.form("create_rental_form"):
                st.write("**Select Customer & Bike**")
                col1, col2 = st.columns(2)
                with col1:
                    selected_customer = st.selectbox("Customer *", options=list(customer_options.keys()), key="customer_select")
                with col2:
                    selected_bike = st.selectbox("Bike *", options=list(bike_options.keys()), key="bike_select")
                
                st.divider()
                st.write("**Rental Period**")
                col1, col2 = st.columns(2)
                with col1:
                    start_date = st.date_input("Start Date *", value=date.today(), key="start_date")
                with col2:
                    end_date = st.date_input("End Date *", value=date.today() + timedelta(days=7), key="end_date")
                
                if end_date < start_date:
                    st.error("End date must be after start date!")
                
                days = (end_date - start_date).days + 1
                st.info(f"Rental duration: {days} day(s)")
                
                st.divider()
                st.write("**Pricing & Payment**")
                col1, col2 = st.columns(2)
                with col1:
                    daily_rate = st.number_input("Daily Rate ($) *", min_value=0.0, value=50.0, step=10.0, key="daily_rate")
                    deposit_amount = st.number_input("Deposit Amount ($)", min_value=0.0, value=0.0, step=50.0, key="deposit_amount")
                
                with col2:
                    calculated_total = daily_rate * days
                    total_amount = st.number_input("Total Amount ($) *", min_value=0.0, value=calculated_total, step=10.0, key="total_amount")
                    
                col1, col2 = st.columns(2)
                with col1:
                    deposit_paid = st.checkbox("Deposit Paid", value=False, key="deposit_paid")
                with col2:
                    rental_paid = st.checkbox("Rental Paid", value=False, key="rental_paid")
                
                st.divider()
                st.write("**Odometer & Notes**")
                col1, col2 = st.columns(2)
                with col1:
                    odometer_start = st.number_input("Odometer Start (km)", min_value=0, value=0, key="odometer_start")
                
                notes = st.text_area("Notes", key="notes")
                
                submitted = st.form_submit_button("Create Rental", type="primary", use_container_width=True)
                
                if submitted:
                    customer_id = customer_options[selected_customer]
                    bike_id = bike_options[selected_bike]
                    
                    new_rental = Rental(
                        customer_id=customer_id,
                        bike_id=bike_id,
                        start_date=start_date,
                        end_date=end_date,
                        daily_rate=daily_rate,
                        total_amount=total_amount,
                        deposit_amount=deposit_amount if deposit_amount > 0 else None,
                        deposit_paid=deposit_paid,
                        rental_paid=rental_paid,
                        status="active",
                        odometer_start=odometer_start if odometer_start > 0 else None,
                        notes=notes if notes else None
                    )
                    db.add(new_rental)
                    
                    bike = db.query(Bike).filter(Bike.id == bike_id).first()
                    if bike:
                        bike.status = "rented"
                    
                    db.commit()
                    db.refresh(new_rental)
                    
                    # Set session state for success message
                    st.session_state.rental_saved = True
                    st.session_state.rental_info = f"Rental #{new_rental.id} for {selected_customer.split('(')[0].strip()}"
                    st.rerun()

finally:
    close_db(db)
