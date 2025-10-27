import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import get_db, close_db, PaymentRevenue, Customer, Rental

st.set_page_config(page_title="Payments & Revenue", page_icon="💰", layout="wide")

st.title("💰 Payments & Revenue Tracking")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Payments", "Record Payment"])
    
    with tab1:
        st.subheader("Payment Records")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            date_filter = st.selectbox("Filter by Period", ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days", "This Year"])
        with col2:
            payment_type_filter = st.selectbox("Payment Type", ["All", "rental", "deposit", "late_fee", "other"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        payments_query = db.query(PaymentRevenue)
        
        if date_filter == "Last 7 Days":
            filter_date = date.today() - timedelta(days=7)
            payments_query = payments_query.filter(PaymentRevenue.payment_date >= filter_date)
        elif date_filter == "Last 30 Days":
            filter_date = date.today() - timedelta(days=30)
            payments_query = payments_query.filter(PaymentRevenue.payment_date >= filter_date)
        elif date_filter == "Last 90 Days":
            filter_date = date.today() - timedelta(days=90)
            payments_query = payments_query.filter(PaymentRevenue.payment_date >= filter_date)
        elif date_filter == "This Year":
            filter_date = date(date.today().year, 1, 1)
            payments_query = payments_query.filter(PaymentRevenue.payment_date >= filter_date)
        
        if payment_type_filter != "All":
            payments_query = payments_query.filter(PaymentRevenue.payment_type == payment_type_filter)
        
        payments = payments_query.order_by(PaymentRevenue.payment_date.desc()).all()
        
        if payments:
            total_revenue = sum(p.amount for p in payments)
            st.metric("Total Revenue (Filtered)", f"${total_revenue:,.2f}")
            st.write(f"Found {len(payments)} payment(s)")
            
            for payment in payments:
                customer = db.query(Customer).filter(Customer.id == payment.customer_id).first() if payment.customer_id else None
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else "N/A"
                
                with st.expander(f"💵 {payment.payment_date} - ${payment.amount:.2f} - {customer_name}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Payment Details**")
                        st.write(f"Date: {payment.payment_date}")
                        st.write(f"Amount: ${payment.amount:.2f}")
                        st.write(f"Type: {payment.payment_type}")
                    
                    with col2:
                        st.write("**Transaction Info**")
                        st.write(f"Method: {payment.payment_method}")
                        st.write(f"Reference: {payment.reference or 'N/A'}")
                        st.write(f"Customer: {customer_name}")
                    
                    with col3:
                        st.write("**Associated Records**")
                        if payment.rental_id:
                            st.write(f"Rental ID: {payment.rental_id}")
                        if payment.customer_id:
                            st.write(f"Customer ID: {payment.customer_id}")
                    
                    if payment.description:
                        st.write("**Description:**")
                        st.write(payment.description)
                    
                    st.divider()
                    col1, col2, col3 = st.columns([1, 1, 3])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{payment.id}", use_container_width=True):
                            st.session_state[f'show_edit_form_{payment.id}'] = True
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Delete", key=f"del_{payment.id}", use_container_width=True):
                            db.delete(payment)
                            db.commit()
                            st.success("Payment deleted!")
                            st.rerun()
                    with col3:
                        st.caption(f"Payment ID: {payment.id} | Created: {payment.created_at.strftime('%Y-%m-%d')}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_form_{payment.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Payment: ${payment.amount:.2f}")
                        
                        with st.form(key=f"edit_form_{payment.id}"):
                            st.write("**Payment Details**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_payment_date = st.date_input("Payment Date *", value=payment.payment_date, key=f"edit_date_{payment.id}")
                                edit_amount = st.number_input("Amount ($) *", min_value=0.0, value=float(payment.amount), step=10.0, key=f"edit_amount_{payment.id}")
                            with col2:
                                payment_types = ["rental", "deposit", "late_fee", "other"]
                                current_type_index = payment_types.index(payment.payment_type) if payment.payment_type in payment_types else 0
                                edit_payment_type = st.selectbox("Payment Type *", payment_types, index=current_type_index, key=f"edit_type_{payment.id}")
                                
                                payment_methods = ["cash", "card", "bank_transfer"]
                                current_method_index = payment_methods.index(payment.payment_method) if payment.payment_method in payment_methods else 0
                                edit_payment_method = st.selectbox("Payment Method *", payment_methods, index=current_method_index, key=f"edit_method_{payment.id}")
                            
                            st.divider()
                            st.write("**Associated Records (Optional)**")
                            
                            # Prepare customer and rental options
                            all_customers = db.query(Customer).all()
                            all_rentals = db.query(Rental).all()
                            
                            customer_options = {"None": None}
                            if all_customers:
                                customer_options.update({f"{c.first_name} {c.last_name} ({c.email or c.phone or 'ID: ' + str(c.id)})": c.id for c in all_customers})
                            
                            rental_options = {"None": None}
                            if all_rentals:
                                for r in all_rentals:
                                    c = db.query(Customer).filter(Customer.id == r.customer_id).first()
                                    c_name = f"{c.first_name} {c.last_name}" if c else "Unknown"
                                    rental_options[f"Rental #{r.id} - {c_name} ({r.start_date} to {r.end_date})"] = r.id
                            
                            customer_list = list(customer_options.keys())
                            rental_list = list(rental_options.keys())
                            
                            # Find current indices
                            if payment.customer_id:
                                c = db.query(Customer).filter(Customer.id == payment.customer_id).first()
                                if c:
                                    current_customer_key = f"{c.first_name} {c.last_name} ({c.email or c.phone or 'ID: ' + str(c.id)})"
                                    current_customer_index = customer_list.index(current_customer_key) if current_customer_key in customer_list else 0
                                else:
                                    current_customer_index = 0
                            else:
                                current_customer_index = 0
                            
                            if payment.rental_id:
                                current_rental_key = [k for k, v in rental_options.items() if v == payment.rental_id]
                                current_rental_index = rental_list.index(current_rental_key[0]) if current_rental_key and current_rental_key[0] in rental_list else 0
                            else:
                                current_rental_index = 0
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_customer = st.selectbox("Customer", options=customer_list, index=current_customer_index, key=f"edit_customer_{payment.id}")
                            with col2:
                                edit_rental = st.selectbox("Rental", options=rental_list, index=current_rental_index, key=f"edit_rental_{payment.id}")
                            
                            edit_reference = st.text_input("Reference Number", value=payment.reference or "", key=f"edit_ref_{payment.id}")
                            edit_description = st.text_area("Description", value=payment.description or "", key=f"edit_desc_{payment.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if edit_amount <= 0:
                                    st.error("❌ Amount must be greater than $0!")
                                else:
                                    # Update payment
                                    payment.payment_date = edit_payment_date
                                    payment.amount = edit_amount
                                    payment.payment_type = edit_payment_type
                                    payment.payment_method = edit_payment_method
                                    payment.customer_id = customer_options[edit_customer]
                                    payment.rental_id = rental_options[edit_rental]
                                    payment.reference = edit_reference if edit_reference else None
                                    payment.description = edit_description if edit_description else None
                                    
                                    db.commit()
                                    st.success(f"✅ Payment updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_form_{payment.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_form_{payment.id}'] = False
                                st.rerun()
        else:
            st.info("No payment records found.")
    
    with tab2:
        st.subheader("Record New Payment")
        
        customers = db.query(Customer).all()
        rentals = db.query(Rental).all()
        
        customer_options = {"None": None}
        if customers:
            customer_options.update({f"{c.first_name} {c.last_name} ({c.email or c.phone or 'ID: ' + str(c.id)})": c.id for c in customers})
        
        rental_options = {"None": None}
        if rentals:
            for rental in rentals:
                customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
                customer_name = f"{customer.first_name} {customer.last_name}" if customer else "Unknown"
                rental_options[f"Rental #{rental.id} - {customer_name} ({rental.start_date} to {rental.end_date})"] = rental.id
        
        with st.form("record_payment_form"):
            st.write("**Payment Details**")
            col1, col2 = st.columns(2)
            with col1:
                payment_date = st.date_input("Payment Date *", value=date.today(), key="payment_date")
                amount = st.number_input("Amount ($) *", min_value=0.0, value=0.0, step=10.0, key="amount")
            with col2:
                payment_type = st.selectbox("Payment Type *", ["rental", "deposit", "late_fee", "other"], key="payment_type")
                payment_method = st.selectbox("Payment Method *", ["cash", "card", "bank_transfer"], key="payment_method")
            
            st.divider()
            st.write("**Associated Records (Optional)**")
            col1, col2 = st.columns(2)
            with col1:
                selected_customer = st.selectbox("Customer", options=list(customer_options.keys()), key="customer_select")
            with col2:
                selected_rental = st.selectbox("Rental", options=list(rental_options.keys()), key="rental_select")
            
            reference = st.text_input("Reference Number", key="reference")
            description = st.text_area("Description", key="description")
            
            submitted = st.form_submit_button("Record Payment", type="primary", use_container_width=True)
            
            if submitted:
                if amount <= 0:
                    st.error("Amount must be greater than $0!")
                else:
                    new_payment = PaymentRevenue(
                        payment_date=payment_date,
                        amount=amount,
                        payment_type=payment_type,
                        payment_method=payment_method,
                        customer_id=customer_options[selected_customer],
                        rental_id=rental_options[selected_rental],
                        reference=reference if reference else None,
                        description=description if description else None
                    )
                    db.add(new_payment)
                    db.commit()
                    st.success(f"Payment of ${amount:.2f} recorded successfully!")
                    st.rerun()

finally:
    close_db(db)
