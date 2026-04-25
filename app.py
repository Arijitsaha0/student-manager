from flask import Flask, render_template, request, redirect, session
import sqlite3
import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        name TEXT,
        date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS canteen(
        name TEXT,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["user"] = username
            return redirect("/students")
        else:
            return "Invalid Login"

    return render_template("login.html")

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# ---------- ADD STUDENT ----------
@app.route("/add", methods=["GET", "POST"])
def add():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        name = request.form["name"]

        conn = sqlite3.connect("data.db")
        cur = conn.cursor()

        cur.execute("INSERT INTO students (name) VALUES (?)", (name,))
        conn.commit()
        conn.close()

        return redirect("/students")

    return render_template("add.html")

# ---------- VIEW STUDENTS ----------
@app.route("/students")
def students():
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")
    data = cur.fetchall()

    conn.close()

    return render_template("students.html", students=data)

# ---------- DELETE ----------
@app.route("/delete/<int:id>")
def delete(id):
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/students")

# ---------- EDIT ----------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    if request.method == "POST":
        new_name = request.form["name"]

        cur.execute("UPDATE students SET name=? WHERE id=?", (new_name, id))
        conn.commit()
        conn.close()

        return redirect("/students")

    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cur.fetchone()

    conn.close()

    return render_template("edit.html", student=student)

# ---------- ATTENDANCE ----------
@app.route("/attendance/<int:id>")
def attendance(id):
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("SELECT name FROM students WHERE id=?", (id,))
    name = cur.fetchone()[0]

    date = str(datetime.date.today())
    cur.execute("INSERT INTO attendance VALUES (?, ?)", (name, date))

    conn.commit()
    conn.close()

    return redirect("/students")

@app.route("/canteen/<int:id>")
def canteen(id):
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    cur.execute("SELECT name FROM students WHERE id=?", (id,))
    name = cur.fetchone()[0]

    date = str(datetime.date.today())
    cur.execute("INSERT INTO canteen VALUES (?, ?)", (name, date))

    conn.commit()
    conn.close()

    return redirect("/students")

# ---------- REPORT ----------
@app.route("/report/<int:id>")
def report(id):
    conn = sqlite3.connect("data.db")
    cur = conn.cursor()

    # get student name from id
    cur.execute("SELECT name FROM students WHERE id=?", (id,))
    student = cur.fetchone()
    name = student[0]

    cur.execute("SELECT COUNT(*) FROM attendance WHERE name=?", (name,))
    attendance = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM canteen WHERE name=?", (name,))
    canteen = cur.fetchone()[0]

    conn.close()

    return render_template("report.html", name=name, attendance=attendance, canteen=canteen)

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)