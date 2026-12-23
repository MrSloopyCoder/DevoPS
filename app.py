from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import time
from functools import wraps
from dotenv import load_dotenv

load_dotenv()

APP_VERSION = os.environ.get('APP_VERSION', '1.0.0')
APP_START_TIME = time.time()

# Simple in-memory request counter for /metrics
_request_count = 0
_error_count = 0

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'expense-tracker-secret-2024')

# MySQL Configuration
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB', 'expense_tracker')
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

# ── Helpers ──────────────────────────────────────────────────────────────────


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def init_db():
    """Create tables if they don't exist."""
    with app.app_context():
        cur = mysql.connection.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id       INT AUTO_INCREMENT PRIMARY KEY,
                name     VARCHAR(100) NOT NULL,
                email    VARCHAR(150) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id      INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                name    VARCHAR(100) NOT NULL,
                color   VARCHAR(7) DEFAULT '#6c63ff',
                icon    VARCHAR(50) DEFAULT 'tag',
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                user_id     INT NOT NULL,
                category_id INT,
                title       VARCHAR(200) NOT NULL,
                amount      DECIMAL(10,2) NOT NULL,
                date        DATE NOT NULL,
                notes       TEXT,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                user_id     INT NOT NULL,
                category_id INT,
                amount      DECIMAL(10,2) NOT NULL,
                month       INT NOT NULL,
                year        INT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
            )
        """)
        mysql.connection.commit()
        cur.close()

# ── Auth Routes ───────────────────────────────────────────────────────────────


@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            flash('Email already registered.', 'error')
            return render_template('register.html')
        hashed = generate_password_hash(password)
        cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                    (name, email, hashed))
        mysql.connection.commit()
        user_id = cur.lastrowid
        # Seed default categories
        defaults = [
            ('Food & Dining', '#FF6384', 'utensils'),
            ('Transport',     '#36A2EB', 'car'),
            ('Shopping',      '#FFCE56', 'shopping-bag'),
            ('Health',        '#4BC0C0', 'heart-pulse'),
            ('Entertainment', '#9966FF', 'film'),
            ('Bills',         '#FF9F40', 'file-invoice'),
            ('Other',         '#C9CBCF', 'tag'),
        ]
        cur.executemany(
            "INSERT INTO categories (user_id, name, color, icon) VALUES (%s,%s,%s,%s)",
            [(user_id, n, c, i) for n, c, i in defaults]
        )
        mysql.connection.commit()
        cur.close()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ── Main Pages ────────────────────────────────────────────────────────────────


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user_name=session['user_name'])


@app.route('/expenses')
@login_required
def expenses_page():
    return render_template('expenses.html', user_name=session['user_name'])


@app.route('/budget')
@login_required
def budget_page():
    return render_template('budget.html', user_name=session['user_name'])


@app.route('/categories')
@login_required
def categories_page():
    return render_template('categories.html', user_name=session['user_name'])

# ── API: Expenses ─────────────────────────────────────────────────────────────


@app.route('/api/expenses', methods=['GET'])
@login_required
def get_expenses():
    uid = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year',  datetime.now().year,  type=int)
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT e.id, e.title, e.amount, e.date, e.notes,
               c.name AS category, c.color, c.icon
        FROM expenses e
        LEFT JOIN categories c ON e.category_id = c.id
        WHERE e.user_id = %s AND MONTH(e.date) = %s AND YEAR(e.date) = %s
        ORDER BY e.date DESC, e.created_at DESC
    """, (uid, month, year))
    rows = cur.fetchall()
    cur.close()
    for r in rows:
        r['date'] = str(r['date'])
        r['amount'] = float(r['amount'])
    return jsonify(rows)


