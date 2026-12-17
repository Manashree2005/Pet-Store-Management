-- Pet Store Management database schema
-- Run init_db.py to create these tables automatically.
CREATE TABLE customers (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
 phone TEXT, email TEXT, address TEXT
);
CREATE TABLE suppliers (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
 phone TEXT, email TEXT, address TEXT
);
CREATE TABLE pets (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
 species TEXT NOT NULL, breed TEXT, age TEXT,
 price REAL NOT NULL DEFAULT 0, quantity INTEGER NOT NULL DEFAULT 0,
 status TEXT NOT NULL DEFAULT 'Available'
);
CREATE TABLE inventory (
 id INTEGER PRIMARY KEY AUTOINCREMENT, item_name TEXT NOT NULL,
 category TEXT, supplier_id INTEGER, quantity INTEGER NOT NULL DEFAULT 0,
 unit_price REAL NOT NULL DEFAULT 0,
 FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
);
CREATE TABLE services (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
 description TEXT, price REAL NOT NULL DEFAULT 0
);
CREATE TABLE bills (
 id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER,
 bill_date TEXT NOT NULL, subtotal REAL NOT NULL, tax REAL NOT NULL,
 total REAL NOT NULL,
 FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE SET NULL
);
CREATE TABLE bill_items (
 id INTEGER PRIMARY KEY AUTOINCREMENT, bill_id INTEGER NOT NULL,
 description TEXT NOT NULL, quantity INTEGER NOT NULL,
 unit_price REAL NOT NULL, line_total REAL NOT NULL,
 FOREIGN KEY(bill_id) REFERENCES bills(id) ON DELETE CASCADE
);
