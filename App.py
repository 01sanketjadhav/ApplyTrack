import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# 1. Database & Table Setup
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 2. Home Route (Read + Dashboard Stats + Search & Filter)
@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    filter_status = request.args.get("status", "All")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Dashboard sathi purna data chi counting
    cursor.execute("SELECT * FROM applications")
    all_data = cursor.fetchall()
    total = len(all_data)
    interviews = sum(1 for row in all_data if row[3] == "Interview")
    selected = sum(1 for row in all_data if row[3] == "Selected")
    rejected = sum(1 for row in all_data if row[3] == "Rejected")

    # Search ani Filter query
    query = "SELECT * FROM applications WHERE 1=1"
    params = []

    if search:
        query += " AND (company LIKE ? OR role LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    if filter_status and filter_status != "All":
        query += " AND status = ?"
        params.append(filter_status)

    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    filtered_data = cursor.fetchall()
    conn.close()

    return render_template(
        "index.html",
        applications=filtered_data,
        total=total,
        interviews=interviews,
        selected=selected,
        rejected=rejected,
        search=search,
        filter_status=filter_status
    )

# 3. Create (Add Application)
@app.route("/add", methods=["POST"])
def add_application():
    company = request.form["company"]
    role = request.form["role"]
    status = request.form["status"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (company, role, status) VALUES (?, ?, ?)",
        (company, role, status)
    )
    conn.commit()
    conn.close()
    return redirect("/")

# 4. Update (Change Status)
@app.route("/update/<int:id>", methods=["POST"])
def update_status(id):
    new_status = request.form["status"]
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE applications SET status = ? WHERE id = ?", (new_status, id))
    conn.commit()
    conn.close()
    return redirect("/")

# 5. Delete (Remove Application)
@app.route("/delete/<int:id>")
def delete_application(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM applications WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)