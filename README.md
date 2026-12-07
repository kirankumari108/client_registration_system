# Client Registration system(Django + SQLite)

A modern, responsive client registration system with Dashboard, Register Client, Client Directory, Search, and Reports (CSV + PDF). Includes light/dark theme toggle and Django admin.

## Quick start code

```bash
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/

- Admin panel: http://127.0.0.1:8000/admin/
- Login required for app pages (uses Django auth).

## Features
- Dashboard: totals, recent registrations, 12-month growth chart, summary cards
- Register Client: validated form, success/error messages
- Client Directory: paginated table, view/edit/delete
- Search Client: by name, email, phone, or client ID
- Client Report: filter by date/status, export CSV and PDF
- Django Admin: full CRUD, search and filters
- Light/Dark theme toggle (persisted in localStorage)
- Bootstrap 5 + Chart.js
