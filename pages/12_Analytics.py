import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
from database import get_db, close_db, Bike, Rental, PaymentRevenue, Expense, ServiceHistory
from sqlalchemy import func, and_, extract

st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")

st.title("📊 Advanced Analytics Dashboard")

db = get_db()

try:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("Business Intelligence & Insights")
    with col2:
        date_range = st.selectbox("Time Period", ["Last 30 Days", "Last 90 Days", "Last 6 Months", "Last Year", "All Time"])
    
    if date_range == "Last 30 Days":
        start_date = date.today() - timedelta(days=30)
    elif date_range == "Last 90 Days":
        start_date = date.today() - timedelta(days=90)
    elif date_range == "Last 6 Months":
        start_date = date.today() - timedelta(days=180)
    elif date_range == "Last Year":
        start_date = date.today() - timedelta(days=365)
    else:
        start_date = date(2020, 1, 1)
    
    st.divider()
    
    tab1, tab2, tab3, tab4 = st.tabs(["Revenue Analysis", "Bike Utilization", "Service Trends", "Financial Overview"])
    
    with tab1:
        st.subheader("Revenue Trends & Analysis")
        
        revenue_data = db.query(
            func.date_trunc('month', PaymentRevenue.payment_date).label('month'),
            func.sum(PaymentRevenue.amount).label('revenue'),
            func.count(PaymentRevenue.id).label('transactions')
        ).filter(
            PaymentRevenue.payment_date >= start_date
        ).group_by('month').order_by('month').all()
        
        if revenue_data:
            df = pd.DataFrame(revenue_data, columns=['Month', 'Revenue', 'Transactions'])
            df['Month'] = pd.to_datetime(df['Month'])
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.line(df, x='Month', y='Revenue', 
                            title='Monthly Revenue Trend',
                            markers=True)
                fig.update_layout(yaxis_title="Revenue ($)", xaxis_title="Month")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(df, x='Month', y='Transactions',
                           title='Monthly Transaction Count',
                           color='Transactions',
                           color_continuous_scale='Blues')
                fig.update_layout(yaxis_title="Number of Transactions", xaxis_title="Month")
                st.plotly_chart(fig, use_container_width=True)
            
            revenue_by_type = db.query(
                PaymentRevenue.payment_type,
                func.sum(PaymentRevenue.amount).label('total')
            ).filter(
                PaymentRevenue.payment_date >= start_date
            ).group_by(PaymentRevenue.payment_type).all()
            
            if revenue_by_type:
                df_type = pd.DataFrame(revenue_by_type, columns=['Payment Type', 'Total Revenue'])
                fig = px.pie(df_type, values='Total Revenue', names='Payment Type',
                           title='Revenue by Payment Type')
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No revenue data available for the selected period")
    
    with tab2:
        st.subheader("Bike Utilization Rates")
        
        total_bikes = db.query(Bike).filter(Bike.is_deleted == False).count()
        available_bikes = db.query(Bike).filter(Bike.status == "available", Bike.is_deleted == False).count()
        rented_bikes = db.query(Bike).filter(Bike.status == "rented", Bike.is_deleted == False).count()
        maintenance_bikes = db.query(Bike).filter(Bike.status == "maintenance", Bike.is_deleted == False).count()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Bikes", total_bikes)
        with col2:
            st.metric("Available", available_bikes, f"{(available_bikes/total_bikes*100):.1f}%" if total_bikes > 0 else "0%")
        with col3:
            st.metric("Rented", rented_bikes, f"{(rented_bikes/total_bikes*100):.1f}%" if total_bikes > 0 else "0%")
        with col4:
            st.metric("Maintenance", maintenance_bikes, f"{(maintenance_bikes/total_bikes*100):.1f}%" if total_bikes > 0 else "0%")
        
        bike_status_data = db.query(
            Bike.status,
            func.count(Bike.id).label('count')
        ).filter(Bike.is_deleted == False).group_by(Bike.status).all()
        
        if bike_status_data:
            df_status = pd.DataFrame(bike_status_data, columns=['Status', 'Count'])
            
            col1, col2 = st.columns(2)
            with col1:
                fig = px.pie(df_status, values='Count', names='Status',
                           title='Current Bike Status Distribution',
                           color_discrete_sequence=px.colors.qualitative.Set2)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                rental_history = db.query(
                    Bike.make,
                    Bike.model,
                    func.count(Rental.id).label('rental_count')
                ).join(Rental, Bike.id == Rental.bike_id).filter(
                    Rental.start_date >= start_date,
                    Bike.is_deleted == False
                ).group_by(Bike.id, Bike.make, Bike.model).order_by(func.count(Rental.id).desc()).limit(10).all()
                
                if rental_history:
                    df_rentals = pd.DataFrame(rental_history, columns=['Make', 'Model', 'Rental Count'])
                    df_rentals['Bike'] = df_rentals['Make'] + ' ' + df_rentals['Model']
                    fig = px.bar(df_rentals, x='Bike', y='Rental Count',
                               title='Top 10 Most Rented Bikes',
                               color='Rental Count',
                               color_continuous_scale='Greens')
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No rental history available")
        
        # Calculate average rental duration in Python instead of SQL due to PostgreSQL compatibility
        rentals_for_avg = db.query(Rental).filter(
            Rental.start_date >= start_date,
            Rental.end_date != None
        ).all()
        
        if rentals_for_avg:
            total_days = sum([(r.end_date - r.start_date).days + 1 for r in rentals_for_avg])
            avg_rental_days = total_days / len(rentals_for_avg)
        else:
            avg_rental_days = None
        
        total_rentals = db.query(Rental).filter(Rental.start_date >= start_date).count()
        active_rentals = db.query(Rental).filter(Rental.status == "active").count()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Rentals (Period)", total_rentals)
        with col2:
            st.metric("Active Rentals", active_rentals)
        with col3:
            st.metric("Avg Rental Duration", f"{avg_rental_days:.1f} days" if avg_rental_days else "N/A")
    
    with tab3:
        st.subheader("Service & Maintenance Trends")
        
        service_by_month = db.query(
            func.date_trunc('month', ServiceHistory.service_date).label('month'),
            func.count(ServiceHistory.id).label('count'),
            func.sum(ServiceHistory.cost).label('total_cost')
        ).filter(
            ServiceHistory.service_date >= start_date
        ).group_by('month').order_by('month').all()
        
        if service_by_month:
            df_service = pd.DataFrame(service_by_month, columns=['Month', 'Service Count', 'Total Cost'])
            df_service['Month'] = pd.to_datetime(df_service['Month'])
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.line(df_service, x='Month', y='Service Count',
                            title='Monthly Service Frequency',
                            markers=True)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(df_service, x='Month', y='Total Cost',
                           title='Monthly Service Costs',
                           color='Total Cost',
                           color_continuous_scale='Reds')
                st.plotly_chart(fig, use_container_width=True)
            
            service_by_type = db.query(
                ServiceHistory.service_type,
                func.count(ServiceHistory.id).label('count')
            ).filter(
                ServiceHistory.service_date >= start_date
            ).group_by(ServiceHistory.service_type).all()
            
            if service_by_type:
                df_type = pd.DataFrame(service_by_type, columns=['Service Type', 'Count'])
                fig = px.pie(df_type, values='Count', names='Service Type',
                           title='Service Distribution by Type')
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No service data available for the selected period")
    
    with tab4:
        st.subheader("Financial Overview")
        
        revenue_vs_expenses = db.query(
            func.date_trunc('month', PaymentRevenue.payment_date).label('month'),
            func.sum(PaymentRevenue.amount).label('revenue')
        ).filter(
            PaymentRevenue.payment_date >= start_date
        ).group_by('month').all()
        
        expense_data = db.query(
            func.date_trunc('month', Expense.expense_date).label('month'),
            func.sum(Expense.amount).label('expenses')
        ).filter(
            Expense.expense_date >= start_date
        ).group_by('month').all()
        
        if revenue_vs_expenses or expense_data:
            df_revenue = pd.DataFrame(revenue_vs_expenses, columns=['Month', 'Revenue']) if revenue_vs_expenses else pd.DataFrame(columns=['Month', 'Revenue'])
            df_expense = pd.DataFrame(expense_data, columns=['Month', 'Expenses']) if expense_data else pd.DataFrame(columns=['Month', 'Expenses'])
            
            if not df_revenue.empty:
                df_revenue['Month'] = pd.to_datetime(df_revenue['Month'])
            if not df_expense.empty:
                df_expense['Month'] = pd.to_datetime(df_expense['Month'])
            
            if not df_revenue.empty and not df_expense.empty:
                df_financial = pd.merge(df_revenue, df_expense, on='Month', how='outer').fillna(0)
            elif not df_revenue.empty:
                df_financial = df_revenue.copy()
                df_financial['Expenses'] = 0
            elif not df_expense.empty:
                df_financial = df_expense.copy()
                df_financial['Revenue'] = 0
            else:
                df_financial = pd.DataFrame(columns=['Month', 'Revenue', 'Expenses'])
            
            if not df_financial.empty:
                df_financial = df_financial.sort_values('Month')
                df_financial['Profit'] = df_financial['Revenue'] - df_financial['Expenses']
                
                fig = go.Figure()
                fig.add_trace(go.Bar(x=df_financial['Month'], y=df_financial['Revenue'], 
                                   name='Revenue', marker_color='#2E86DE'))
                fig.add_trace(go.Bar(x=df_financial['Month'], y=df_financial['Expenses'], 
                                   name='Expenses', marker_color='#EE5A6F'))
                fig.add_trace(go.Scatter(x=df_financial['Month'], y=df_financial['Profit'], 
                                       name='Profit', mode='lines+markers', 
                                       marker_color='#26DE81', line=dict(width=3)))
                fig.update_layout(title='Revenue vs Expenses vs Profit',
                                xaxis_title='Month',
                                yaxis_title='Amount ($)',
                                barmode='group')
                st.plotly_chart(fig, use_container_width=True)
                
                total_revenue = df_financial['Revenue'].sum()
                total_expenses = df_financial['Expenses'].sum()
                total_profit = total_revenue - total_expenses
                profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Revenue", f"${total_revenue:,.2f}")
                with col2:
                    st.metric("Total Expenses", f"${total_expenses:,.2f}")
                with col3:
                    st.metric("Net Profit", f"${total_profit:,.2f}", 
                            delta=f"{profit_margin:.1f}% margin")
                with col4:
                    roi = (total_profit / total_expenses * 100) if total_expenses > 0 else 0
                    st.metric("ROI", f"{roi:.1f}%")
            else:
                st.info("No financial data available")
        else:
            st.info("No financial data available for the selected period")
        
        expense_by_category = db.query(
            Expense.category,
            func.sum(Expense.amount).label('total')
        ).filter(
            Expense.expense_date >= start_date
        ).group_by(Expense.category).all()
        
        if expense_by_category:
            df_cat = pd.DataFrame(expense_by_category, columns=['Category', 'Total'])
            fig = px.pie(df_cat, values='Total', names='Category',
                       title='Expenses by Category')
            st.plotly_chart(fig, use_container_width=True)

finally:
    close_db(db)
