# Pet Store Management System

A full-stack academic project using Python Flask, SQLite, HTML, CSS and JavaScript.

## Modules
- Dashboard
- Customers
- Pets
- Inventory and supplier mapping
- Services
- Suppliers
- Billing with 5% sample tax
- Printable invoices

## Setup (Windows)
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`.

The database file `petstore.db` is created automatically. To initialize it separately:
```bash
python init_db.py
```

## Project structure
```text
pet-store-management/
├── app.py
├── db.py
├── init_db.py
├── schema.sql
├── requirements.txt
├── README.md
├── .gitignore
├── templates/
└── static/
    └── style.css
```

The 5% tax is a sample setting for demonstration. Update the tax calculation in `app.py` to match your requirements. This is an educational starter; add authentication, authorization, stronger validation and backups before production use.
