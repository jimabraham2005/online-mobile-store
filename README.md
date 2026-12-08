# 📱 Online Mobile Store (MobileHub)

A complete, professional-quality e-commerce web application for smartphones, built using **Python Django (MVT architecture)**, **SQLite**, and **Bootstrap 5**.

---

## 🌟 Features Overview

### 🛒 Customer Storefront
1. **User Registration & Authentication**: Secure sign-up with password hashing, customer profile creation, and automated session cart merge upon login.
2. **Homepage**: Hero banner, top categories, featured flagships, special discounts, and store guarantee value propositions.
3. **Product Catalog**:
   - Filter by **Brand** (Apple, Samsung, Google, OnePlus, Xiaomi, Asus, Nothing, etc.)
   - Filter by **Category** (Flagship, Foldable, Gaming, Budget & Mid-Range)
   - Filter by **Price Range** (Min & Max price in ₹)
   - Filter by **Availability** (In-Stock Only toggle)
   - Sort by Newest, Price (Low to High), Price (High to Low), and Model Name.
4. **Live Search**: Instant keyword search across smartphone model names, brands, specifications, and descriptions.
5. **Detailed Product Specifications**: High-resolution image preview, discount pricing tags, live stock status (In Stock, Low Stock, Out of Stock), and full technical specs table:
   - Processor / Chipset
   - RAM & Storage
   - Display technology & Refresh rate
   - Camera system & Megapixels
   - Battery capacity & Charging speeds
   - Operating System & Warranty
6. **Interactive Shopping Cart**:
   - Add items directly from catalog or detail page
   - Increment / Decrement quantity with live warehouse stock bounds checking
   - Subtotal, free express delivery indicator (> $500 threshold), and total calculation
   - Item removal
7. **Secure Checkout**:
   - Pre-populated delivery address and contact information
   - Order review with real-time stock verification inside database atomic transactions (`transaction.atomic`)
8. **Simulated Payment Gateway**:
   - **Cash on Delivery (COD)**: Instant order confirmation
   - **Demo Credit / Debit Card**: Interactive animated card preview with live formatted number, holder name, expiry date, CVV, and approve/decline simulation buttons
   - **Demo UPI / NetBanking**: Simulated dynamic QR code & UPI ID for testing
   - Unique reference IDs generated (e.g. `TXN-XXXXXXXXXXXX`)
9. **Order Tracking & Lifecycle**:
   - Interactive 5-step visual progress tracker (`Order Placed` &rarr; `Confirmed` &rarr; `Processing` &rarr; `Shipped` &rarr; `Delivered`)
   - Order cancellation (if pending) with automated inventory return
   - Print-ready receipt and invoice view
10. **Customer Profile & History**:
    - Update name, phone, email, and default shipping addresses
    - Review complete purchase history with statuses

---

### 🛡️ Administrator Operations Dashboard (`/dashboard/`)
1. **Admin Analytics Dashboard**:
   - Key Performance Indicators (KPIs): Total Sales ($), Total Orders, Catalog Products count, Registered Customers count
   - Recent customer orders table with one-click dispatch action
   - Real-time Low Stock alert monitor (&le; 5 units)
   - Top-selling smartphone models & revenue generated
2. **Product Management**:
   - Searchable, filterable smartphone inventory datatable
   - Add new smartphone with full specs, pricing, initial stock, and image upload
   - Edit existing product details
   - Delete product with safety confirmation modal
3. **Category Management**:
   - Category list with smartphone counts
   - Add, edit, and delete store categories
4. **Inventory & Stock Manager**:
   - Live warehouse stock status (Healthy, Low Stock, Out of Stock)
   - Instant Restock modal (adds units and batch notes)
   - Complete audit trail log (`InventoryLog`) recording stock adjustments, customer orders, and restocks with timestamps
5. **Customer Management**:
   - Customer directory with registered date, order counts, and lifetime spend
   - Search by customer name, email, or username
6. **Order Management & Dispatch**:
   - Filter orders by status (`Pending`, `Confirmed`, `Processing`, `Shipped`, `Delivered`, `Cancelled`)
   - Order detail view with one-click status dropdown updater
   - Internal administrator notes

---

## 🔐 Default Demo Accounts

| Role | Username | Password | Notes |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin123` | Full access to `/dashboard/` & `/admin/` |
| **Customer** | `customer` | `customer123` | Regular customer with sample order history |

---

## 📁 Project Architecture & Structure

```
online_mobile_store/
├── manage.py
├── seed_data.py               # Seed script with realistic smartphones, specs & images
├── db.sqlite3                 # Initial SQLite database
├── store_project/
│   ├── settings.py            # Apps, static, media, and context processors
│   ├── urls.py                # Main routing
│   ├── wsgi.py
│   ├── asgi.py
│   └── tests.py               # Comprehensive automated test suite
├── apps/
│   ├── accounts/              # Customer registration, login, logout, profile
│   ├── products/              # Categories, smartphones, specifications, search & filter
│   ├── cart/                  # Shopping cart, item quantities, stock bounds
│   ├── orders/                # Checkout, order items, status lifecycle & tracking
│   ├── payments/              # Payment simulation (COD, Card, UPI)
│   └── dashboard/             # Custom admin portal, inventory logs & sales analytics
├── templates/
│   ├── base.html              # Master layout with responsive navbar, cart count, footer
│   ├── accounts/              # login.html, register.html, profile.html
│   ├── products/              # home.html, product_list.html, product_detail.html, etc.
│   ├── cart/                  # cart.html
│   ├── orders/                # checkout.html, order_success.html, order_list.html, etc.
│   ├── payments/              # payment_process.html
│   └── dashboard/             # dashboard.html, products.html, inventory.html, etc.
├── static/
│   ├── css/style.css          # Tech-store theme, status trackers, card designs
│   └── js/main.js             # Cart updates, interactive card formatter, print invoice
└── media/                     # Uploaded and generated smartphone images
```

---

## 🚀 How to Run the Application

### 1. Open Terminal and Navigate to Project
```powershell
cd C:\Users\jimab\.gemini\antigravity\scratch\online_mobile_store
```

### 2. Apply Database Migrations (Already executed)
```powershell
python manage.py migrate
```

### 3. Seed Sample Smartphones & Admin Account (Already executed)
```powershell
python seed_data.py
```

### 4. Run Automated Tests
```powershell
python manage.py test store_project
```

### 5. Start the Django Server
```powershell
python manage.py runserver 127.0.0.1:8000
```

Open your web browser and visit:
- **Customer Storefront**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Admin Dashboard**: [http://127.0.0.1:8000/dashboard/](http://127.0.0.1:8000/dashboard/) (Log in with `admin` / `admin123`)
- **Django Built-in Admin**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
