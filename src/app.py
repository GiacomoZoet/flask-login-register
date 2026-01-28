from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from flask.cli import load_dotenv
import os
from werkzeug.utils import generate_password_hash, check_password_hash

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

)

#==== REGISTER ====

@app.route('/register')
def register_form():
    return render_template('register.html', title='Register')

@app.route('/register', methods=['POST'])
def register_submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

