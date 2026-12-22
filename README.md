# 💸 Personal Expense Tracker

A full-stack web application to track personal expenses, set monthly budgets, and visualise spending — built with **HTML, CSS, JavaScript, Python Flask, and MySQL**.

---

## 🗂 Project Structure

```
expense-tracker/
├── app.py                  # Flask application & API routes
├── schema.sql              # MySQL database schema
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container build
├── docker-compose.yml      # Multi-container setup (Flask + MySQL)
├── .env.example            # Environment variable template
├── .gitignore
├── .github/
│   └── workflows/
│       └── ci-cd.yml       # GitHub Actions CI/CD pipeline
├── static/
│   ├── css/style.css       # Dark-theme responsive UI
│   └── js/
│       ├── main.js         # Shared helpers
│       ├── dashboard.js    # Dashboard charts & stats
│       ├── expenses.js     # Expense CRUD
│       ├── budget.js       # Budget management
│       └── categories.js   # Category management
└── templates/
    ├── base.html           # Layout with sidebar
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── expenses.html
    ├── budget.html
    └── categories.html
```

---

## ✨ Features

| Feature | Details |
|---|---|
| **Authentication** | Register / Login with hashed passwords |
| **Expense CRUD** | Add, edit, delete expenses with category & notes |
| **Dashboard** | Donut chart (by category) + line chart (daily trend) |
| **Budget Planner** | Set per-category monthly budgets with progress bars |
| **Categories** | Create custom categories with colours & icons |
| **Month Navigation** | Browse any past/future month |
| **Responsive UI** | Works on desktop & mobile |

---

## 🚀 Quick Start (Local)

### 1. Clone & setup

```bash
git clone https://github.com/<you>/expense-tracker.git
cd expense-tracker
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
# Edit .env with your MySQL credentials
```

### 3. Create the database

```sql
-- In MySQL:
source schema.sql
```

### 4. Run the app

```bash
python app.py
# Visit http://localhost:5000
```

---

## 🐳 Docker (Recommended)

```bash
docker-compose up --build
# App at http://localhost:5000
# MySQL auto-initialised via schema.sql
```

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3 (custom dark theme), Vanilla JavaScript |
| Charts | Chart.js 4 |
| Icons | Bootstrap Icons |
| Backend | Python 3.11 · Flask 3 |
| Database | MySQL 8 |
| Auth | Werkzeug password hashing · Flask session |
| Container | Docker · Docker Compose |
| CI/CD | GitHub Actions |

---

## 📊 Database Schema

```
users  ──< categories ──< budgets
users  ──< expenses ──> categories
```

---

## 🌐 API Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/api/expenses?month=&year=` | List expenses |
| POST | `/api/expenses` | Add expense |
| PUT | `/api/expenses/<id>` | Update expense |
| DELETE | `/api/expenses/<id>` | Delete expense |
| GET | `/api/summary?month=&year=` | Dashboard summary |
| GET | `/api/categories` | List categories |
| POST | `/api/categories` | Add category |
| DELETE | `/api/categories/<id>` | Delete category |
| GET | `/api/budgets?month=&year=` | List budgets |
| POST | `/api/budgets` | Save/update budget |
| DELETE | `/api/budgets/<id>` | Delete budget |
