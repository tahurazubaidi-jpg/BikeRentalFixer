import streamlit as st
import pandas as pd
from datetime import date, timedelta
from database import get_db, close_db, Expense, Bike

st.set_page_config(page_title="Expenses", page_icon="💸", layout="wide")

st.title("💸 Business Expense Tracking")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Expenses", "Record Expense"])
    
    with tab1:
        st.subheader("Expense Records")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            date_filter = st.selectbox("Filter by Period", ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days", "This Year"])
        with col2:
            category_filter = st.selectbox("Category", ["All", "fuel", "maintenance", "insurance", "rent", "utilities", "other"])
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        expenses_query = db.query(Expense)
        
        if date_filter == "Last 7 Days":
            filter_date = date.today() - timedelta(days=7)
            expenses_query = expenses_query.filter(Expense.expense_date >= filter_date)
        elif date_filter == "Last 30 Days":
            filter_date = date.today() - timedelta(days=30)
            expenses_query = expenses_query.filter(Expense.expense_date >= filter_date)
        elif date_filter == "Last 90 Days":
            filter_date = date.today() - timedelta(days=90)
            expenses_query = expenses_query.filter(Expense.expense_date >= filter_date)
        elif date_filter == "This Year":
            filter_date = date(date.today().year, 1, 1)
            expenses_query = expenses_query.filter(Expense.expense_date >= filter_date)
        
        if category_filter != "All":
            expenses_query = expenses_query.filter(Expense.category == category_filter)
        
        expenses = expenses_query.order_by(Expense.expense_date.desc()).all()
        
        if expenses:
            total_expenses = sum(e.amount for e in expenses)
            st.metric("Total Expenses (Filtered)", f"${total_expenses:,.2f}")
            st.write(f"Found {len(expenses)} expense(s)")
            
            for expense in expenses:
                bike = db.query(Bike).filter(Bike.id == expense.bike_id).first() if expense.bike_id else None
                bike_name = f"{bike.make} {bike.model} ({bike.rego})" if bike else "General Business"
                
                with st.expander(f"💸 {expense.expense_date} - ${expense.amount:.2f} - {expense.category} - {bike_name}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Expense Details**")
                        st.write(f"Date: {expense.expense_date}")
                        st.write(f"Amount: ${expense.amount:.2f}")
                        st.write(f"Category: {expense.category}")
                    
                    with col2:
                        st.write("**Vendor Info**")
                        st.write(f"Vendor: {expense.vendor or 'N/A'}")
                        st.write(f"Reference: {expense.reference or 'N/A'}")
                        st.write(f"Related Bike: {bike_name}")
                    
                    if expense.description:
                        st.write("**Description:**")
                        st.write(expense.description)
                    
                    if expense.notes:
                        st.write("**Notes:**")
                        st.write(expense.notes)
                    
                    st.divider()
                    col1, col2, col3 = st.columns([1, 1, 3])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{expense.id}", use_container_width=True):
                            st.session_state[f'show_edit_expense_{expense.id}'] = True
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Delete", key=f"del_{expense.id}", use_container_width=True):
                            db.delete(expense)
                            db.commit()
                            st.success("Expense deleted!")
                            st.rerun()
                    with col3:
                        st.caption(f"Expense ID: {expense.id} | Created: {expense.created_at.strftime('%Y-%m-%d')}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_expense_{expense.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Expense: ${expense.amount:.2f} - {expense.category}")
                        
                        # Get bikes for dropdown
                        edit_bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
                        edit_bike_options = {"None (General Business)": None}
                        if edit_bikes:
                            edit_bike_options.update({f"{b.make} {b.model} ({b.rego})": b.id for b in edit_bikes})
                        
                        # Find current bike selection
                        current_bike_key = "None (General Business)"
                        if expense.bike_id:
                            for key, val in edit_bike_options.items():
                                if val == expense.bike_id:
                                    current_bike_key = key
                                    break
                        
                        with st.form(key=f"edit_expense_form_{expense.id}"):
                            st.write("**Expense Details**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_expense_date = st.date_input("Expense Date *", value=expense.expense_date, key=f"edit_date_{expense.id}")
                                edit_amount = st.number_input("Amount ($) *", min_value=0.0, value=float(expense.amount), step=10.0, key=f"edit_amount_{expense.id}")
                            with col2:
                                categories = ["fuel", "maintenance", "insurance", "rent", "utilities", "other"]
                                cat_index = categories.index(expense.category) if expense.category in categories else 0
                                edit_category = st.selectbox("Category *", categories, index=cat_index, key=f"edit_category_{expense.id}")
                                edit_selected_bike = st.selectbox("Related Bike", options=list(edit_bike_options.keys()), index=list(edit_bike_options.keys()).index(current_bike_key), key=f"edit_bike_{expense.id}")
                            
                            st.divider()
                            st.write("**Vendor Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_vendor = st.text_input("Vendor Name", value=expense.vendor or "", key=f"edit_vendor_{expense.id}")
                            with col2:
                                edit_reference = st.text_input("Reference/Invoice Number", value=expense.reference or "", key=f"edit_reference_{expense.id}")
                            
                            edit_description = st.text_area("Description *", value=expense.description or "", key=f"edit_description_{expense.id}")
                            edit_notes = st.text_area("Additional Notes", value=expense.notes or "", key=f"edit_notes_{expense.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if edit_amount <= 0:
                                    st.error("❌ Amount must be greater than $0!")
                                elif not edit_description:
                                    st.error("❌ Description is required!")
                                else:
                                    # Update expense
                                    expense.expense_date = edit_expense_date
                                    expense.amount = edit_amount
                                    expense.category = edit_category
                                    expense.description = edit_description
                                    expense.vendor = edit_vendor if edit_vendor else None
                                    expense.reference = edit_reference if edit_reference else None
                                    expense.bike_id = edit_bike_options[edit_selected_bike]
                                    expense.notes = edit_notes if edit_notes else None
                                    
                                    db.commit()
                                    st.success(f"✅ Expense of ${edit_amount:.2f} updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_expense_{expense.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_expense_{expense.id}'] = False
                                st.rerun()
        else:
            st.info("No expense records found.")
    
    with tab2:
        st.subheader("Record New Expense")
        
        bikes = db.query(Bike).filter(Bike.is_deleted == False).all()
        bike_options = {"None (General Business)": None}
        if bikes:
            bike_options.update({f"{b.make} {b.model} ({b.rego})": b.id for b in bikes})
        
        with st.form("record_expense_form"):
            st.write("**Expense Details**")
            col1, col2 = st.columns(2)
            with col1:
                expense_date = st.date_input("Expense Date *", value=date.today(), key="expense_date")
                amount = st.number_input("Amount ($) *", min_value=0.0, value=0.0, step=10.0, key="amount")
            with col2:
                category = st.selectbox("Category *", ["fuel", "maintenance", "insurance", "rent", "utilities", "other"], key="category")
                selected_bike = st.selectbox("Related Bike", options=list(bike_options.keys()), key="bike_select")
            
            st.divider()
            st.write("**Vendor Information**")
            col1, col2 = st.columns(2)
            with col1:
                vendor = st.text_input("Vendor Name", key="vendor")
            with col2:
                reference = st.text_input("Reference/Invoice Number", key="reference")
            
            description = st.text_area("Description *", key="description")
            notes = st.text_area("Additional Notes", key="notes")
            
            submitted = st.form_submit_button("Record Expense", type="primary", use_container_width=True)
            
            if submitted:
                if amount <= 0:
                    st.error("Amount must be greater than $0!")
                elif not description:
                    st.error("Description is required!")
                else:
                    new_expense = Expense(
                        expense_date=expense_date,
                        category=category,
                        amount=amount,
                        description=description,
                        vendor=vendor if vendor else None,
                        reference=reference if reference else None,
                        bike_id=bike_options[selected_bike],
                        notes=notes if notes else None
                    )
                    db.add(new_expense)
                    db.commit()
                    st.success(f"Expense of ${amount:.2f} recorded successfully!")
                    st.rerun()

finally:
    close_db(db)
