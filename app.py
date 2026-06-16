from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "taskflow_secret"


def get_db():
    conn = sqlite3.connect("taskflow.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create tables automatically
conn = get_db()

conn.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT,
    status TEXT DEFAULT 'Pending',
    due_date TEXT,
    user_id INTEGER
)
""")

conn.commit()
conn.close()


@app.route('/')
def home():
    return redirect('/login')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(
            request.form['password']
        )

        conn = get_db()

        conn.execute(
            "INSERT INTO users(name,email,password) VALUES(?,?,?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(
            user['password'],
            password
        ):
            session['user_id'] = user['id']
            return redirect('/dashboard')

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db()

    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=?",
        (session['user_id'],)
    ).fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        tasks=tasks
    )


@app.route('/add_task', methods=['POST'])
def add_task():

    title = request.form['title']
    description = request.form['description']
    priority = request.form['priority']
    due_date = request.form['due_date']

    conn = get_db()

    conn.execute(
        """
        INSERT INTO tasks
        (title,description,priority,due_date,user_id)
        VALUES(?,?,?,?,?)
        """,
        (
            title,
            description,
            priority,
            due_date,
            session['user_id']
        )
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


@app.route('/complete/<int:id>')
def complete(id):

    conn = get_db()

    conn.execute(
        "UPDATE tasks SET status='Completed' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


@app.route('/delete/<int:id>')
def delete(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM tasks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = get_db()

    if request.method == 'POST':

        title = request.form['title']
        description = request.form['description']
        priority = request.form['priority']
        due_date = request.form['due_date']

        conn.execute(
            """
            UPDATE tasks
            SET title=?,
                description=?,
                priority=?,
                due_date=?
            WHERE id=?
            """,
            (
                title,
                description,
                priority,
                due_date,
                id
            )
        )

        conn.commit()
        conn.close()

        return redirect('/dashboard')

    task = conn.execute(
        "SELECT * FROM tasks WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        'edit_task.html',
        task=task
    )


@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)
