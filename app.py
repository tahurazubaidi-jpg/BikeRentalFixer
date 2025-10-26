import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
from database import get_db, close_db, Customer, Bike, Rental, PaymentRevenue, Expense, ServiceHistory
from sqlalchemy import func, and_

st.set_page_config(
    page_title="Sydney Motorbike Rentals",
    page_icon="🏍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Dashboard Header with Logo
col_logo, col_title = st.columns([1, 4])
with col_logo:
    try:
        st.image("attached_assets/logo_1761496328829.jpeg", width=120)
    except:
        st.write("🏍️")
with col_title:
    st.title("Sydney Motorbikes")
    st.caption("Professional Bike Rental Management System | ABN: 79 580 956 804")

st.divider()

db = get_db()

try:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_bikes = db.query(Bike).filter(Bike.is_deleted == False).count()
        st.metric("Total Bikes", total_bikes, help="Total number of bikes in inventory")
    
    with col2:
        available_bikes = db.query(Bike).filter(
            and_(Bike.status == "available", Bike.is_deleted == False)
        ).count()
        st.metric("Available Bikes", available_bikes, help="Bikes ready for rental")
    
    with col3:
        active_rentals = db.query(Rental).filter(Rental.status == "active").count()
        st.metric("Active Rentals", active_rentals, help="Currently active rentals")
    
    with col4:
        thirty_days_ago = date.today() - timedelta(days=30)
        revenue_30d = db.query(func.sum(PaymentRevenue.amount)).filter(
            PaymentRevenue.payment_date >= thirty_days_ago
        ).scalar() or 0.0
        st.metric("Revenue (30 days)", f"${revenue_30d:,.2f}", help="Total revenue in last 30 days")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Bike Status Distribution")
        bike_status = db.query(
            Bike.status, func.count(Bike.id)
        ).filter(Bike.is_deleted == False).group_by(Bike.status).all()
        
        if bike_status:
            status_df = pd.DataFrame(bike_status, columns=["Status", "Count"])
            fig = px.pie(status_df, values="Count", names="Status", 
                        color_discrete_sequence=px.colors.qualitative.Set3)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No bike data available yet")
    
    with col2:
        st.subheader("Revenue vs Expenses (Last 6 Months)")
        six_months_ago = date.today() - timedelta(days=180)
        
        revenue_data = db.query(
            func.date_trunc('month', PaymentRevenue.payment_date).label('month'),
            func.sum(PaymentRevenue.amount).label('amount')
        ).filter(
            PaymentRevenue.payment_date >= six_months_ago
        ).group_by('month').all()
        
        expense_data = db.query(
            func.date_trunc('month', Expense.expense_date).label('month'),
            func.sum(Expense.amount).label('amount')
        ).filter(
            Expense.expense_date >= six_months_ago
        ).group_by('month').all()
        
        if revenue_data or expense_data:
            revenue_df = pd.DataFrame(revenue_data, columns=["Month", "Revenue"]) if revenue_data else pd.DataFrame(columns=["Month", "Revenue"])
            expense_df = pd.DataFrame(expense_data, columns=["Month", "Expenses"]) if expense_data else pd.DataFrame(columns=["Month", "Expenses"])
            
            if not revenue_df.empty:
                revenue_df["Month"] = pd.to_datetime(revenue_df["Month"])
            if not expense_df.empty:
                expense_df["Month"] = pd.to_datetime(expense_df["Month"])
            
            if not revenue_df.empty and not expense_df.empty:
                merged_df = pd.merge(revenue_df, expense_df, on="Month", how="outer").fillna(0)
            elif not revenue_df.empty:
                merged_df = revenue_df.copy()
                merged_df["Expenses"] = 0
            elif not expense_df.empty:
                merged_df = expense_df.copy()
                merged_df["Revenue"] = 0
            else:
                merged_df = pd.DataFrame(columns=["Month", "Revenue", "Expenses"])
            
            if not merged_df.empty:
                merged_df = merged_df.sort_values("Month")
                fig = go.Figure()
                fig.add_trace(go.Bar(x=merged_df["Month"], y=merged_df["Revenue"], name="Revenue", marker_color="#2E86DE"))
                fig.add_trace(go.Bar(x=merged_df["Month"], y=merged_df["Expenses"], name="Expenses", marker_color="#EE5A6F"))
                fig.update_layout(barmode='group', xaxis_title="Month", yaxis_title="Amount ($)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No financial data available yet")
        else:
            st.info("No financial data available yet")
    
    st.divider()
    
    st.subheader("Recent Activity")
    
    tab1, tab2, tab3 = st.tabs(["Active Rentals", "Service Due Soon", "Recent Payments"])
    
    with tab1:
        active_rentals_list = db.query(Rental).filter(Rental.status == "active").order_by(Rental.end_date).limit(10).all()
        if active_rentals_list:
            rental_data = []
            for rental in active_rentals_list:
                customer = db.query(Customer).filter(Customer.id == rental.customer_id).first()
                bike = db.query(Bike).filter(Bike.id == rental.bike_id).first()
                rental_data.append({
                    "Customer": f"{customer.first_name} {customer.last_name}" if customer else "N/A",
                    "Bike": f"{bike.make} {bike.model} ({bike.rego})" if bike else "N/A",
                    "Start Date": rental.start_date,
                    "End Date": rental.end_date,
                    "Daily Rate": f"${rental.daily_rate:.2f}",
                    "Total": f"${rental.total_amount:.2f}"
                })
            st.dataframe(pd.DataFrame(rental_data), use_container_width=True, hide_index=True)
        else:
            st.info("No active rentals")
    
    with tab2:
        thirty_days_from_now = date.today() + timedelta(days=30)
        service_due = db.query(ServiceHistory).filter(
            and_(
                ServiceHistory.next_service_due != None,
                ServiceHistory.next_service_due <= thirty_days_from_now,
                ServiceHistory.next_service_due >= date.today()
            )
        ).order_by(ServiceHistory.next_service_due).limit(10).all()
        
        if service_due:
            service_data = []
            for service in service_due:
                bike = db.query(Bike).filter(Bike.id == service.bike_id).first()
                service_data.append({
                    "Bike": f"{bike.make} {bike.model} ({bike.rego})" if bike else "N/A",
                    "Last Service": service.service_date,
                    "Next Service Due": service.next_service_due,
                    "Service Type": service.service_type,
                    "Current Odometer": f"{bike.odometer} km" if bike else "N/A"
                })
            st.dataframe(pd.DataFrame(service_data), use_container_width=True, hide_index=True)
        else:
            st.info("No services due in the next 30 days")
    
    with tab3:
        recent_payments = db.query(PaymentRevenue).order_by(PaymentRevenue.payment_date.desc()).limit(10).all()
        if recent_payments:
            payment_data = []
            for payment in recent_payments:
                customer = db.query(Customer).filter(Customer.id == payment.customer_id).first()
                payment_data.append({
                    "Date": payment.payment_date,
                    "Customer": f"{customer.first_name} {customer.last_name}" if customer else "N/A",
                    "Amount": f"${payment.amount:.2f}",
                    "Type": payment.payment_type,
                    "Method": payment.payment_method,
                    "Description": payment.description or ""
                })
            st.dataframe(pd.DataFrame(payment_data), use_container_width=True, hide_index=True)
        else:
            st.info("No payment records yet")

finally:
    close_db(db)

st.divider()
st.caption("Sydney Motorbike Rentals Management System © 2025")
