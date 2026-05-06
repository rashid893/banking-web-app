# 🏦 NexusBank — Modern Django Banking App

A secure, modern fintech-style banking web application built with pure Django, custom CSS, and vanilla JavaScript.

## ✨ Features
- **Authentication**: Register, Login, Logout with hashed passwords
- **Transaction PIN**: Separate PIN for authorizing withdrawals & transfers
- **Dashboard**: Real-time balance, stats, Chart.js analytics
- **Deposit / Withdraw / Transfer**: Full atomic transaction support
- **Transaction History**: Filterable by type and date range
- **PDF Receipts**: Download per-transaction receipts
- **Dark/Light Mode**: Toggle with localStorage persistence
- **Responsive**: Mobile-friendly sidebar navigation
- **Glassmorphism UI**: Modern dark fintech aesthetic (Syne + DM Sans fonts)

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install django reportlab
```

### 2. Apply migrations
```bash
python manage.py migrate
```

### 3. Create superuser (optional)
```bash
python manage.py createsuperuser
```

### 4. Run the development server
```bash
python manage.py runserver
```

### 5. Open in browser
```
http://127.0.0.1:8000/
```

## 🔑 Demo Account
- **Username**: `demo`
- **Password**: `demo1234`
- **Transaction PIN**: `1234`

## 📁 Project Structure
```
banking_project/
├── banking/
│   ├── migrations/
│   ├── static/
│   │   ├── css/style.css       # Custom dark glassmorphism CSS
│   │   └── js/
│   │       ├── main.js         # Theme, alerts, sidebar, copy, validation
│   │       └── charts.js       # Chart.js dashboard charts
│   ├── templates/banking/
│   │   ├── base.html           # Base with font/CSS/JS imports
│   │   ├── layout.html         # Sidebar + topbar layout
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html      # Stats cards + charts + recent txns
│   │   ├── account.html        # Account details + copy button
│   │   ├── deposit.html
│   │   ├── withdraw.html
│   │   ├── transfer.html       # With live account validation
│   │   ├── transactions.html   # Filterable history table
│   │   └── profile.html        # Profile + PIN management
│   ├── models.py               # User, BankAccount, Transaction, Transfer
│   ├── views.py                # All views with atomic transactions
│   ├── forms.py                # All forms with validation
│   ├── urls.py
│   └── admin.py
└── banking_project/
    ├── settings.py
    └── urls.py
```

## 🔒 Security Features
- CSRF protection on all forms
- Transaction PIN (hashed) required for withdrawals & transfers
- Atomic database transactions for transfers (no partial updates)
- Negative balance prevention
- Live account number validation before transfer
- Django's built-in password hashing (PBKDF2)
- Login required on all banking pages

## 🎨 Design
- **Fonts**: Syne (display) + DM Sans (body)
- **Theme**: Dark glassmorphism with indigo/purple accents
- **Charts**: Chart.js (bar + doughnut)
- **Animations**: CSS keyframes, staggered card entrance
- **Toggle**: Dark/Light mode with localStorage
