from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
import csv
import io
import ast
import random
import json

app = Flask(__name__)
app.secret_key = "dev-key"

# upload folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# simple users storage
USERS_FILE = os.path.join(BASE_DIR, 'users.json')

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}
    return {'admin': generate_password_hash('1234')}

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f)

users = load_users()


# Login Page
@app.route('/')
def login():
    return render_template("login.html")


# Login Check
@app.route('/login', methods=['POST'])
def login_check():

    username = request.form['username']
    password = request.form['password']

    global users

    if username in users and check_password_hash(users[username], password):

        session['user'] = username
        flash('Logged in successfully')

        return redirect(url_for('dashboard'))

    else:
        flash('Invalid username or password')
        return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():

    global users

    if request.method == 'POST':

        username = request.form['username'].strip()
        password = request.form['password']

        if not username or not password:
            flash('Provide username and password')
            return redirect(url_for('register'))

        if username in users:
            flash('Username already exists')
            return redirect(url_for('register'))

        users[username] = generate_password_hash(password)

        save_users(users)

        flash('Account created. Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')


# Dashboard Page
@app.route('/dashboard')
def dashboard():

    user = session.get('user')

    if not user:
        flash('Please log in')
        return redirect(url_for('login'))

    return render_template("dashboard.html", username=user)


@app.route('/logout')
def logout():

    session.pop('user', None)

    flash('Logged out')

    return redirect(url_for('login'))


# -----------------------------
# Customer Purchases Page
# -----------------------------
@app.route('/customer_purchase')
def customer_purchase():

    csv_path = os.path.join(UPLOAD_FOLDER, 'customers.csv')

    customers = []

    if os.path.exists(csv_path):

        try:

            with open(csv_path, newline='', encoding='utf-8') as f:

                reader = csv.DictReader(f)

                for row in reader:
                    customers.append(row)

        except Exception:
            customers = []

    # sample data if file not available
    if not customers:

        for i in range(1, 11):

            customers.append({
                'CustomerID': str(i),
                'Age': str(random.randint(20, 60)),
                'Income': str(random.randint(30000, 100000)),
                'Purchased': str(random.choice([0, 1]))
            })

    return render_template("customer_purchase.html", customers=customers)


# -----------------------------
# Marketing Predictions Page
# -----------------------------
@app.route('/marketing_predictions')
def marketing_predictions():

    months = []
    values = []

    import datetime
    today = datetime.date.today()

    for i in range(6):

        m = (today.month - 1 + i) % 12 + 1

        months.append(datetime.date(1900, m, 1).strftime('%b'))

        values.append(random.randint(20, 120))

    # sample top leads
    top_leads = []

    for i in range(1, 6):

        top_leads.append({
            'name': f'Lead-{random.randint(1000,9999)}',
            'score': random.randint(60, 99)
        })

    return render_template(
        "marketing_predictions.html",
        labels=months,
        values=values,
        top_leads=top_leads
    )


# -----------------------------
# Sales Insights Page
# -----------------------------
@app.route('/sales_insights')
def sales_insights():

    import datetime

    months = []
    sales = []

    today = datetime.date.today()

    for i in range(6):

        m = (today.month - 1 + i) % 12 + 1

        months.append(datetime.date(1900, m, 1).strftime('%b'))

        sales.append(random.randint(20000, 120000))

    total_sales = sum(sales)

    avg_order = int(total_sales / (len(sales) or 1))

    growth = round(((sales[-1] - sales[0]) / (sales[0] or 1)) * 100, 1)

    products = [

        {'name': 'Product A', 'revenue': random.randint(20000, 80000)},
        {'name': 'Product B', 'revenue': random.randint(15000, 60000)},
        {'name': 'Product C', 'revenue': random.randint(10000, 40000)},

    ]

    return render_template(
        'sales_insights.html',
        labels=months,
        sales=sales,
        total_sales=total_sales,
        avg_order=avg_order,
        growth=growth,
        products=products
    )


# Upload handler
@app.route('/upload', methods=['GET', 'POST'])
def upload():

    if request.method == 'POST':

        if 'file' not in request.files:
            flash('No file part')
            return redirect(url_for('dashboard'))

        file = request.files['file']

        if file.filename == '':
            flash('No selected file')
            return redirect(url_for('dashboard'))

        filename = secure_filename(file.filename)

        save_path = os.path.join(UPLOAD_FOLDER, 'customers.csv')

        file.save(save_path)

        flash('File uploaded successfully')

        return redirect(url_for('customer_purchase'))

    else:
        return render_template('upload.html')


if __name__ == "__main__":

    app.run(debug=True, port=5500)