@app.route('/api/expenses', methods=['POST'])
@login_required
def add_expense():
    uid = session['user_id']
    data = request.get_json()
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO expenses (user_id, category_id, title, amount, date, notes)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (uid, data.get('category_id'), data['title'],
          data['amount'], data['date'], data.get('notes', '')))
    mysql.connection.commit()
    new_id = cur.lastrowid
    cur.close()
    return jsonify({'success': True, 'id': new_id}), 201


@app.route('/api/expenses/<int:eid>', methods=['PUT'])
@login_required
def update_expense(eid):
    uid = session['user_id']
    data = request.get_json()
    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE expenses SET category_id=%s, title=%s, amount=%s, date=%s, notes=%s
        WHERE id=%s AND user_id=%s
    """, (data.get('category_id'), data['title'], data['amount'],
          data['date'], data.get('notes', ''), eid, uid))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True})


@app.route('/api/expenses/<int:eid>', methods=['DELETE'])
@login_required
def delete_expense(eid):
    uid = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM expenses WHERE id=%s AND user_id=%s", (eid, uid))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True})

# ── API: Summary / Charts ─────────────────────────────────────────────────────


@app.route('/api/summary')
@login_required
def summary():
    uid = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year',  datetime.now().year,  type=int)
    cur = mysql.connection.cursor()

    # Total this month
    cur.execute("""
        SELECT COALESCE(SUM(amount),0) AS total FROM expenses
        WHERE user_id=%s AND MONTH(date)=%s AND YEAR(date)=%s
    """, (uid, month, year))
    total = float(cur.fetchone()['total'])

    # By category
    cur.execute("""
        SELECT c.name, c.color, COALESCE(SUM(e.amount),0) AS amount
        FROM categories c
        LEFT JOIN expenses e ON e.category_id = c.id
              AND MONTH(e.date)=%s AND YEAR(e.date)=%s AND e.user_id=%s
        WHERE c.user_id=%s
        GROUP BY c.id
        HAVING amount > 0
        ORDER BY amount DESC
    """, (month, year, uid, uid))
    by_cat = cur.fetchall()
    for r in by_cat:
        r['amount'] = float(r['amount'])

    # Daily trend (last 30 days)
    cur.execute("""
        SELECT date, SUM(amount) AS amount FROM expenses
        WHERE user_id=%s AND MONTH(date)=%s AND YEAR(date)=%s
        GROUP BY date ORDER BY date
    """, (uid, month, year))
    daily = cur.fetchall()
    for r in daily:
        r['date'] = str(r['date'])
        r['amount'] = float(r['amount'])

    # Count
    cur.execute("""
        SELECT COUNT(*) AS cnt FROM expenses
        WHERE user_id=%s AND MONTH(date)=%s AND YEAR(date)=%s
    """, (uid, month, year))
    count = cur.fetchone()['cnt']

    # Previous month total for comparison
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    cur.execute("""
        SELECT COALESCE(SUM(amount),0) AS total FROM expenses
        WHERE user_id=%s AND MONTH(date)=%s AND YEAR(date)=%s
    """, (uid, prev_month, prev_year))
    prev_total = float(cur.fetchone()['total'])

    cur.close()
    return jsonify({
        'total': total, 'count': count,
        'by_category': by_cat, 'daily': daily,
        'prev_total': prev_total
    })

# ── API: Categories ───────────────────────────────────────────────────────────


@app.route('/api/categories', methods=['GET'])
@login_required
def get_categories():
    uid = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM categories WHERE user_id=%s ORDER BY name", (uid,))
    cats = cur.fetchall()
    cur.close()
    return jsonify(cats)


@app.route('/api/categories', methods=['POST'])
@login_required
def add_category():
    uid = session['user_id']
    data = request.get_json()
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO categories (user_id, name, color, icon) VALUES (%s,%s,%s,%s)",
                (uid, data['name'], data.get('color', '#6c63ff'), data.get('icon', 'tag')))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True}), 201


@app.route('/api/categories/<int:cid>', methods=['DELETE'])
@login_required
def delete_category(cid):
    uid = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM categories WHERE id=%s AND user_id=%s", (cid, uid))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True})

# ── API: Budgets ──────────────────────────────────────────────────────────────


@app.route('/api/budgets', methods=['GET'])
@login_required
def get_budgets():
    uid = session['user_id']
    month = request.args.get('month', datetime.now().month, type=int)
    year = request.args.get('year',  datetime.now().year,  type=int)
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT b.id, b.amount, b.category_id, c.name, c.color,
               COALESCE((
                   SELECT SUM(e.amount) FROM expenses e
                   WHERE e.category_id = b.category_id AND e.user_id = b.user_id
                     AND MONTH(e.date)=%s AND YEAR(e.date)=%s
               ),0) AS spent
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.user_id=%s AND b.month=%s AND b.year=%s
    """, (month, year, uid, month, year))
    rows = cur.fetchall()
    for r in rows:
        r['amount'] = float(r['amount'])
        r['spent'] = float(r['spent'])
    cur.close()
    return jsonify(rows)


