from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from flask.cli import load_dotenv
import os
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()
app = Flask(__name__)
app.secret_key = 'dev-secret-key'

#==== CONFIG MYSQL ====
def get_conn():
    return mysql.connector.connect(
    host=os.getenv('MYSQL_HOST'),
    user=os.getenv('MYSQL_USER'),
    password=os.getenv('MYSQL_PASSWORD'),
    database=os.getenv('MYSQL_DB')
    )


@app.route('/')
def home():
    if 'user_id' in session:
        redirect(url_for('dashboard'))
    redirect(url_for('login'))


#==== REGISTER ====

@app.route('/register')
def register_form():
    return render_template('register.html', title='Register')

@app.route('/register', methods=['POST'])
def register_submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

    #Check information before inputting it into the db
    if not name or not email or not password:
        flash('Please fill all required fields.', 'danger')
        return redirect(url_for('register_form'))

    if len(password) < 6:
        flash('Password must be at least 6 characters.', 'danger')
        return redirect(url_for('register_form'))
    conn = get_conn()

    try:
        cur = conn.cursor(dictionary=True)

        # Check if email exists
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        existing = cur.fetchone()
        if existing:
            flash('Email already exists.', 'danger')
            return redirect(url_for('register_form'))

        # Hash password
        password_hash = generate_password_hash(password)

        #insert data into db
        cur.execute('INSERT INTO users(name, email, password_hash) VALUES (%s, %s, %s)', (name, email, password_hash))
        conn.commit()
        flash('User registered successfully.', 'success')
        return redirect(url_for('login'))

    finally:
        conn.close()


# ==== LOGIN ====
@app.route('/login')
def login():
    return render_template('login.html', title='Login')

@app.route('/login', methods=['POST'])
def login_submit():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

    if not email or not password:
        flash('Please fill all required fields.', 'danger')
        return redirect(url_for('login'))

    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT * FROM users WHERE email = %s', (email,))

        user = cur.fetchone()

        if not user:
            flash('Email does not exist.', 'danger')
            return redirect(url_for('login'))
        if not check_password_hash(user['password_hash'], password):
            flash('Invalid password.', 'danger')
            return redirect(url_for('login'))

        # Session = dictionary

        session['user_id'] = user['id']
        session['user_name'] = user['name']

        flash(f'Welcome {user["name"]}.', 'success')
        return redirect(url_for('dashboard'))


    finally:
        conn.close()

# ==== DASHBOARD ====
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please log in to view the dashboard.', 'danger')
        return redirect(url_for('login'))
    return render_template('dashboard.html', title='Dashboard', name=session.get('user_name', ''))

# ==== logout =====
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)
