from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "cloud_secret_key"

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS students
                 (usn TEXT PRIMARY KEY,
                  marks INTEGER,
                  attendance INTEGER)''')

    c.execute('''CREATE TABLE IF NOT EXISTS faculty
                 (username TEXT PRIMARY KEY,
                  password TEXT)''')

    # Default faculty login
    c.execute("INSERT OR IGNORE INTO faculty VALUES ('admin', 'admin123')")

    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template('home.html')

# ---------------- FACULTY LOGIN ----------------
@app.route('/faculty_login', methods=['GET','POST'])
def faculty_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM faculty WHERE username=? AND password=?",
                  (username,password))
        data = c.fetchone()
        conn.close()

        if data:
            session['faculty'] = username
            return redirect('/faculty_dashboard')
        else:
            return "Invalid Credentials"

    return render_template('faculty_login.html')

# ---------------- FACULTY DASHBOARD ----------------
@app.route('/faculty_dashboard', methods=['GET','POST'])
def faculty_dashboard():
    if 'faculty' not in session:
        return redirect('/faculty_login')

    if request.method == 'POST':
        usn = request.form['usn']
        marks = int(request.form['marks'])
        attendance = int(request.form['attendance'])

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO students VALUES (?,?,?)",
                  (usn,marks,attendance))
        conn.commit()
        conn.close()

    return render_template('faculty_dashboard.html')

# ---------------- STUDENT LOGIN ----------------
@app.route('/student', methods=['GET','POST'])
def student():
    if request.method == 'POST':
        usn = request.form['usn']
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM students WHERE usn=?", (usn,))
        data = c.fetchone()
        conn.close()

        return render_template('student_result.html', data=data)

    return render_template('student.html')

# ---------------- DOWNLOAD EXCEL ----------------
@app.route('/download/<type>')
def download(type):
    conn = sqlite3.connect("database.db")
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()

    if type == "slow":
        df = df[df['marks'] < 10]
        filename = "slow_learners.xlsx"
    else:
        df = df[df['marks'] >= 15]
        filename = "fast_learners.xlsx"

    df.to_excel(filename, index=False)

    return send_file(filename, as_attachment=True)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.pop('faculty', None)
    return redirect('/')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

