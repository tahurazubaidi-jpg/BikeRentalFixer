import streamlit as st
import pandas as pd
from datetime import date
from database import get_db, close_db, ServiceHistory, Bike
from sqlalchemy import or_

st.set_page_config(page_title="Service History", page_icon="🔧", layout="wide")

st.title("🔧 Service History Tracking")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Service Records", "Add Service Record"])
    
    with tab1:
        st.subheader("Service History")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            search = st.text_input("🔍 Search by VIN or Rego", placeholder="Enter VIN or registration number...")
        with col2:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        service_query = db.query(ServiceHistory).join(Bike, ServiceHistory.bike_id == Bike.id)
        
        if search:
            search_term = f"%{search}%"
            service_query = service_query.filter(
                or_(
                    Bike.rego.ilike(search_term),
                    Bike.vin.ilike(search_term)
                )
            )
        
        services = service_query.order_by(ServiceHistory.service_date.desc()).all()
        
        if services:
            st.write(f"Found {len(services)} service record(s)")
            
            for service in services:
                bike = db.query(Bike).filter(Bike.id == service.bike_id).first()
                bike_info = f"{bike.make} {bike.model} ({bike.rego})" if bike else "Unknown Bike"
                
                with st.expander(f"📅 {service.service_date} - {bike_info} - {service.service_type}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Service Details**")
                        st.write(f"Date: {service.service_date}")
                        st.write(f"Type: {service.service_type}")
                        st.write(f"Odometer: {service.odometer_reading:,} km" if service.odometer_reading else "Odometer: N/A")
                        st.write(f"Cost: ${service.cost:.2f}" if service.cost else "Cost: N/A")
                    
                    with col2:
                        st.write("**Bike Information**")
                        if bike:
                            st.write(f"Make/Model: {bike.make} {bike.model}")
                            st.write(f"Rego: {bike.rego}")
                            st.write(f"VIN: {bike.vin}")
                    
                    with col3:
                        st.write("**Next Service**")
                        st.write(f"Due Date: {service.next_service_due}" if service.next_service_due else "Due Date: N/A")
                        st.write(f"Due KM: {service.next_service_km:,} km" if service.next_service_km else "Due KM: N/A")
                        st.write(f"Mechanic: {service.mechanic_name or 'N/A'}")
                    
                    if service.description:
                        st.write("**Description:**")
                        st.write(service.description)
                    
                    if service.parts_replaced:
                        st.write("**Parts Replaced:**")
                        st.write(service.parts_replaced)
                    
                    if service.notes:
                        st.write("**Notes:**")
                        st.write(service.notes)
                    
                    st.divider()
                    col1, col2, col3 = st.columns([1, 1, 3])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{service.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{service.id}'] = True
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Delete", key=f"del_{service.id}", use_container_width=True):
                            db.delete(service)
                            db.commit()
                            st.success("Service record deleted successfully!")
                            st.rerun()
                    with col3:
                        st.caption(f"Service ID: {service.id} | Created: {service.created_at.strftime('%Y-%m-%d')}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{service.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Service Record: {bike_info}")
                        
                        with st.form(key=f"edit_form_{service.id}"):
                            st.write("**Bike Selection**")
                            
                            # Prepare bike options
                            all_bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
                            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in all_bikes}
                            bike_list = list(bike_options.keys())
                            
                            # Find current bike index
                            current_bike_key = f"{bike.make} {bike.model} ({bike.rego})" if bike else bike_list[0]
                            current_bike_index = bike_list.index(current_bike_key) if current_bike_key in bike_list else 0
                            
                            edit_bike = st.selectbox("Select Bike *", options=bike_list, index=current_bike_index, key=f"edit_bike_{service.id}")
                            
                            st.divider()
                            st.write("**Service Details**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_service_date = st.date_input("Service Date *", value=service.service_date, key=f"edit_date_{service.id}")
                                service_types = ["routine", "repair", "inspection"]
                                current_type_index = service_types.index(service.service_type) if service.service_type in service_types else 0
                                edit_service_type = st.selectbox("Service Type *", service_types, index=current_type_index, key=f"edit_type_{service.id}")
                            with col2:
                                edit_odometer = st.number_input("Odometer Reading (km)", min_value=0, value=service.odometer_reading if service.odometer_reading else 0, key=f"edit_odo_{service.id}")
                                edit_cost = st.number_input("Service Cost ($)", min_value=0.0, value=float(service.cost) if service.cost else 0.0, step=10.0, key=f"edit_cost_{service.id}")
                            
                            edit_description = st.text_area("Description", value=service.description or "", key=f"edit_desc_{service.id}")
                            edit_mechanic = st.text_input("Mechanic Name", value=service.mechanic_name or "", key=f"edit_mech_{service.id}")
                            edit_notes = st.text_area("Additional Notes", value=service.notes or "", key=f"edit_notes_{service.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                # Update service
                                service.bike_id = bike_options[edit_bike]
                                service.service_date = edit_service_date
                                service.service_type = edit_service_type
                                service.description = edit_description if edit_description else None
                                service.odometer_reading = edit_odometer if edit_odometer > 0 else None
                                service.cost = edit_cost if edit_cost > 0 else None
                                service.mechanic_name = edit_mechanic if edit_mechanic else None
                                service.notes = edit_notes if edit_notes else None
                                
                                db.commit()
                                st.success(f"✅ Service record updated successfully!")
                                st.balloons()
                                st.session_state[f'show_edit_form_{service.id}'] = False
                                st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{service.id}'] = False
                                st.rerun()
        else:
            st.info("No service records found. Add your first service record using the 'Add Service Record' tab.")
    
    with tab2:
        st.subheader("Add Service Record")
        
        bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
        bike_options = {f"{bike.make} {bike.model} ({bike.rego})": bike.id for bike in bikes}
        
        if not bikes:
            st.warning("No bikes available. Please add bikes first before recording service history.")
        else:
            with st.form("add_service_form"):
                st.write("**Bike Selection**")
                selected_bike = st.selectbox("Select Bike *", options=list(bike_options.keys()), key="bike_select")
                
                st.divider()
                st.write("**Service Details**")
                col1, col2 = st.columns(2)
                with col1:
                    service_date = st.date_input("Service Date *", value=date.today(), key="service_date")
                    service_type = st.selectbox("Service Type *", ["routine", "repair", "inspection"], key="service_type")
                with col2:
                    odometer_reading = st.number_input("Odometer Reading (km)", min_value=0, value=0, key="odometer_reading")
                    cost = st.number_input("Service Cost ($)", min_value=0.0, value=0.0, step=10.0, key="cost")
                
                description = st.text_area("Description", key="description")
                parts_replaced = st.text_area("Parts Replaced", key="parts_replaced")
                mechanic_name = st.text_input("Mechanic Name", key="mechanic_name")
                
                st.divider()
                st.write("**Next Service Information**")
                col1, col2 = st.columns(2)
                with col1:
                    next_service_due = st.date_input("Next Service Due Date", value=None, key="next_service_due")
                with col2:
                    next_service_km = st.number_input("Next Service Due KM", min_value=0, value=0, key="next_service_km")
                
                notes = st.text_area("Additional Notes", key="notes")
                
                submitted = st.form_submit_button("Add Service Record", type="primary", use_container_width=True)
                
                if submitted:
                    if not selected_bike:
                        st.error("Please select a bike!")
                    else:
                        bike_id = bike_options[selected_bike]
                        
                        new_service = ServiceHistory(
                            bike_id=bike_id,
                            service_date=service_date,
                            service_type=service_type,
                            description=description if description else None,
                            odometer_reading=odometer_reading if odometer_reading > 0 else None,
                            cost=cost if cost > 0 else None,
                            mechanic_name=mechanic_name if mechanic_name else None,
                            next_service_due=next_service_due if next_service_due else None,
                            next_service_km=next_service_km if next_service_km > 0 else None,
                            parts_replaced=parts_replaced if parts_replaced else None,
                            notes=notes if notes else None
                        )
                        db.add(new_service)
                        
                        if odometer_reading > 0:
                            bike = db.query(Bike).filter(Bike.id == bike_id).first()
                            if bike:
                                bike.odometer = odometer_reading
                        
                        db.commit()
                        st.success("Service record added successfully!")
                        st.rerun()

finally:
    close_db(db)