@app.route('/api/budgets', methods=['POST'])
@login_required
def save_budget():
    uid = session['user_id']
    data = request.get_json()
    month = data.get('month', datetime.now().month)
    year = data.get('year',  datetime.now().year)
    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO budgets (user_id, category_id, amount, month, year)
        VALUES (%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE amount=%s
    """, (uid, data['category_id'], data['amount'], month, year, data['amount']))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True}), 201


@app.route('/api/budgets/<int:bid>', methods=['DELETE'])
@login_required
def delete_budget(bid):
    uid = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM budgets WHERE id=%s AND user_id=%s", (bid, uid))
    mysql.connection.commit()
    cur.close()
    return jsonify({'success': True})

# ── DevOps: Observability Endpoints ──────────────────────────────────────────


@app.before_request
def count_requests():
    global _request_count
    _request_count += 1


@app.after_request
def count_errors(response):
    global _error_count
    if response.status_code >= 500:
        _error_count += 1
    return response


@app.route('/health')
def health():
    """Liveness probe — always returns 200 if the app process is alive."""
    uptime_seconds = int(time.time() - APP_START_TIME)
    return jsonify({
        'status': 'ok',
        'version': APP_VERSION,
        'uptime': f'{uptime_seconds}s',
        'timestamp': datetime.utcnow().isoformat() + 'Z'
    }), 200


@app.route('/ready')
def ready():
    """Readiness probe — checks DB connectivity before accepting traffic."""
    db_ok = False
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        db_ok = True
    except Exception:
        db_ok = False

    status_code = 200 if db_ok else 503
    return jsonify({
        'status': 'ready' if db_ok else 'not_ready',
        'database': 'connected' if db_ok else 'unreachable',
        'version': APP_VERSION
    }), status_code


@app.route('/metrics')
def metrics():
    """Prometheus-style plain-text metrics endpoint."""
    uptime_seconds = int(time.time() - APP_START_TIME)
    output = (
        f'# HELP expense_tracker_requests_total Total HTTP requests received\n'
        f'# TYPE expense_tracker_requests_total counter\n'
        f'expense_tracker_requests_total {_request_count}\n\n'
        f'# HELP expense_tracker_errors_total Total HTTP 5xx errors\n'
        f'# TYPE expense_tracker_errors_total counter\n'
        f'expense_tracker_errors_total {_error_count}\n\n'
        f'# HELP expense_tracker_uptime_seconds Application uptime in seconds\n'
        f'# TYPE expense_tracker_uptime_seconds gauge\n'
        f'expense_tracker_uptime_seconds {uptime_seconds}\n\n'
        f'# HELP expense_tracker_info Application version info\n'
        f'# TYPE expense_tracker_info gauge\n'
        f'expense_tracker_info{{version="{APP_VERSION}"}} 1\n'
    )
    return output, 200, {'Content-Type': 'text/plain; version=0.0.4'}


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
