import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, DateTime, Text, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100))
    last_name = Column(String(100))
    email = Column(String(255))
    phone = Column(String(50))
    address = Column(String(255))
    city = Column(String(100))
    state = Column(String(50))
    postcode = Column(String(20))
    country = Column(String(100))
    date_of_birth = Column(Date)
    
    # License information
    license_number = Column(String(100))
    license_type = Column(String(50))
    license_state = Column(String(50))
    license_expiry = Column(Date)
    
    # Passport information
    passport_number = Column(String(100))
    passport_country = Column(String(100))
    passport_expiry = Column(Date)
    
    # Bank details
    bank_name = Column(String(100))
    account_name = Column(String(255))
    bsb = Column(String(20))
    account_number = Column(String(50))
    
    # Document file paths
    license_file = Column(String(500))
    passport_file = Column(String(500))
    bank_details_file = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Bike(Base):
    __tablename__ = "bikes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    make = Column(String(100))
    model = Column(String(100))
    year = Column(Integer)
    color = Column(String(50))
    rego = Column(String(50), unique=True, index=True)
    vin = Column(String(100), unique=True)
    engine_number = Column(String(100))
    odometer = Column(Integer)
    status = Column(String(50), default="available")  # available, rented, maintenance, retired
    vehicle_type = Column(String(50), default="motorcycle")  # motorcycle, car
    daily_rate = Column(Float)
    weekly_rate = Column(Float)
    monthly_rate = Column(Float)
    purchase_date = Column(Date)
    purchase_price = Column(Float)
    notes = Column(Text)
    is_deleted = Column(Boolean, default=False)
    
    # Condition photo files
    photo_front = Column(String(500))
    photo_back = Column(String(500))
    photo_left = Column(String(500))
    photo_right = Column(String(500))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Rental(Base):
    __tablename__ = "rentals"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer)
    bike_id = Column(Integer)
    start_date = Column(Date)
    end_date = Column(Date, nullable=True)  # Made optional - hire end date not required
    actual_return_date = Column(Date, nullable=True)
    daily_rate = Column(Float)
    total_amount = Column(Float)
    deposit_amount = Column(Float)
    deposit_paid = Column(Boolean, default=False)
    rental_paid = Column(Boolean, default=False)
    status = Column(String(50), default="active")  # active, completed, cancelled
    odometer_start = Column(Integer)
    odometer_end = Column(Integer, nullable=True)
    notes = Column(Text)
    
    # E-signature fields
    agreement_sent = Column(Boolean, default=False)
    agreement_signed = Column(Boolean, default=False)
    signed_agreement_file = Column(String(500), nullable=True)
    agreement_signed_date = Column(DateTime, nullable=True)
    agreement_text = Column(Text, nullable=True)  # Custom agreement text for this rental
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class BikeSwap(Base):
    __tablename__ = "bike_swaps"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rental_id = Column(Integer)
    customer_id = Column(Integer)
    old_bike_id = Column(Integer)
    new_bike_id = Column(Integer)
    swap_date = Column(Date)
    old_bike_odometer = Column(Integer)
    new_bike_odometer = Column(Integer)
    reason = Column(Text)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class ServiceHistory(Base):
    __tablename__ = "service_history"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bike_id = Column(Integer)
    service_date = Column(Date)
    service_type = Column(String(100))  # routine, repair, inspection
    description = Column(Text)
    odometer_reading = Column(Integer)
    cost = Column(Float)
    mechanic_name = Column(String(100))
    next_service_due = Column(Date, nullable=True)
    next_service_km = Column(Integer, nullable=True)
    parts_replaced = Column(Text)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class PaymentRevenue(Base):
    __tablename__ = "payments_revenue"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rental_id = Column(Integer, nullable=True)
    customer_id = Column(Integer, nullable=True)
    payment_date = Column(Date)
    amount = Column(Float)
    payment_type = Column(String(50))  # rental, deposit, late_fee, other
    payment_method = Column(String(50))  # cash, card, bank_transfer
    description = Column(Text)
    reference = Column(String(100))
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Expense(Base):
    __tablename__ = "expenses"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    expense_date = Column(Date)
    category = Column(String(100))  # fuel, maintenance, insurance, rent, utilities, other
    amount = Column(Float)
    description = Column(Text)
    vendor = Column(String(100))
    reference = Column(String(100))
    bike_id = Column(Integer, nullable=True)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Part(Base):
    __tablename__ = "parts"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    part_name = Column(String(255))
    part_number = Column(String(100))
    category = Column(String(100))
    quantity = Column(Integer, default=0)
    min_quantity = Column(Integer, default=0)
    unit_cost = Column(Float)
    supplier = Column(String(100))
    location = Column(String(100))
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RegoFee(Base):
    __tablename__ = "rego_fees"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bike_id = Column(Integer)
    rego_number = Column(String(50))
    renewal_date = Column(Date)
    expiry_date = Column(Date)
    cost = Column(Float)
    payment_status = Column(String(50), default="pending")  # pending, paid
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class YearlyInsurance(Base):
    __tablename__ = "yearly_insurance"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    bike_id = Column(Integer)
    insurance_company = Column(String(100))
    policy_number = Column(String(100))
    start_date = Column(Date)
    end_date = Column(Date)
    premium_amount = Column(Float)
    coverage_type = Column(String(100))
    payment_status = Column(String(50), default="pending")  # pending, paid
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Inquiry(Base):
    __tablename__ = "inquiries"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    inquiry_date = Column(Date, default=datetime.utcnow)
    inquiry_type = Column(String(100))  # rental, purchase, service, other
    message = Column(Text)
    status = Column(String(50), default="new")  # new, contacted, converted, closed
    follow_up_date = Column(Date, nullable=True)
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SigningToken(Base):
    __tablename__ = "signing_tokens"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rental_id = Column(Integer, index=True, nullable=False)
    token = Column(String(255), unique=True, index=True, nullable=False)
    used = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    used_at = Column(DateTime, nullable=True)


def init_db():
    """Initialize database - create all tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass


def close_db(db):
    """Close database session"""
    db.close()
