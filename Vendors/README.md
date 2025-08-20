# 🏭 Vendor Management System

A comprehensive system for managing vendors, tracking raw materials given to them, and receiving finished products back. Perfect for businesses that outsource manufacturing or processing work.

## 🎯 Purpose

This system helps you:
- **Track raw materials** given to vendors for processing
- **Monitor work progress** from materials given to products received
- **Manage vendor relationships** with contact info and specializations
- **Update inventory automatically** when materials are given or products received
- **Calculate costs** for materials, labor, and finished products

## 🔄 Standard Workflow

### 1. **Vendor Management**
- Add vendors with contact information and specializations
- Track vendor performance and work history
- Manage active/inactive vendor status

### 2. **Create Work Order**
- Select vendor and describe the work to be done
- Specify raw materials to give to vendor
- Define expected finished products to receive
- Set work cost and expected completion date

### 3. **Give Materials to Vendor**
- System automatically deducts materials from inventory
- Creates stock transactions for tracking
- Updates work order status to "Materials Given"

### 4. **Receive Finished Products**
- System automatically adds products to inventory
- Creates stock transactions for tracking
- Updates work order status to "Items Received"

## 🚀 Key Features

### **Vendor Management**
- ✅ Add/edit vendor information
- ✅ Track vendor specializations (window making, welding, etc.)
- ✅ View vendor work history and statistics
- ✅ Search and filter vendors

### **Work Order Management**
- ✅ Create detailed work orders
- ✅ Specify materials given and products expected
- ✅ Track work order status (Given → In Progress → Completed → Received)
- ✅ Automatic inventory updates
- ✅ Cost tracking and calculations

### **Inventory Integration**
- ✅ Automatic stock deduction when materials given
- ✅ Automatic stock addition when products received
- ✅ Stock transaction history for audit trail
- ✅ Stock availability checking

### **User-Friendly Interface**
- ✅ Simple, intuitive forms
- ✅ Clear status indicators
- ✅ Search and pagination
- ✅ Mobile-responsive design

## 📋 How to Use

### **Adding a Vendor**
1. Go to **Vendors** → **New Vendor**
2. Fill in vendor details (name, contact, specialization)
3. Save vendor information

### **Creating a Work Order**
1. Go to **Work Orders** → **New Work Order**
2. Select vendor and describe the work
3. Add raw materials to give to vendor
4. Specify finished products to receive
5. Set work cost and completion date
6. Create work order

### **Giving Materials to Vendor**
1. Go to work order details
2. Click **"Give Materials to Vendor"**
3. System automatically updates inventory
4. Work order status changes to "Materials Given"

### **Receiving Products from Vendor**
1. Go to work order details
2. Click **"Receive Products from Vendor"**
3. System automatically updates inventory
4. Work order status changes to "Items Received"

## 🏗️ Technical Details

### **Models**
- **Vendor**: Vendor information and contact details
- **VendorWork**: Work orders with status tracking
- **VendorWorkItem**: Materials given or products received
- **Recipe**: Production recipes (optional)
- **RecipeIngredient**: Recipe ingredients (optional)

### **Key Methods**
- `VendorWork.give_materials()`: Deducts materials from inventory
- `VendorWork.receive_products()`: Adds products to inventory
- Automatic stock transaction creation
- Status management and validation

### **Status Flow**
1. **Given**: Work order created, materials specified
2. **In Progress**: Materials given to vendor
3. **Completed**: Work finished by vendor
4. **Received**: Products received back

## 💡 Business Scenarios

### **Window Manufacturing**
- Give aluminum frames and glass to vendor
- Receive finished windows back
- Track material costs vs. finished product value

### **Metal Fabrication**
- Give raw steel to welding vendor
- Receive fabricated parts back
- Monitor work progress and costs

### **Textile Processing**
- Give raw fabric to dyeing vendor
- Receive dyed fabric back
- Track processing costs and quality

## 🔧 Setup Requirements

1. **Dependencies**: Requires `inventory` app for product management
2. **Database**: Run migrations to create vendor tables
3. **URLs**: Vendor URLs are included in main project
4. **Admin**: Vendor models are registered in Django admin

## 📊 Benefits

- **Inventory Accuracy**: Automatic stock updates prevent errors
- **Cost Tracking**: Monitor material costs vs. finished product value
- **Vendor Management**: Centralized vendor information and history
- **Audit Trail**: Complete transaction history for compliance
- **User-Friendly**: Simple interface for non-technical users

## 🎯 Perfect For

- Manufacturing businesses
- Construction companies
- Textile processors
- Metal fabricators
- Any business that outsources processing work

This system provides a complete solution for managing vendor relationships and tracking the flow of materials and finished products in your business operations.
