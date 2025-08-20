# 📦 Simple Purchase Management System

A user-friendly purchase management system designed for business owners who don't have accounting knowledge. This system helps you track purchases, manage inventory, and keep track of payments without complex accounting jargon.

## 🎯 What This System Does

### For Business Owners:
- **Record Purchases**: Easily record what you bought, from whom, and for how much
- **Track Inventory**: Automatically update your stock when goods arrive
- **Manage Payments**: Keep track of what you've paid and what you still owe
- **Monitor Suppliers**: See your purchase history with each supplier

### Simple Workflow:
1. **Create Purchase** → Record what you ordered
2. **Receive Goods** → Update inventory when items arrive
3. **Record Payment** → Track what you've paid
4. **Monitor Status** → See what's pending and what's complete

## 🚀 Getting Started

### 1. Setup
```bash
# Run migrations
python manage.py migrate

# Create a superuser (admin)
python manage.py createsuperuser

# Start the server
python manage.py runserver
```

### 2. Add Your Data
1. **Go to Admin Panel** (`/admin/`)
2. **Add Suppliers** - Who you buy from
3. **Add Products** - What you sell (in inventory app)
4. **Start Creating Purchases** - Record your orders

### 3. Use the System
- Visit `/purchases/` to see all your purchases
- Click "New Purchase" to record a new order
- Use the simple forms - no accounting knowledge needed!

## 📋 Key Features

### ✅ Simple Purchase Creation
- Select supplier from dropdown
- Add products with quantities and prices
- Auto-calculates totals
- Optional invoice numbers and notes

### 📦 Easy Goods Receipt
- One-click to receive goods
- Automatically updates inventory
- Prevents double-receiving

### 💰 Simple Payment Tracking
- Record how much you've paid
- See what you still owe
- No complex accounting entries

### 📊 Clear Status Indicators
- **Goods Status**: Received ✅ or Pending ⏳
- **Payment Status**: Paid 💰, Partially Paid 💳, or Unpaid 💸

## 🎨 User Interface

### Modern Design
- Clean, card-based layout
- Color-coded status badges
- Mobile-friendly responsive design
- Intuitive icons and labels

### Easy Navigation
- Clear menu structure
- Breadcrumb navigation
- Quick action buttons
- Helpful error messages

## 🔧 Technical Details

### What's Simplified:
- ❌ No complex accounting journal entries
- ❌ No double-entry bookkeeping
- ❌ No chart of accounts management
- ❌ No complex financial reports

### What's Included:
- ✅ Simple purchase recording
- ✅ Basic inventory tracking
- ✅ Payment status monitoring
- ✅ Supplier management
- ✅ User-friendly admin interface

## 📱 How to Use

### Creating a Purchase:
1. Click "New Purchase"
2. Select your supplier
3. Add products (quantity + price)
4. Enter amount paid (if any)
5. Check "Receive goods now" if items are already here
6. Click "Save Purchase"

### Receiving Goods:
1. Go to purchase details
2. Click "Receive Goods" button
3. Inventory is automatically updated

### Recording Payment:
1. Go to purchase details
2. Update the "Amount Paid" field
3. Click "Update Payment"

## 🛠️ Admin Features

### Supplier Management:
- Add/edit supplier information
- Track contact details
- Monitor balances

### Purchase Overview:
- View all purchases in admin
- Filter by status, date, supplier
- Edit purchase details
- Manage purchase items

## 🎯 Perfect For:
- Small business owners
- Retail stores
- Restaurants
- Service businesses
- Anyone who wants simple purchase tracking

## 🚫 Not For:
- Complex accounting needs
- Multi-company setups
- Advanced financial reporting
- Professional accountants

---

**Remember**: This system is designed to be simple and practical. Focus on what matters for your business - tracking purchases and inventory - without getting lost in accounting complexity!
