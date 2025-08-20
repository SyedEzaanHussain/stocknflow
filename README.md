# EasyBiz Ops - Simple Business Management System

A user-friendly Django-based business management system designed for non-accountants. Manage your inventory, sales, purchases, and vendor relationships with ease.

## 🚀 Features

### 📊 Dashboard
- **Real-time metrics**: Total sales (today/month), inventory value, outstanding payables/receivables
- **Smart alerts**: Low stock warnings, overdue invoices, pending payments
- **Quick actions**: Direct access to add products, customers, suppliers, and create transactions

### 🛒 Sales Management
- Create sales orders with multiple items
- Track customer information and payment status
- Automatic inventory deduction on delivery
- Flexible payment tracking (partial payments supported)

### 📦 Purchase Management
- Record purchases from suppliers
- Track received vs pending orders
- Automatic inventory updates on receipt
- Supplier management with contact details

### 📋 Inventory Management
- Real-time stock tracking
- Low stock alerts
- Complete inventory change history
- Product categorization (raw materials vs finished goods)

### 👥 Vendor Management
- Manage external vendors for production work
- Track raw material distribution to vendors
- Monitor work order progress
- Recipe management for production processes

### 💰 Simple Financial Tracking
- Outstanding payables and receivables
- Payment status tracking
- No complex accounting required

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd easybiz-ops
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main dashboard: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 📁 Project Structure

```
core/
├── accounts/          # Accounting module
├── home/             # Main dashboard
├── inventory/        # Inventory management
├── purchases/        # Purchase management
├── sales/           # Sales management
├── Vendors/         # Vendor management
└── core/            # Django settings
```

## 🎯 Key Applications

### Home Dashboard (`/`)
- Central hub with key metrics and quick actions
- Links to all major modules
- Real-time alerts and reminders

### Sales (`/sales/`)
- Create and manage sales orders
- Customer management
- Delivery tracking
- Payment status

### Purchases (`/purchases/`)
- Purchase order management
- Supplier management
- Receipt tracking
- Payment status

### Inventory (`/inventory/`)
- Stock level monitoring
- Inventory change history
- Low stock alerts
- Product management

### Vendors (`/vendors/`)
- Vendor management
- Work order tracking
- Recipe management
- Material distribution

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
```

### Database
The system uses SQLite by default. For production, consider using PostgreSQL or MySQL.

## 🚀 Deployment

### Production Settings
1. Set `DEBUG=False` in settings
2. Configure a production database
3. Set up static file serving
4. Configure your web server (nginx, Apache)

### Docker (Optional)
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the code comments

## 🔄 Updates

Stay updated with the latest features and bug fixes by regularly pulling from the main branch.

---

**Built with ❤️ using Django**
