import streamlit as st
import pandas as pd
from datetime import date
from database import get_db, close_db, BikeSwap, Customer, Bike, Rental

st.set_page_config(page_title="Bike Swaps", page_icon="🔄", layout="wide")

st.title("🔄 Bike Swap Management")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Swaps", "Record New Swap"])
    
    with tab1:
        st.subheader("Bike Swap Records")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            search = st.text_input("🔍 Search swaps", placeholder="Search by customer name...")
        with col2:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        swaps = db.query(BikeSwap).order_by(BikeSwap.swap_date.desc()).all()
        
        if swaps:
            st.write(f"Found {len(swaps)} swap(s)")
            
            for swap in swaps:
                customer = db.query(Customer).filter(Customer.id == swap.customer_id).first()
                old_bike = db.query(Bike).filter(Bike.id == swap.old_bike_id).first()
                new_bike = db.query(Bike).filter(Bike.id == swap.new_bike_id).first()
                
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else "Unknown"
                old_bike_name = f"{old_bike.make} {old_bike.model} ({old_bike.rego})" if old_bike else "Unknown"
                new_bike_name = f"{new_bike.make} {new_bike.model} ({new_bike.rego})" if new_bike else "Unknown"
                
                with st.expander(f"📅 {swap.swap_date} - {customer_name}: {old_bike_name} → {new_bike_name}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Customer & Rental**")
                        st.write(f"Customer: {customer_name}")
                        if swap.rental_id:
                            st.write(f"Rental ID: {swap.rental_id}")
                        st.write(f"Swap Date: {swap.swap_date}")
                    
                    with col2:
                        st.write("**Old Bike Returned**")
                        st.write(f"Bike: {old_bike_name}")
                        if swap.old_bike_odometer:
                            st.write(f"Odometer: {swap.old_bike_odometer:,} km")
                    
                    with col3:
                        st.write("**New Bike Issued**")
                        st.write(f"Bike: {new_bike_name}")
                        if swap.new_bike_odometer:
                            st.write(f"Odometer: {swap.new_bike_odometer:,} km")
                    
                    if swap.reason:
                        st.write("**Reason for Swap:**")
                        st.write(swap.reason)
                    
                    if swap.notes:
                        st.write("**Notes:**")
                        st.write(swap.notes)
                    
                    st.divider()
                    col1, col2 = st.columns([1, 4])
                    with col1:
                        if st.button(f"🗑️ Delete", key=f"del_{swap.id}"):
                            db.delete(swap)
                            db.commit()
                            st.success("Swap record deleted!")
                            st.rerun()
                    with col2:
                        st.caption(f"Swap ID: {swap.id} | Created: {swap.created_at.strftime('%Y-%m-%d')}")
        else:
            st.info("No swap records found.")
    
    with tab2:
        st.subheader("Record New Bike Swap")
        
        active_rentals = db.query(Rental).filter(Rental.status == "active").all()
        available_bikes = db.query(Bike).filter(Bike.is_deleted == False, Bike.status == "available").all()
        
        if not active_rentals:
            st.warning("No active rentals found. Swaps can only be recorded for active rentals.")
        elif not available_bikes:
            st.warning("No available bikes for swap.")
        else:
            rental_options = {}
            for rental in active_rentals:
                customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
                bike = db.query(Bike).filter(Bike.id == rental.bike_id).first()
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else "Unknown"
                bike_name = f"{bike.make} {bike.model} ({bike.rego})" if bike else "Unknown"
                rental_options[f"{customer_name} - {bike_name}"] = (rental.id, rental.customer_id, rental.bike_id)
            
            bike_options = {f"{b.make} {b.model} ({b.rego})": b.id for b in available_bikes}
            
            with st.form("record_swap_form"):
                st.write("**Select Active Rental**")
                selected_rental = st.selectbox("Active Rental *", options=list(rental_options.keys()), key="rental_select")
                
                rental_id, customer_id, old_bike_id = rental_options[selected_rental]
                
                st.divider()
                st.write("**New Bike Selection**")
                selected_new_bike = st.selectbox("New Bike *", options=list(bike_options.keys()), key="new_bike_select")
                
                st.divider()
                st.write("**Swap Details**")
                col1, col2 = st.columns(2)
                with col1:
                    swap_date = st.date_input("Swap Date *", value=date.today(), key="swap_date")
                    old_bike_odometer = st.number_input("Old Bike Odometer (km)", min_value=0, value=0, key="old_odometer")
                with col2:
                    new_bike_odometer = st.number_input("New Bike Odometer (km)", min_value=0, value=0, key="new_odometer")
                
                reason = st.text_area("Reason for Swap *", key="reason")
                notes = st.text_area("Additional Notes", key="notes")
                
                submitted = st.form_submit_button("Record Swap", type="primary", use_container_width=True)
                
                if submitted:
                    if not reason:
                        st.error("Please provide a reason for the swap!")
                    else:
                        new_bike_id = bike_options[selected_new_bike]
                        
                        new_swap = BikeSwap(
                            rental_id=rental_id,
                            customer_id=customer_id,
                            old_bike_id=old_bike_id,
                            new_bike_id=new_bike_id,
                            swap_date=swap_date,
                            old_bike_odometer=old_bike_odometer if old_bike_odometer > 0 else None,
                            new_bike_odometer=new_bike_odometer if new_bike_odometer > 0 else None,
                            reason=reason,
                            notes=notes if notes else None
                        )
                        db.add(new_swap)
                        
                        old_bike = db.query(Bike).filter(Bike.id == old_bike_id).first()
                        new_bike = db.query(Bike).filter(Bike.id == new_bike_id).first()
                        rental = db.query(Rental).filter(Rental.id == rental_id).first()
                        
                        if old_bike:
                            old_bike.status = "available"
                            if old_bike_odometer > 0:
                                old_bike.odometer = old_bike_odometer
                        
                        if new_bike:
                            new_bike.status = "rented"
                        
                        if rental:
                            rental.bike_id = new_bike_id
                        
                        db.commit()
                        st.success("Bike swap recorded successfully!")
                        st.rerun()

finally:
    close_db(db)
