from flask import Flask, render_template, request, redirect, session
import sqlite3
import qrcode
import os

app = Flask(__name__)
app.secret_key = "cloudbuspass"

# ---------- Database ----------
def get_db():
    return sqlite3.connect("database.db")

def init_db():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            route TEXT,
            price INTEGER
        )
    """)
    db.commit()
    db.close()

init_db()

# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO users(username,password) VALUES(?,?)", (user, pwd))
        db.commit()
        db.close()

        session["user"] = user
        return redirect("/dashboard")

    return render_template("login.html")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        route = request.form["route"]

        # Correct pricing logic
        price = 50 if route == "City" else 100

        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO tickets(username,route,price) VALUES(?,?,?)",
                    (session["user"], route, price))
        ticket_id = cur.lastrowid
        db.commit()
        db.close()

        # QR Code Generation
        qr = qrcode.make(f"TicketID:{ticket_id},User:{session['user']}")
        os.makedirs("static", exist_ok=True)
        qr.save(f"static/ticket_{ticket_id}.png")

        return f"Ticket Booked Successfully!<br>Price: ₹{price}<br><img src='/static/ticket_{ticket_id}.png'>"

    return render_template("dashboard.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
   app.run(debug=True, port=5001)

