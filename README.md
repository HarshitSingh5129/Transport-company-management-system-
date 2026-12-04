# Transport-company-management-system-

from flask import Flask, request, redirect, session, render_template_string
import sqlite3

app = Flask(__name__)
app.secret_key = "transport_company_secret"

def db():
    con = sqlite3.connect("transport.db")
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
<a href="/">Dashboard</a>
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

@app.route("/", methods=["GET", "POST"])
def login():
    if session.get("user"):
        return redirect("/dashboard")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect("/dashboard")

        return page("<h3>Invalid Username or Password</h3>" + login_form())

    return page(login_form())

def login_form():
    return """
    <h2>Admin Login</h2>
    <form method="post">
    <input name="username" placeholder="Username" required>
    <input name="password" type="password" placeholder="Password" required>
    <button type="submit">Login</button>
    </form>
    <p>Username: admin</p>
    <p>Password: admin123</p>
    """

def check_login():
    return session.get("user") is not None

@app.route("/dashboard")
def dashboard():
    if not check_login():
        return redirect("/")
    return page("""
    <h2>Dashboard</h2>
    <h3>Welcome to Transport Management System</h3>
    <p>Manage your transport business from one place.</p>
    <p>Vehicles | Drivers | Customers | Bookings</p>
    """)

@app.route("/vehicles", methods=["GET", "POST"])
def vehicles():
    if not check_login():
        return redirect("/")

    con = db()
    if request.method == "POST":
        con.execute("INSERT INTO vehicles(number,model) VALUES(?,?)",
        (request.form["number"], request.form["model"]))
        con.commit()

    data = con.execute("SELECT * FROM vehicles").fetchall()
    con.close()

    html = """
    <h2>Vehicle Management</h2>
    <form method="post">
    <input name="number" placeholder="Vehicle Number" required>
    <input name="model" placeholder="Vehicle Model" required>
    <button>Add Vehicle</button>
    </form><h3>Vehicle List</h3><ul>
    """
    for v in data:
        html += f"<li>{v['number']} - {v['model']}</li>"
    html += "</ul>"
    return page(html)

@app.route("/drivers", methods=["GET", "POST"])
def drivers():
    if not check_login():
        return redirect("/")

    con = db()
    if request.method == "POST":
        con.execute("INSERT INTO drivers(name,phone) VALUES(?,?)",
        (request.form["name"], request.form["phone"]))
        con.commit()

    data = con.execute("SELECT * FROM drivers").fetchall()
    con.close()

    html = """
    <h2>Driver Management</h2>
    <form method="post">
    <input name="name" placeholder="Driver Name" required>
    <input name="phone" placeholder="Phone Number" required>
    <button>Add Driver</button>
    </form><h3>Driver List</h3><ul>
    """
    for d in data:
        html += f"<li>{d['name']} - {d['phone']}</li>"
    html += "</ul>"
    return page(html)

@app.route("/customers", methods=["GET", "POST"])
def customers():
    if not check_login():
        return redirect("/")

    con = db()
    if request.method == "POST":
        con.execute("INSERT INTO customers(name,phone) VALUES(?,?)",
        (request.form["name"], request.form["phone"]))
        con.commit()

    data = con.execute("SELECT * FROM customers").fetchall()
    con.close()

    html = """
    <h2>Customer Management</h2>
    <form method="post">
    <input name="name" placeholder="Customer Name" required>
    <input name="phone" placeholder="Phone Number" required>
    <button>Add Customer</button>
    </form><h3>Customer List</h3><ul>
    """
    for c in data:
        html += f"<li>{c['name']} - {c['phone']}</li>"
    html += "</ul>"
    return page(html)

@app.route("/bookings", methods=["GET", "POST"])
def bookings():
    if not check_login():
        return redirect("/")

    con = db()
    if request.method == "POST":
        con.execute("""
        INSERT INTO bookings(customer,pickup,destination)
        VALUES(?,?,?)
        """, (request.form["customer"],
              request.form["pickup"],
              request.form["destination"]))
        con.commit()

    data = con.execute("SELECT * FROM bookings").fetchall()
    con.close()

    html = """
    <h2>Booking Management</h2>
    <form method="post">
    <input name="customer" placeholder="Customer Name" required>
    <input name="pickup" placeholder="Pickup Location" required>
    <input name="destination" placeholder="Destination" required>
    <button>Add Booking</button>
    </form><h3>Booking List</h3><ul>
    """
    for b in data:
        html += f"<li>{b['customer']} : {b['pickup']} to {b['destination']}</li>"
    html += "</ul>"
    return page(html)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    setup()
    app.run(host="0.0.0.0", port=5000, debug=True)
