from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_db
from datetime import datetime

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"

@app.route("/")
def index():
    db = get_db()
    stats = {
        "customers": db.execute("SELECT COUNT(*) FROM customers").fetchone()[0],
        "pets": db.execute("SELECT COUNT(*) FROM pets").fetchone()[0],
        "products": db.execute("SELECT COUNT(*) FROM inventory").fetchone()[0],
        "bills": db.execute("SELECT COUNT(*) FROM bills").fetchone()[0],
    }
    recent_bills = db.execute("""
        SELECT b.id, b.bill_date, b.total, COALESCE(c.name, 'Walk-in') AS customer
        FROM bills b LEFT JOIN customers c ON c.id=b.customer_id
        ORDER BY b.id DESC LIMIT 5
    """).fetchall()
    db.close()
    return render_template("index.html", stats=stats, recent_bills=recent_bills)

@app.route("/customers", methods=["GET", "POST"])
def customers():
    db = get_db()
    if request.method == "POST":
        db.execute("INSERT INTO customers(name, phone, email, address) VALUES(?,?,?,?)",
                   (request.form["name"].strip(), request.form.get("phone","").strip(),
                    request.form.get("email","").strip(), request.form.get("address","").strip()))
        db.commit()
        db.close()
        flash("Customer added successfully.")
        return redirect(url_for("customers"))
    rows = db.execute("SELECT * FROM customers ORDER BY id DESC").fetchall()
    db.close()
    return render_template("customers.html", customers=rows)

@app.route("/pets", methods=["GET", "POST"])
def pets():
    db = get_db()
    if request.method == "POST":
        db.execute("""INSERT INTO pets(name, species, breed, age, price, quantity, status)
                      VALUES(?,?,?,?,?,?,?)""",
                   (request.form["name"].strip(), request.form["species"].strip(),
                    request.form.get("breed","").strip(), request.form.get("age","").strip(),
                    float(request.form.get("price") or 0), int(request.form.get("quantity") or 0),
                    request.form.get("status","Available")))
        db.commit()
        db.close()
        flash("Pet added successfully.")
        return redirect(url_for("pets"))
    rows = db.execute("SELECT * FROM pets ORDER BY id DESC").fetchall()
    db.close()
    return render_template("pets.html", pets=rows)

@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    db = get_db()
    if request.method == "POST":
        db.execute("""INSERT INTO inventory(item_name, category, supplier_id, quantity, unit_price)
                      VALUES(?,?,?,?,?)""",
                   (request.form["item_name"].strip(), request.form.get("category","").strip(),
                    request.form.get("supplier_id") or None, int(request.form.get("quantity") or 0),
                    float(request.form.get("unit_price") or 0)))
        db.commit()
        db.close()
        flash("Inventory item added.")
        return redirect(url_for("inventory"))
    items = db.execute("""SELECT i.*, s.name AS supplier_name FROM inventory i
                          LEFT JOIN suppliers s ON s.id=i.supplier_id ORDER BY i.id DESC""").fetchall()
    suppliers = db.execute("SELECT * FROM suppliers ORDER BY name").fetchall()
    db.close()
    return render_template("inventory.html", items=items, suppliers=suppliers)

@app.route("/services", methods=["GET", "POST"])
def services():
    db = get_db()
    if request.method == "POST":
        db.execute("INSERT INTO services(name, description, price) VALUES(?,?,?)",
                   (request.form["name"].strip(), request.form.get("description","").strip(),
                    float(request.form.get("price") or 0)))
        db.commit()
        db.close()
        flash("Service added.")
        return redirect(url_for("services"))
    rows = db.execute("SELECT * FROM services ORDER BY id DESC").fetchall()
    db.close()
    return render_template("services.html", services=rows)

@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():
    db = get_db()
    if request.method == "POST":
        db.execute("INSERT INTO suppliers(name, phone, email, address) VALUES(?,?,?,?)",
                   (request.form["name"].strip(), request.form.get("phone","").strip(),
                    request.form.get("email","").strip(), request.form.get("address","").strip()))
        db.commit()
        db.close()
        flash("Supplier added.")
        return redirect(url_for("suppliers"))
    rows = db.execute("SELECT * FROM suppliers ORDER BY id DESC").fetchall()
    db.close()
    return render_template("suppliers.html", suppliers=rows)

@app.route("/billing", methods=["GET", "POST"])
def billing():
    db = get_db()
    if request.method == "POST":
        descriptions = request.form.getlist("description[]")
        quantities = request.form.getlist("quantity[]")
        prices = request.form.getlist("unit_price[]")
        line_items, subtotal = [], 0.0
        for description, quantity, price in zip(descriptions, quantities, prices):
            if description.strip():
                qty, unit_price = int(quantity), float(price)
                if qty < 1 or unit_price < 0:
                    db.close()
                    flash("Quantity must be at least 1 and price cannot be negative.")
                    return redirect(url_for("billing"))
                line_total = qty * unit_price
                line_items.append((description.strip(), qty, unit_price, line_total))
                subtotal += line_total
        if not line_items:
            db.close()
            flash("Please add at least one item to the bill.")
            return redirect(url_for("billing"))
        tax = round(subtotal * 0.05, 2)
        total = round(subtotal + tax, 2)
        customer_id = request.form.get("customer_id") or None
        cur = db.execute("INSERT INTO bills(customer_id,bill_date,subtotal,tax,total) VALUES(?,?,?,?,?)",
                         (customer_id, datetime.now().strftime("%d-%m-%Y %H:%M"), subtotal, tax, total))
        bill_id = cur.lastrowid
        db.executemany("""INSERT INTO bill_items(bill_id,description,quantity,unit_price,line_total)
                          VALUES(?,?,?,?,?)""", [(bill_id, *item) for item in line_items])
        db.commit()
        db.close()
        return redirect(url_for("invoice", bill_id=bill_id))
    customers = db.execute("SELECT * FROM customers ORDER BY name").fetchall()
    bills = db.execute("""SELECT b.*, COALESCE(c.name,'Walk-in') AS customer_name
                          FROM bills b LEFT JOIN customers c ON c.id=b.customer_id
                          ORDER BY b.id DESC""").fetchall()
    db.close()
    return render_template("billing.html", customers=customers, bills=bills)

@app.route("/invoice/<int:bill_id>")
def invoice(bill_id):
    db = get_db()
    bill = db.execute("""SELECT b.*, COALESCE(c.name,'Walk-in') AS customer_name,
                         c.phone, c.email, c.address FROM bills b
                         LEFT JOIN customers c ON c.id=b.customer_id WHERE b.id=?""",
                      (bill_id,)).fetchone()
    if bill is None:
        db.close()
        flash("Invoice not found.")
        return redirect(url_for("billing"))
    items = db.execute("SELECT * FROM bill_items WHERE bill_id=?", (bill_id,)).fetchall()
    db.close()
    return render_template("invoice.html", bill=bill, items=items)

@app.post("/delete/<table>/<int:record_id>")
def delete_record(table, record_id):
    allowed = {"customers", "pets", "inventory", "services", "suppliers"}
    if table not in allowed:
        flash("Invalid delete request.")
        return redirect(url_for("index"))
    db = get_db()
    db.execute(f"DELETE FROM {table} WHERE id=?", (record_id,))
    db.commit()
    db.close()
    flash("Record deleted.")
    return redirect(url_for(table))

if __name__ == "__main__":
    from init_db import initialize_database
    initialize_database()
    app.run(debug=True)
