# Sydney Motorbike Rental Management System

## Overview

A comprehensive management system for a Sydney-based motorbike rental business. The application tracks customers, motorcycle inventory, service history, active rentals, bike swaps, payments, expenses, parts inventory, registration fees, insurance, and customer inquiries. The system provides both a Python/Streamlit interface and a modern React-based web application for business operations management.

**Recent Updates (October 27, 2025)**:
- ✅ **Full edit functionality added to ALL 11 pages** - Customers, Bikes, Service History, Rentals, Swaps, Payments, Expenses, Parts, Rego Fees, Insurance, and Inquiries all have edit buttons with pre-populated forms
- ✅ **Physical electronic signature on PDF** - Customers draw their signature using touch/mouse on a drawing canvas, signature is saved as image and overlaid onto the PDF template
- ✅ **Signed PDFs visible in Customer details** - All signed rental agreements displayed in Customer page with download buttons for each PDF
- ✅ **Open-ended rentals** - Hire end date is now optional, system supports ongoing rentals without a fixed return date
- ✅ **Agreement customization** - Added ability to edit/customize rental agreement text before sending to customers (stored in rentals.agreement_text column)
- ✅ **Customer sign agreement security** - Sign Agreement page (pages/14_Sign_Agreement.py) only accessible via email link with token, sidebar completely hidden, customers cannot access admin pages
- Enhanced dashboard with customer rental statistics showing current/previous customers, weeks hired, and total amounts
- Editable business settings (name, address, logo) in Settings page
- Fixed email sending configuration to use info@sydneymotorbikes.au (correct domain)
- Improved e-signature workflow with proper rental ID handling
- Added custom email feature to Customers page with attachment support

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Dual Frontend Architecture

The application maintains two separate frontend implementations:

**Python/Streamlit Interface**
- Streamlit-based dashboard and management pages
- Multi-page application structure with individual pages for each business function
- Real-time metrics and visualization using Plotly for charts and graphs
- Database-driven UI with direct SQLAlchemy queries
- Suitable for internal business operations and quick data access

**React Web Application**
- Modern React 18+ with TypeScript for type safety
- Vite as build tool for fast development and optimized production builds
- Wouter for lightweight client-side routing
- Shadcn/ui component library following Material Design 3 principles
- TanStack Query for server state management and caching
- Theme support (light/dark mode) via theme provider
- Responsive design with sidebar navigation pattern

### Backend Architecture

**Database Layer**
- SQLAlchemy ORM for database abstraction and queries
- PostgreSQL as primary database (configurable via DATABASE_URL environment variable)
- Declarative base models for type-safe database operations
- Session management with proper connection handling and cleanup

**Data Models**
- Customer: Complete customer information including personal details, license, passport, and banking
- Bike: Motorcycle inventory with status tracking (available, rented, maintenance, retired)
- Rental: Rental agreements linking customers to bikes with date tracking
- BikeSwap: Records of bike exchanges during active rentals
- ServiceHistory: Maintenance and service records for each bike
- PaymentRevenue: Revenue tracking from rentals, deposits, and fees
- Expense: Business expense categorization and tracking
- Part: Parts inventory with quantity and minimum stock levels
- RegoFee: Registration fee tracking with payment status
- YearlyInsurance: Annual insurance policy management
- Inquiry: Customer inquiry and lead management

**Design Patterns**
- Soft deletion pattern for bikes (is_deleted flag rather than hard deletes)
- Status-based workflow (bikes: available/rented/maintenance, rentals: active/completed/cancelled)
- Timestamp tracking (created_at, updated_at) for audit trails
- Foreign key relationships between related entities

### Database Architecture

**ORM Strategy**
- SQLAlchemy declarative models with explicit column definitions
- Automatic timestamps using datetime.utcnow defaults
- Session factory pattern for database connections
- Environment-based configuration for database URL

**Schema Design Decisions**
- Normalized relational structure with clear entity separation
- Status enums for workflow states
- Date-based tracking for time-sensitive operations (rentals, insurance, registration)
- Flexible text fields for notes and descriptions
- Numeric precision for financial data (Float columns for amounts)

### Application Structure

**Streamlit Pages Organization**
- Main dashboard (app.py) with key metrics and visualizations
- Modular page structure (pages/1_Customers.py through pages/11_Inquiries.py)
- Consistent UI patterns: search, filter, tabs for view/add operations
- Database session management per page with proper cleanup

**Configuration Management**
- Environment variable-based database configuration
- Centralized database module for connection management
- Reusable get_db() and close_db() helper functions

## External Dependencies

### Database
- **PostgreSQL**: Primary relational database (via DATABASE_URL environment variable)
- **SQLAlchemy**: ORM layer for database operations and model definitions

### Python/Streamlit Stack
- **Streamlit**: Web framework for the Python-based dashboard interface
- **Pandas**: Data manipulation and analysis for tabular displays
- **Plotly**: Interactive data visualization (plotly.express and plotly.graph_objects)

### React/TypeScript Stack
- **React 18+**: Frontend framework with hooks and modern patterns
- **TypeScript**: Type safety across the application
- **Vite**: Build tool and development server
- **Wouter**: Lightweight routing library
- **Tanstack Query (React Query)**: Server state management and data fetching
- **Shadcn/ui**: Component library built on Radix UI primitives
- **Tailwind CSS**: Utility-first styling framework
- **Radix UI**: Accessible component primitives
- **React Hook Form**: Form state management
- **Zod**: Schema validation for forms

### Build & Development Tools
- **Drizzle Kit**: Database migration tooling (configured for PostgreSQL)
- **PostCSS**: CSS processing with Tailwind and Autoprefixer
- **ESLint/Prettier**: Code quality and formatting (implied by TypeScript config)

### External Services
- Environment assumes deployment on Replit platform (vite.config.ts includes Replit-specific plugins)
- Google Fonts CDN for Roboto font family
- Authentication appears to be session-based (references to SESSION_SECRET in backup documentation)

### Design System
- **Material Design 3**: Design language and principles
- **Google Fonts**: Roboto font family for consistent typography
- Custom CSS variables for theming support