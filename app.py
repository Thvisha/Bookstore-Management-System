from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Always keep a secret key

# Connect to database
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user_id' in session:
        return render_template('index.html')
    else:
        return redirect(url_for('login'))

# ------------- SIGNUP ROUTE ----------------
@app.route('/signup', methods=('GET', 'POST'))
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        existing_user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()

        if existing_user:
            conn.close()
            error = "Username already exists! Try another one."
            return render_template('signup.html', error=error)

        conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))

    return render_template('signup.html')

# ------------- LOGIN ROUTE ----------------
@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        else:
            error = "Incorrect username or password!"
            return render_template('login.html', error=error)

    return render_template('login.html')

# ------------- LOGOUT ROUTE ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ------------- BOOK ROUTES ----------------
@app.route('/books')
def books():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books WHERE user_id = ?', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('books.html', books=books)

@app.route('/add', methods=('GET', 'POST'))
def add_book():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = request.form['price']
        quantity = request.form['quantity']

        conn = get_db_connection()
        conn.execute('INSERT INTO books (title, author, price, quantity, user_id) VALUES (?, ?, ?, ?, ?)',
                     (title, author, price, quantity, session['user_id']))
        conn.commit()
        conn.close()
        return redirect(url_for('books'))
    return render_template('add_book.html')

@app.route('/update/<int:id>', methods=('GET', 'POST'))
def update_book(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    book = conn.execute('SELECT * FROM books WHERE id = ? AND user_id = ?', (id, session['user_id'])).fetchone()

    if not book:
        conn.close()
        return "Unauthorized access!"

    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        price = request.form['price']
        quantity = request.form['quantity']

        conn.execute('UPDATE books SET title = ?, author = ?, price = ?, quantity = ? WHERE id = ?',
                     (title, author, price, quantity, id))
        conn.commit()
        conn.close()
        return redirect(url_for('books'))

    conn.close()
    return render_template('update_book.html', book=book)

@app.route('/delete/<int:id>')
def delete_book(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM books WHERE id = ? AND user_id = ?', (id, session['user_id']))
    conn.commit()
    conn.close()
    return redirect(url_for('books'))

if __name__ == '__main__':
    app.run(debug=True)
