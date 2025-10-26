import streamlit as st
import pandas as pd
from datetime import date
from database import get_db, close_db, Bike
from sqlalchemy import or_
from file_utils import save_uploaded_file
import os

st.set_page_config(page_title="Bikes", page_icon="🏍️", layout="wide")

st.title("🏍️ Bike Inventory Management")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Bikes", "Add New Bike"])
    
    with tab1:
        st.subheader("Bike Inventory")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search bikes", placeholder="Search by make, model, rego, VIN...")
        with col2:
            status_filter = st.selectbox("Filter by Status", ["All", "available", "rented", "maintenance", "retired"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        bikes_query = db.query(Bike).filter(Bike.is_deleted == False)
        if search:
            search_term = f"%{search}%"
            bikes_query = bikes_query.filter(
                or_(
                    Bike.make.ilike(search_term),
                    Bike.model.ilike(search_term),
                    Bike.rego.ilike(search_term),
                    Bike.vin.ilike(search_term)
                )
            )
        if status_filter != "All":
            bikes_query = bikes_query.filter(Bike.status == status_filter)
        
        bikes = bikes_query.order_by(Bike.created_at.desc()).all()
        
        if bikes:
            st.write(f"Found {len(bikes)} bike(s)")
            
            for bike in bikes:
                status_colors = {
                    "available": "🟢",
                    "rented": "🔴",
                    "maintenance": "🟡",
                    "retired": "⚫"
                }
                status_icon = status_colors.get(bike.status, "⚪")
                
                with st.expander(f"{status_icon} {bike.make} {bike.model} ({bike.year}) - {bike.rego}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Vehicle Details**")
                        st.write(f"Make: {bike.make}")
                        st.write(f"Model: {bike.model}")
                        st.write(f"Year: {bike.year}")
                        st.write(f"Color: {bike.color or 'N/A'}")
                        st.write(f"Type: {bike.vehicle_type}")
                    
                    with col2:
                        st.write("**Registration & Identification**")
                        st.write(f"Rego: {bike.rego}")
                        st.write(f"VIN: {bike.vin}")
                        st.write(f"Engine #: {bike.engine_number or 'N/A'}")
                        st.write(f"Odometer: {bike.odometer:,} km" if bike.odometer else "Odometer: N/A")
                        st.write(f"Status: {bike.status}")
                    
                    with col3:
                        st.write("**Pricing & Purchase**")
                        st.write(f"Daily Rate: ${bike.daily_rate:.2f}" if bike.daily_rate else "Daily Rate: N/A")
                        st.write(f"Weekly Rate: ${bike.weekly_rate:.2f}" if bike.weekly_rate else "Weekly Rate: N/A")
                        st.write(f"Monthly Rate: ${bike.monthly_rate:.2f}" if bike.monthly_rate else "Monthly Rate: N/A")
                        st.write(f"Purchase Date: {bike.purchase_date}" if bike.purchase_date else "Purchase Date: N/A")
                        st.write(f"Purchase Price: ${bike.purchase_price:,.2f}" if bike.purchase_price else "Purchase Price: N/A")
                    
                    if bike.notes:
                        st.write("**Notes:**")
                        st.write(bike.notes)
                    
                    if bike.photo_front or bike.photo_back or bike.photo_left or bike.photo_right:
                        st.write("**📸 Condition Photos**")
                        photo_cols = st.columns(4)
                        if bike.photo_front and os.path.exists(bike.photo_front):
                            with photo_cols[0]:
                                st.image(bike.photo_front, caption="Front", use_container_width=True)
                        if bike.photo_back and os.path.exists(bike.photo_back):
                            with photo_cols[1]:
                                st.image(bike.photo_back, caption="Back", use_container_width=True)
                        if bike.photo_left and os.path.exists(bike.photo_left):
                            with photo_cols[2]:
                                st.image(bike.photo_left, caption="Left", use_container_width=True)
                        if bike.photo_right and os.path.exists(bike.photo_right):
                            with photo_cols[3]:
                                st.image(bike.photo_right, caption="Right", use_container_width=True)
                    
                    st.divider()
                    col1, col2 = st.columns([1, 4])
                    with col1:
                        if st.button(f"🗑️ Delete", key=f"del_{bike.id}"):
                            bike.is_deleted = True
                            db.commit()
                            st.success(f"Deleted bike: {bike.make} {bike.model}")
                            st.rerun()
                    with col2:
                        st.caption(f"Bike ID: {bike.id} | Created: {bike.created_at.strftime('%Y-%m-%d')}")
        else:
            st.info("No bikes found. Add your first bike using the 'Add New Bike' tab.")
    
    with tab2:
        st.subheader("Add New Bike")
        
        with st.form("add_bike_form"):
            st.write("**Vehicle Details**")
            col1, col2, col3 = st.columns(3)
            with col1:
                make = st.text_input("Make *", key="make")
                model = st.text_input("Model *", key="model")
            with col2:
                year = st.number_input("Year *", min_value=1900, max_value=2030, value=2020, key="year")
                color = st.text_input("Color", key="color")
            with col3:
                vehicle_type = st.selectbox("Vehicle Type", ["motorcycle", "car"], key="vehicle_type")
                status = st.selectbox("Status", ["available", "rented", "maintenance", "retired"], key="status")
            
            st.divider()
            st.write("**Registration & Identification**")
            col1, col2, col3 = st.columns(3)
            with col1:
                rego = st.text_input("Registration Number *", key="rego")
                vin = st.text_input("VIN *", key="vin")
            with col2:
                engine_number = st.text_input("Engine Number", key="engine_number")
                odometer = st.number_input("Odometer (km)", min_value=0, value=0, key="odometer")
            
            st.divider()
            st.write("**Pricing**")
            col1, col2, col3 = st.columns(3)
            with col1:
                daily_rate = st.number_input("Daily Rate ($)", min_value=0.0, value=0.0, step=10.0, key="daily_rate")
            with col2:
                weekly_rate = st.number_input("Weekly Rate ($)", min_value=0.0, value=0.0, step=50.0, key="weekly_rate")
            with col3:
                monthly_rate = st.number_input("Monthly Rate ($)", min_value=0.0, value=0.0, step=100.0, key="monthly_rate")
            
            st.divider()
            st.write("**Purchase Information**")
            col1, col2 = st.columns(2)
            with col1:
                purchase_date = st.date_input("Purchase Date", value=None, key="purchase_date")
            with col2:
                purchase_price = st.number_input("Purchase Price ($)", min_value=0.0, value=0.0, step=100.0, key="purchase_price")
            
            notes = st.text_area("Notes", key="notes")
            
            st.divider()
            st.write("**📸 Condition Photos (Optional)**")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                photo_front = st.file_uploader("Front View", type=["jpg", "jpeg", "png"], key="photo_front")
            with col2:
                photo_back = st.file_uploader("Back View", type=["jpg", "jpeg", "png"], key="photo_back")
            with col3:
                photo_left = st.file_uploader("Left Side", type=["jpg", "jpeg", "png"], key="photo_left")
            with col4:
                photo_right = st.file_uploader("Right Side", type=["jpg", "jpeg", "png"], key="photo_right")
            
            submitted = st.form_submit_button("Add Bike", type="primary", use_container_width=True)
            
            if submitted:
                if not make or not model or not rego or not vin:
                    st.error("Make, Model, Registration Number, and VIN are required!")
                else:
                    existing_rego = db.query(Bike).filter(Bike.rego == rego, Bike.is_deleted == False).first()
                    existing_vin = db.query(Bike).filter(Bike.vin == vin, Bike.is_deleted == False).first()
                    
                    if existing_rego:
                        st.error(f"A bike with registration number '{rego}' already exists!")
                    elif existing_vin:
                        st.error(f"A bike with VIN '{vin}' already exists!")
                    else:
                        new_bike = Bike(
                            make=make,
                            model=model,
                            year=year,
                            color=color if color else None,
                            rego=rego,
                            vin=vin,
                            engine_number=engine_number if engine_number else None,
                            odometer=odometer if odometer else 0,
                            status=status,
                            vehicle_type=vehicle_type,
                            daily_rate=daily_rate if daily_rate > 0 else None,
                            weekly_rate=weekly_rate if weekly_rate > 0 else None,
                            monthly_rate=monthly_rate if monthly_rate > 0 else None,
                            purchase_date=purchase_date if purchase_date else None,
                            purchase_price=purchase_price if purchase_price > 0 else None,
                            notes=notes if notes else None,
                            is_deleted=False
                        )
                        db.add(new_bike)
                        db.commit()
                        db.refresh(new_bike)
                        
                        if photo_front:
                            file_path = save_uploaded_file(photo_front, "bikes", f"bike_{new_bike.id}_front")
                            new_bike.photo_front = file_path
                        
                        if photo_back:
                            file_path = save_uploaded_file(photo_back, "bikes", f"bike_{new_bike.id}_back")
                            new_bike.photo_back = file_path
                        
                        if photo_left:
                            file_path = save_uploaded_file(photo_left, "bikes", f"bike_{new_bike.id}_left")
                            new_bike.photo_left = file_path
                        
                        if photo_right:
                            file_path = save_uploaded_file(photo_right, "bikes", f"bike_{new_bike.id}_right")
                            new_bike.photo_right = file_path
                        
                        db.commit()
                        st.success(f"Bike {make} {model} added successfully!")
                        st.rerun()

finally:
    close_db(db)
