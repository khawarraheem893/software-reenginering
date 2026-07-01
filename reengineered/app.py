"""
============================================================
RE-ENGINEERED LIBRARY MANAGEMENT SYSTEM
Software Re-Engineering Project
Concepts Applied:
  - Singleton Pattern (Database connection)
  - Factory Pattern (Object creation)
  - MVC Architecture
  - Refactoring & Code Restructuring
  - Legacy System Migration
============================================================
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from datetime import datetime, timedelta
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'library_secret_key_2024'

# ============================================================
# DESIGN PATTERN 1: SINGLETON - Database Connection Manager
# Ensures only ONE database connection instance exists
# ============================================================
class DatabaseManager:
    _instance = None
    _connection = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance

    def get_connection(self):
        if self._connection is None:
            db_path = os.path.join(os.path.dirname(__file__), 'library.db')
            self._connection = sqlite3.connect(db_path, check_same_thread=False)
            self._connection.row_factory = sqlite3.Row
        return self._connection

    def close(self):
        if self._connection:
            self._connection.close()
            self._connection = None


# ============================================================
# DESIGN PATTERN 2: FACTORY - Object Creation
# Creates Book or Member objects without exposing logic
# ============================================================
class LibraryItemFactory:
    @staticmethod
    def create_book(title, author, isbn, genre, quantity):
        return {
            'title': title.strip(),
            'author': author.strip(),
            'isbn': isbn.strip(),
            'genre': genre.strip(),
            'quantity': int(quantity),
            'available': int(quantity),
            'created_at': datetime.now().strftime('%Y-%m-%d')
        }

    @staticmethod
    def create_member(name, email, phone, member_type='student'):
        return {
            'name': name.strip(),
            'email': email.strip().lower(),
            'phone': phone.strip(),
            'member_type': member_type,
            'joined_date': datetime.now().strftime('%Y-%m-%d'),
            'is_active': 1
        }


# ============================================================
# MODEL LAYER - Business Logic & Data Access
# ============================================================
class BookModel:
    def __init__(self):
        self.db = DatabaseManager()

    def get_all(self):
        conn = self.db.get_connection()
        return conn.execute('SELECT * FROM books ORDER BY title').fetchall()

    def get_by_id(self, book_id):
        conn = self.db.get_connection()
        return conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()

    def search(self, query):
        conn = self.db.get_connection()
        like = f'%{query}%'
        return conn.execute(
            'SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? OR genre LIKE ?',
            (like, like, like, like)
        ).fetchall()

    def add(self, book_data):
        conn = self.db.get_connection()
        conn.execute(
            '''INSERT INTO books (title, author, isbn, genre, quantity, available, created_at)
               VALUES (:title, :author, :isbn, :genre, :quantity, :available, :created_at)''',
            book_data
        )
        conn.commit()

    def update_availability(self, book_id, delta):
        conn = self.db.get_connection()
        conn.execute('UPDATE books SET available = available + ? WHERE id = ?', (delta, book_id))
        conn.commit()

    def delete(self, book_id):
        conn = self.db.get_connection()
        conn.execute('DELETE FROM books WHERE id = ?', (book_id,))
        conn.commit()


class MemberModel:
    def __init__(self):
        self.db = DatabaseManager()

    def get_all(self):
        conn = self.db.get_connection()
        return conn.execute('SELECT * FROM members ORDER BY name').fetchall()

    def get_by_id(self, member_id):
        conn = self.db.get_connection()
        return conn.execute('SELECT * FROM members WHERE id = ?', (member_id,)).fetchone()

    def add(self, member_data):
        conn = self.db.get_connection()
        conn.execute(
            '''INSERT INTO members (name, email, phone, member_type, joined_date, is_active)
               VALUES (:name, :email, :phone, :member_type, :joined_date, :is_active)''',
            member_data
        )
        conn.commit()

    def search(self, query):
        conn = self.db.get_connection()
        like = f'%{query}%'
        return conn.execute(
            'SELECT * FROM members WHERE name LIKE ? OR email LIKE ?',
            (like, like)
        ).fetchall()


class IssueModel:
    def __init__(self):
        self.db = DatabaseManager()

    def get_all_active(self):
        conn = self.db.get_connection()
        return conn.execute('''
            SELECT i.*, b.title as book_title, b.isbn, m.name as member_name
            FROM issued_books i
            JOIN books b ON i.book_id = b.id
            JOIN members m ON i.member_id = m.id
            WHERE i.returned = 0
            ORDER BY i.due_date
        ''').fetchall()

    def issue(self, book_id, member_id):
        conn = self.db.get_connection()
        issue_date = datetime.now().strftime('%Y-%m-%d')
        due_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
        conn.execute(
            '''INSERT INTO issued_books (book_id, member_id, issue_date, due_date, returned)
               VALUES (?, ?, ?, ?, 0)''',
            (book_id, member_id, issue_date, due_date)
        )
        conn.commit()

    def return_book(self, issue_id):
        conn = self.db.get_connection()
        conn.execute(
            'UPDATE issued_books SET returned = 1, return_date = ? WHERE id = ?',
            (datetime.now().strftime('%Y-%m-%d'), issue_id)
        )
        conn.commit()

    def get_overdue(self):
        conn = self.db.get_connection()
        today = datetime.now().strftime('%Y-%m-%d')
        return conn.execute('''
            SELECT i.*, b.title as book_title, m.name as member_name, m.email
            FROM issued_books i
            JOIN books b ON i.book_id = b.id
            JOIN members m ON i.member_id = m.id
            WHERE i.returned = 0 AND i.due_date < ?
        ''', (today,)).fetchall()

    def get_member_history(self, member_id):
        conn = self.db.get_connection()
        return conn.execute('''
            SELECT i.*, b.title as book_title
            FROM issued_books i
            JOIN books b ON i.book_id = b.id
            WHERE i.member_id = ?
            ORDER BY i.issue_date DESC
        ''', (member_id,)).fetchall()


# ============================================================
# DATABASE INITIALIZATION
# ============================================================
def init_db():
    db = DatabaseManager()
    conn = db.get_connection()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT UNIQUE NOT NULL,
            genre TEXT DEFAULT 'General',
            quantity INTEGER DEFAULT 1,
            available INTEGER DEFAULT 1,
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            member_type TEXT DEFAULT 'student',
            joined_date TEXT,
            is_active INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS issued_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            member_id INTEGER,
            issue_date TEXT,
            due_date TEXT,
            return_date TEXT,
            returned INTEGER DEFAULT 0,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (member_id) REFERENCES members(id)
        );
    ''')
    # Add sample data if empty
    if not conn.execute('SELECT 1 FROM books LIMIT 1').fetchone():
        sample_books = [
            ('Clean Code', 'Robert C. Martin', 'ISBN-001', 'Programming', 3, 3, '2024-01-01'),
            ('Design Patterns', 'Gang of Four', 'ISBN-002', 'Software Engineering', 2, 2, '2024-01-01'),
            ('The Pragmatic Programmer', 'Andrew Hunt', 'ISBN-003', 'Programming', 2, 2, '2024-01-01'),
            ('Introduction to Algorithms', 'CLRS', 'ISBN-004', 'Computer Science', 4, 4, '2024-01-01'),
            ('Software Engineering', 'Ian Sommerville', 'ISBN-005', 'Engineering', 3, 3, '2024-01-01'),
        ]
        conn.executemany(
            'INSERT INTO books (title, author, isbn, genre, quantity, available, created_at) VALUES (?,?,?,?,?,?,?)',
            sample_books
        )
        sample_members = [
            ('Ali Hassan', 'ali@university.edu', '0300-1234567', 'student', '2024-01-01', 1),
            ('Sara Khan', 'sara@university.edu', '0301-2345678', 'student', '2024-01-01', 1),
            ('Dr. Ahmed', 'ahmed@university.edu', '0302-3456789', 'faculty', '2024-01-01', 1),
        ]
        conn.executemany(
            'INSERT INTO members (name, email, phone, member_type, joined_date, is_active) VALUES (?,?,?,?,?,?)',
            sample_members
        )
        conn.commit()


# ============================================================
# CONTROLLER LAYER - Routes / Views
# ============================================================
book_model = BookModel()
member_model = MemberModel()
issue_model = IssueModel()

@app.route('/')
def dashboard():
    db = DatabaseManager()
    conn = db.get_connection()
    stats = {
        'total_books': conn.execute('SELECT COUNT(*) FROM books').fetchone()[0],
        'total_members': conn.execute('SELECT COUNT(*) FROM members').fetchone()[0],
        'issued_books': conn.execute('SELECT COUNT(*) FROM issued_books WHERE returned = 0').fetchone()[0],
        'overdue_books': len(issue_model.get_overdue()),
    }
    recent_issues = conn.execute('''
        SELECT i.*, b.title as book_title, m.name as member_name
        FROM issued_books i JOIN books b ON i.book_id = b.id JOIN members m ON i.member_id = m.id
        ORDER BY i.issue_date DESC LIMIT 5
    ''').fetchall()
    return render_template('dashboard.html', stats=stats, recent_issues=recent_issues)

@app.route('/books')
def books():
    query = request.args.get('search', '')
    if query:
        book_list = book_model.search(query)
    else:
        book_list = book_model.get_all()
    return render_template('books.html', books=book_list, search=query)

@app.route('/books/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        try:
            # Using Factory Pattern
            book_data = LibraryItemFactory.create_book(
                request.form['title'], request.form['author'],
                request.form['isbn'], request.form.get('genre', 'General'),
                request.form['quantity']
            )
            book_model.add(book_data)
            flash('Book added successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('books'))
    return render_template('add_book.html')

@app.route('/books/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    book_model.delete(book_id)
    flash('Book deleted.', 'info')
    return redirect(url_for('books'))

@app.route('/members')
def members():
    query = request.args.get('search', '')
    if query:
        member_list = member_model.search(query)
    else:
        member_list = member_model.get_all()
    return render_template('members.html', members=member_list, search=query)

@app.route('/members/add', methods=['GET', 'POST'])
def add_member():
    if request.method == 'POST':
        try:
            member_data = LibraryItemFactory.create_member(
                request.form['name'], request.form['email'],
                request.form['phone'], request.form.get('member_type', 'student')
            )
            member_model.add(member_data)
            flash('Member registered successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('members'))
    return render_template('add_member.html')

@app.route('/members/<int:member_id>')
def member_detail(member_id):
    member = member_model.get_by_id(member_id)
    history = issue_model.get_member_history(member_id)
    return render_template('member_detail.html', member=member, history=history)

@app.route('/issue', methods=['GET', 'POST'])
def issue_book():
    if request.method == 'POST':
        try:
            book_id = int(request.form['book_id'])
            member_id = int(request.form['member_id'])
            book = book_model.get_by_id(book_id)
            if not book or book['available'] <= 0:
                flash('Book not available!', 'danger')
            else:
                issue_model.issue(book_id, member_id)
                book_model.update_availability(book_id, -1)
                flash('Book issued successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('issued'))
    books_list = book_model.get_all()
    members_list = member_model.get_all()
    return render_template('issue_book.html', books=books_list, members=members_list)

@app.route('/issued')
def issued():
    issued_list = issue_model.get_all_active()
    overdue = issue_model.get_overdue()
    overdue_ids = [r['id'] for r in overdue]
    return render_template('issued.html', issued_books=issued_list, overdue_ids=overdue_ids)

@app.route('/return/<int:issue_id>', methods=['POST'])
def return_book(issue_id):
    db = DatabaseManager()
    conn = db.get_connection()
    issue = conn.execute('SELECT * FROM issued_books WHERE id = ?', (issue_id,)).fetchone()
    if issue:
        issue_model.return_book(issue_id)
        book_model.update_availability(issue['book_id'], 1)
        flash('Book returned successfully!', 'success')
    return redirect(url_for('issued'))

@app.route('/overdue')
def overdue():
    overdue_list = issue_model.get_overdue()
    return render_template('overdue.html', overdue_books=overdue_list)


if __name__ == '__main__':
    init_db()
    print("Library Management System - Re-Engineered Version")
    print("Running at: http://127.0.0.1:5000")
    app.run(debug=True)
