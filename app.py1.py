import os
import sqlite3

from flask import Flask, request, redirect, session, render_template_string
from markupsafe import escape

app = Flask(__name__)
app.secret_key = os.environ.get("TCMS_SECRET", "transport_company_secret")

BASE = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE, "transport.db")


def db():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    return con


def setup():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS vehicles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number TEXT, model TEXT
    );
    CREATE TABLE IF NOT EXISTS drivers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, phone TEXT
    );
    CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, phone TEXT
    );
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT, pickup TEXT, destination TEXT
    );
    """)
    con.commit()
    con.close()


setup()   # tables are created when the app starts (also under gunicorn on Render)

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>Transport Management System</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#eef2f7;margin:0}
header{background:#174a78;color:white;padding:18px;text-align:center}
nav{background:#222;padding:12px;text-align:center}
nav a{color:white;margin:8px;text-decoration:none}
.container{background:white;padding:20px;margin:20px auto;
max-width:750px;border-radius:10px}
input,button{padding:11px;margin:6px;width:90%;box-sizing:border-box}
button{background:#174a78;color:white;border:0;border-radius:5px}
li{padding:8px;border-bottom:1px solid #ddd}
</style>
</head>
<body>
<header><h2>Transport Company Management System</h2></header>

{% if session.get('user') %}
<nav>
<a href="/dashboard">Dashboard</a>
<a href="/vehicles">Vehicles</a>
<a href="/drivers">Drivers</a>
<a href="/customers">Customers</a>
<a href="/bookings">Bookings</a>
<a href="/logout">Logout</a>
</nav>
{% endif %}

<div class="container">
{{ content|safe }}
</div>
</body>
</html>
"""


def page(content):
    return render_template_string(PAGE, content=content)


def login_form():
    return """
    <h2>Admin Login</h2>
    <form method="post">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button type="submit">Login</button>
    </form>
    """


def check_login():
    return session.get("user") is not None


@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect("/dashboard")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == os.environ.get("ADMIN_PASSWORD", "admin123"):
            session["user"] = username
            return redirect("/dashboard")
        return page("<h3>Invalid Username or Password</h3>" + login_form())

    return page(login_form())


@app.route("/dashboard")
def dashboard():
    if not check_login():
        return redirect("/")
    con = db()
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("vehicles", "drivers", "customers", "bookings")}
    con.close()
    return page(f"""
    <h2>Dashboard</h2>
    <h3>Welcome to Transport Management System</h3>
    <p>Vehicles: {counts['vehicles']} | Drivers: {counts['drivers']} |
    Customers: {counts['customers']} | Bookings: {counts['bookings']}</p>
    """)


def list_page(title, table, fields, labels, row_fmt):
    """Shared code for the 4 simple add-and-list pages."""
    if not check_login():
        return redirect("/")
    con = db()
    if request.method == "POST":
        values = [request.form[f].strip() for f in fields]
        if all(values):
            con.execute(f"INSERT INTO {table}({','.join(fields)}) VALUES({','.join('?' * len(fields))})", values)
            con.commit()
    data = con.execute(f"SELECT * FROM {table} ORDER BY id DESC").fetchall()
    con.close()
    html = f"<h2>{title} Management</h2><form method='post'>"
    for f, lab in zip(fields, labels):
        html += f"<input name='{f}' placeholder='{lab}' required>"
    html += f"<button>Add {title}</button></form><h3>{title} List</h3><ul>"
    for r in data:
        html += "<li>" + row_fmt(r) + "</li>"      # every value is escaped (prevents script injection)
    return page(html + "</ul>")


@app.route("/vehicles", methods=["GET", "POST"])
def vehicles():
    return list_page("Vehicle", "vehicles", ["number", "model"], ["Vehicle Number", "Vehicle Model"],
                     lambda r: f"{escape(r['number'])} - {escape(r['model'])}")


@app.route("/drivers", methods=["GET", "POST"])
def drivers():
    return list_page("Driver", "drivers", ["name", "phone"], ["Driver Name", "Phone Number"],
                     lambda r: f"{escape(r['name'])} - {escape(r['phone'])}")


@app.route("/customers", methods=["GET", "POST"])
def customers():
    return list_page("Customer", "customers", ["name", "phone"], ["Customer Name", "Phone Number"],
                     lambda r: f"{escape(r['name'])} - {escape(r['phone'])}")


@app.route("/bookings", methods=["GET", "POST"])
def bookings():
    return list_page("Booking", "bookings", ["customer", "pickup", "destination"],
                     ["Customer Name", "Pickup Location", "Destination"],
                     lambda r: f"{escape(r['customer'])} : {escape(r['pickup'])} to {escape(r['destination'])}")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
