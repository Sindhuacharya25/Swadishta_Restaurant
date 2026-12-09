# Swadishta — Full-Stack Restaurant Management & Ordering System

A production-ready full-stack restaurant management platform built with **Django REST Framework**, **PostgreSQL**, **JWT Role-Based Access Control (RBAC)**, **Swagger/OpenAPI (`drf-spectacular`)**, and an interactive **HTML/CSS/JS Web Portal** with a live HTTP request/response inspector.

🔗 **Live Demo:** https://<your-render-url>.onrender.com/  
📘 **Interactive Swagger API Docs:** https://<your-render-url>.onrender.com/api/docs/

---

## Key Engineering Highlights

* **Role-Based Access Control (RBAC) with JWT:** Supports `Customer`, `Staff`, and `Manager` roles using `SimpleJWT` with token blacklisting and endpoint-level permission classes.
* **Atomic Concurrency & Data Integrity:** Uses `@transaction.atomic`, `select_for_update()` row-level locks, and `bulk_create()` to eliminate orphan orders, double-billing race conditions, and duplicate receipt dispatches.
* **Deterministic Order State Machine:** Enforces valid lifecycle transitions (`pending → preparing → ready → delivered / cancelled`) and automated **18% GST** invoice generation.
* **Double-Booking Prevention & Rate Limiting:** Validates dining table capacity and slot conflicts alongside custom DRF throttling (`10 bookings/day`, `50 orders/day`).
* **Automated Integration Testing:** Includes a `pytest-django` test suite verifying RBAC enforcement, transaction rollbacks on unavailable items, state transitions, and tax calculations.
* **Zero-Config Local/Cloud Database Fallback:** Automatically runs on SQLite locally and switches to PostgreSQL in production via `dj-database-url`.

---

## Tech Stack

* **Backend:** Python 3.12, Django 6, Django REST Framework, `SimpleJWT`, `django-filter`, `drf-spectacular`
* **Frontend:** Vanilla HTML5, CSS3, ES6+ JavaScript (embedded web portal + live API inspector)
* **Database:** PostgreSQL (Production on Render), SQLite3 (Local Development)
* **Testing & Deployment:** `pytest`, `pytest-django`, Gunicorn, WhiteNoise, Render

---

## Quick Local Setup

```bash
# 1. Clone the repository
git clone [https://github.com/Sindhuacharya25/Swadishta_Restaurant.git](https://github.com/Sindhuacharya25/Swadishta_Restaurant.git)
cd Swadishta_Restaurant/Swadishta_Restau

# 2. Create & activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1   # Windows PowerShell

# 3. Install dependencies & run migrations
pip install -r requirements.txt
python manage.py migrate

# 4. Seed demo users, menu items, and dining tables
python manage.py seed_demo

# 5. Start the development server
python manage.py runserver