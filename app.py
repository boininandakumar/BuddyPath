from flask import Flask, render_template, request
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

DATABASE = "buddypath.db"


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


@app.route('/')
def hello():
    return render_template('index.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('Email')
        password = request.form.get('Password')

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            'SELECT password FROM users WHERE email = ?',
            (email,)
        )

        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            return render_template(
                'login.html',
                message='Login successful! Welcome to BuddyPath.'
            )

        return render_template(
            'login.html',
            message='Invalid email or password.'
        )

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        full_name = request.form.get('Full Name')
        email = request.form.get('Email')
        password = request.form.get('Password')

        if not full_name or not email or not password:
            return render_template(
                'register.html',
                message='Please fill in all fields.'
            )

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO users (full_name, email, password)
                VALUES (?, ?, ?)
                """,
                (full_name, email, hashed_password)
            )

            conn.commit()
            conn.close()

            return render_template(
                'register.html',
                message='Registration successful! You can now log in.'
            )

        except sqlite3.IntegrityError:
            return render_template(
                'register.html',
                message='This email is already registered.'
            )

    return render_template('register.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)