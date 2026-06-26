from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from config import get_db_connection

app = Flask(__name__)
app.secret_key = "your_secret_key"  # change this to a secure random string

# --- ROUTES ---

@app.route('/')
def home():
    return render_template('login.html')

# Signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        # Hash the plain text password before storing
        password = generate_password_hash(request.form['password'])

        db = get_db_connection()
        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, password)
            )
            db.commit()
        except Exception as e:
            db.rollback()
            return f"Error: {e}"
        finally:
            cursor.close()
            db.close()

        return redirect(url_for('home'))  # back to login after signup
    return render_template('signup.html')

# Login route
@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        return redirect(url_for('dashboard'))
    return "Invalid credentials"

# Dashboard route
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM accounts WHERE user_id=%s", (session['user_id'],))
    accounts = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('dashboard.html', accounts=accounts)

# Transfer page
@app.route('/transfer')
def transfer_page():
    if 'user_id' not in session:
        return redirect('/')
    return render_template('transfer.html')

# Transfer action
@app.route('/transfer', methods=['POST'])
def transfer_action():
    if 'user_id' not in session:
        return redirect('/')
    from_acc = request.form['from_acc']
    to_acc = request.form['to_acc']
    amount = float(request.form['amount'])
    db = get_db_connection()
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE accounts SET balance=balance-%s WHERE id=%s", (amount, from_acc))
        cursor.execute("UPDATE accounts SET balance=balance+%s WHERE id=%s", (amount, to_acc))
        cursor.execute(
            "INSERT INTO transactions (from_acc, to_acc, amount) VALUES (%s, %s, %s)",
            (from_acc, to_acc, amount)
        )
        db.commit()
    except Exception as e:
        db.rollback()
        return f"Error: {e}"
    finally:
        cursor.close()
        db.close()
    return redirect(url_for('transactions'))

# Transaction history
@app.route('/transactions')
def transactions():
    if 'user_id' not in session:
        return redirect('/')
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transactions ORDER BY timestamp DESC")
    transactions = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('transactions.html', transactions=transactions)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# --- MAIN ---
if __name__ == "__main__":
    app.run(debug=True)
