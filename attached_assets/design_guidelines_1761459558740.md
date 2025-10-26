# Design Guidelines: Sydney Motorbike Rental Management System

## Design Approach

**Selected Approach:** Design System - Material Design 3
**Rationale:** This is a data-intensive business operations tool requiring efficiency, clarity, and robust form handling. Material Design provides excellent patterns for complex forms, data tables, and dashboard interfaces while maintaining professional aesthetics.

**Key Design Principles:**
1. Information hierarchy through clear typography and spacing
2. Efficiency-first interactions with minimal clicks to complete tasks
3. Visual consistency across all modules for faster learning
4. Clear data presentation with scannable layouts
5. Accessible form design with clear validation states

## Core Design Elements

### Typography System

**Font Family:** Roboto (via Google Fonts CDN)
- Primary: Roboto 400 (Regular), 500 (Medium), 700 (Bold)

**Hierarchy:**
- Page Titles: text-3xl font-bold (30px)
- Section Headers: text-2xl font-semibold (24px)
- Card/Module Titles: text-xl font-medium (20px)
- Body Text: text-base font-normal (16px)
- Labels/Meta: text-sm font-medium (14px)
- Helper Text: text-xs (12px)

### Layout System

**Spacing Primitives:** Consistently use Tailwind units of 2, 4, 6, and 8
- Micro spacing (gaps, padding): p-2, gap-2
- Standard spacing (cards, sections): p-4, p-6, gap-4
- Large spacing (page sections): p-8, py-8, gap-8
- Extra large (page margins): px-6, py-12

**Grid Structure:**
- Container: max-w-7xl mx-auto px-6
- Dashboard grid: grid grid-cols-1 lg:grid-cols-4 gap-6
- Main content area: lg:col-span-3
- Sidebar navigation: lg:col-span-1

## Component Library

### Navigation & Layout

**Top Navigation Bar:**
- Fixed header with business branding
- Main navigation links (Dashboard, Customers, Bikes, Service History, Rentals, Swaps)
- User profile/settings on right
- Height: h-16
- Shadow: shadow-md for depth

**Sidebar Navigation (Desktop):**
- Fixed left sidebar: w-64
- Collapsible on tablet: hidden lg:block
- Navigation items with icons (use Material Icons via CDN)
- Active state with subtle background treatment
- Grouped sections for logical organization

**Mobile Navigation:**
- Hamburger menu triggering full-screen overlay
- Large touch targets (min-h-12)
- Slide-in drawer animation

### Dashboard Components

**Statistics Cards:**
- Grid layout: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6
- Each card: rounded-lg border shadow-sm p-6
- Icon + Label + Large Number format
- Show: Total Bikes, Available Bikes, Active Rentals, Due Services

**Quick Action Buttons:**
- Prominent CTAs: rounded-lg px-6 py-3 text-base font-medium
- Primary actions with solid fills
- Icon + Text combination
- Common actions: "New Customer", "New Rental", "Record Service"

**Recent Activity Table:**
- Responsive table with horizontal scroll on mobile
- Headers: text-sm font-medium uppercase tracking-wider
- Row hover states for better scanning
- Alternating row backgrounds for readability
- Actions column with icon buttons

### Form Components

**Customer Form (Multi-section):**
- Divided into logical sections with clear headers
- Section structure: Personal Details, Contact Information, Bank Details, Passport Information, License Information
- Each section: border rounded-lg p-6 space-y-4

**Input Fields:**
- Label above input: text-sm font-medium mb-2
- Input styling: border rounded-md px-4 py-2.5 w-full
- Focus states with ring treatment
- Helper text below: text-xs mt-1
- Error states with red accents and icon indicators

**File Upload Components:**
- Dropzone areas: border-2 border-dashed rounded-lg p-8
- Upload icon centered with text instructions
- Preview thumbnails after upload: grid grid-cols-3 gap-4
- Individual image controls (view, delete)

**Date Pickers:**
- Native input type="date" with custom styling
- Calendar icon on right side
- Expiry date fields with validation indicators

**Select Dropdowns:**
- Custom styled selects matching input fields
- Chevron icon indicator
- Use for: Bank names, License types, Bike makes/models

### Data Display Components

**Bike Inventory Cards:**
- Grid layout: grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6
- Card structure: Image placeholder top, details below
- Availability badge: rounded-full px-3 py-1 text-xs font-medium
- Key specs in two-column layout within card
- Actions footer with icon buttons

**Service History Timeline:**
- Vertical timeline with connecting line
- Each entry: rounded-lg border p-4 relative
- Date badge on left
- Details in card format
- Expandable sections for detailed parts list
- Search/filter bar at top: by VIN or Rego

**Engine Change History:**
- Table format with sortable columns
- Columns: Date, Old Engine #, New Engine #, Reason, Odometer
- Pagination controls at bottom

### Bike Swap Interface

**Two-Panel Layout:**
- Split screen: grid grid-cols-1 lg:grid-cols-2 gap-8
- Left panel: Bike Return (Rego, Photos, KM reading)
- Right panel: New Bike Issue (Rego, Photos, KM reading)
- Clear visual separation with borders

**Photo Upload Grid:**
- Multi-upload for condition photos
- Grid display: grid grid-cols-2 sm:grid-cols-3 gap-4
- Thumbnail previews with delete option
- Minimum 4 photos required (validation)

### Modal & Overlay Components

**Rental Agreement Modal:**
- Centered modal: max-w-4xl
- Scrollable agreement text area
- Customer details auto-filled at top
- Signature capture area (canvas or typed name)
- Action buttons: "Send Email" and "Cancel"

**Confirmation Dialogs:**
- Centered: max-w-md
- Clear icon indication of action type
- Title + Message + Two action buttons
- Used for delete confirmations, swap confirmations

**Email Preview Modal:**
- Shows formatted email before sending
- To/From/Subject clearly displayed
- Agreement PDF preview embedded
- Edit and Send buttons

### Icons

**Icon Library:** Material Icons (via CDN)
- Navigation icons: Dashboard, People, Motorcycle, Build, SwapHoriz
- Action icons: Add, Edit, Delete, Visibility, CloudUpload
- Status icons: CheckCircle, Error, Warning, Info
- Consistent size: text-xl for buttons, text-2xl for headers

### Responsive Behavior

**Breakpoints:**
- Mobile: Base (< 768px) - Single column, stacked forms
- Tablet: md (768px+) - Two-column grids, sidebar toggles
- Desktop: lg (1024px+) - Multi-column layouts, persistent sidebar

**Mobile Optimizations:**
- Tables convert to card layouts
- Forms stack vertically
- Touch-friendly buttons: min-h-12
- Bottom navigation bar for quick actions
- Collapsible sections in forms

### Data Tables

**Customers/Bikes List View:**
- Full-width responsive table
- Sortable headers with arrow indicators
- Search bar above table: w-full max-w-md
- Filters: inline filter chips or dropdown
- Pagination: 10/25/50 items per page
- Row actions: Edit (icon button), View (icon button), Delete (icon button)
- Bulk actions checkbox column for multi-select operations

**Table Structure:**
- Sticky header on scroll
- Zebra striping for row scanning
- Compact mode toggle option
- Export to CSV button in table header

This design creates a professional, efficient business tool optimized for data entry, retrieval, and management while maintaining visual clarity and ease of use across all device sizes.