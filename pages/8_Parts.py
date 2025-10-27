import streamlit as st
import pandas as pd
from database import get_db, close_db, Part

st.set_page_config(page_title="Parts Inventory", page_icon="🔩", layout="wide")

st.title("🔩 Parts Inventory Management")

db = get_db()

try:
    tab1, tab2 = st.tabs(["View Parts", "Add New Part"])
    
    with tab1:
        st.subheader("Parts Inventory")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search = st.text_input("🔍 Search parts", placeholder="Search by name, number, category...")
        with col2:
            show_low_stock = st.checkbox("Show Low Stock Only", value=False)
        with col3:
            st.write("")
            st.write("")
            refresh = st.button("🔄 Refresh", use_container_width=True)
        
        parts_query = db.query(Part)
        
        if search:
            search_term = f"%{search}%"
            from sqlalchemy import or_
            parts_query = parts_query.filter(
                or_(
                    Part.part_name.ilike(search_term),
                    Part.part_number.ilike(search_term),
                    Part.category.ilike(search_term)
                )
            )
        
        parts = parts_query.order_by(Part.part_name).all()
        
        if show_low_stock:
            parts = [p for p in parts if p.quantity <= p.min_quantity]
        
        if parts:
            st.write(f"Found {len(parts)} part(s)")
            
            low_stock_count = len([p for p in parts if p.quantity <= p.min_quantity])
            if low_stock_count > 0:
                st.warning(f"⚠️ {low_stock_count} part(s) at or below minimum quantity!")
            
            for part in parts:
                stock_status = "🔴" if part.quantity <= part.min_quantity else "🟢"
                
                with st.expander(f"{stock_status} {part.part_name} - Qty: {part.quantity}"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Part Details**")
                        st.write(f"Name: {part.part_name}")
                        st.write(f"Part Number: {part.part_number or 'N/A'}")
                        st.write(f"Category: {part.category or 'N/A'}")
                    
                    with col2:
                        st.write("**Inventory**")
                        st.write(f"Quantity: {part.quantity}")
                        st.write(f"Min Quantity: {part.min_quantity}")
                        if part.quantity <= part.min_quantity:
                            st.write("⚠️ **REORDER NEEDED**")
                        st.write(f"Location: {part.location or 'N/A'}")
                    
                    with col3:
                        st.write("**Supplier Info**")
                        st.write(f"Unit Cost: ${part.unit_cost:.2f}" if part.unit_cost else "Unit Cost: N/A")
                        total_value = part.quantity * part.unit_cost if part.unit_cost else 0
                        st.write(f"Total Value: ${total_value:.2f}")
                        st.write(f"Supplier: {part.supplier or 'N/A'}")
                    
                    if part.notes:
                        st.write("**Notes:**")
                        st.write(part.notes)
                    
                    st.divider()
                    col1, col2, col3 = st.columns([1, 1, 3])
                    with col1:
                        if st.button(f"✏️ Edit", key=f"edit_{part.id}", use_container_width=True):
                            st.session_state[f'show_edit_part_{part.id}'] = True
                            st.rerun()
                    with col2:
                        if st.button(f"🗑️ Delete", key=f"del_{part.id}", use_container_width=True):
                            db.delete(part)
                            db.commit()
                            st.success("Part deleted!")
                            st.rerun()
                    with col3:
                        st.caption(f"Part ID: {part.id} | Created: {part.created_at.strftime('%Y-%m-%d')}")
                    
                    # Show edit form if button was clicked
                    if st.session_state.get(f'show_edit_part_{part.id}', False):
                        st.divider()
                        st.subheader(f"✏️ Edit Part: {part.part_name}")
                        
                        with st.form(key=f"edit_part_form_{part.id}"):
                            st.write("**Part Information**")
                            col1, col2 = st.columns(2)
                            with col1:
                                edit_part_name = st.text_input("Part Name *", value=part.part_name, key=f"edit_name_{part.id}")
                                edit_part_number = st.text_input("Part Number", value=part.part_number or "", key=f"edit_number_{part.id}")
                            with col2:
                                edit_category = st.text_input("Category", value=part.category or "", placeholder="e.g., Engine, Brakes, Electrical", key=f"edit_category_{part.id}")
                                edit_supplier = st.text_input("Supplier", value=part.supplier or "", key=f"edit_supplier_{part.id}")
                            
                            st.divider()
                            st.write("**Inventory Details**")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                edit_quantity = st.number_input("Quantity *", min_value=0, value=part.quantity, key=f"edit_quantity_{part.id}")
                            with col2:
                                edit_min_quantity = st.number_input("Minimum Quantity", min_value=0, value=part.min_quantity, key=f"edit_min_qty_{part.id}")
                            with col3:
                                edit_unit_cost = st.number_input("Unit Cost ($)", min_value=0.0, value=float(part.unit_cost or 0), step=1.0, key=f"edit_cost_{part.id}")
                            
                            edit_location = st.text_input("Storage Location", value=part.location or "", placeholder="e.g., Shelf A3, Bin 12", key=f"edit_location_{part.id}")
                            edit_notes = st.text_area("Notes", value=part.notes or "", key=f"edit_notes_{part.id}")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                save_btn = st.form_submit_button("💾 Save Changes", use_container_width=True, type="primary")
                            with col2:
                                cancel_btn = st.form_submit_button("❌ Cancel", use_container_width=True)
                            
                            if save_btn:
                                if not edit_part_name:
                                    st.error("❌ Part name is required!")
                                else:
                                    # Update part
                                    part.part_name = edit_part_name
                                    part.part_number = edit_part_number if edit_part_number else None
                                    part.category = edit_category if edit_category else None
                                    part.quantity = edit_quantity
                                    part.min_quantity = edit_min_quantity
                                    part.unit_cost = edit_unit_cost if edit_unit_cost > 0 else None
                                    part.supplier = edit_supplier if edit_supplier else None
                                    part.location = edit_location if edit_location else None
                                    part.notes = edit_notes if edit_notes else None
                                    
                                    db.commit()
                                    st.success(f"✅ Part '{edit_part_name}' updated successfully!")
                                    st.balloons()
                                    st.session_state[f'show_edit_part_{part.id}'] = False
                                    st.rerun()
                            
                            if cancel_btn:
                                st.session_state[f'show_edit_part_{part.id}'] = False
                                st.rerun()
        else:
            st.info("No parts found. Add your first part using the 'Add New Part' tab.")
    
    with tab2:
        st.subheader("Add New Part")
        
        with st.form("add_part_form"):
            st.write("**Part Information**")
            col1, col2 = st.columns(2)
            with col1:
                part_name = st.text_input("Part Name *", key="part_name")
                part_number = st.text_input("Part Number", key="part_number")
            with col2:
                category = st.text_input("Category", placeholder="e.g., Engine, Brakes, Electrical", key="category")
                supplier = st.text_input("Supplier", key="supplier")
            
            st.divider()
            st.write("**Inventory Details**")
            col1, col2, col3 = st.columns(3)
            with col1:
                quantity = st.number_input("Quantity *", min_value=0, value=0, key="quantity")
            with col2:
                min_quantity = st.number_input("Minimum Quantity", min_value=0, value=0, key="min_quantity")
            with col3:
                unit_cost = st.number_input("Unit Cost ($)", min_value=0.0, value=0.0, step=1.0, key="unit_cost")
            
            location = st.text_input("Storage Location", placeholder="e.g., Shelf A3, Bin 12", key="location")
            notes = st.text_area("Notes", key="notes")
            
            submitted = st.form_submit_button("Add Part", type="primary", use_container_width=True)
            
            if submitted:
                if not part_name:
                    st.error("Part name is required!")
                else:
                    new_part = Part(
                        part_name=part_name,
                        part_number=part_number if part_number else None,
                        category=category if category else None,
                        quantity=quantity,
                        min_quantity=min_quantity,
                        unit_cost=unit_cost if unit_cost > 0 else None,
                        supplier=supplier if supplier else None,
                        location=location if location else None,
                        notes=notes if notes else None
                    )
                    db.add(new_part)
                    db.commit()
                    st.success(f"Part '{part_name}' added successfully!")
                    st.rerun()

finally:
    close_db(db)
