from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import sqlite3
import uuid
import hashlib

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret-key'

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Mock data mode
MOCK_DATA_MODE = True

# Initialize SQLite database
conn = sqlite3.connect('neighborhelp.db', check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        role TEXT CHECK(role IN ('poster', 'handyman'))
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        budget REAL,
        location TEXT,
        status TEXT CHECK(status IN ('open', 'in_progress', 'completed')),
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS applications (
        id TEXT PRIMARY KEY,
        job_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        message TEXT,
        status TEXT CHECK(status IN ('pending', 'accepted', 'rejected')),
        FOREIGN KEY (job_id) REFERENCES jobs (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        sender_id TEXT NOT NULL,
        receiver_id TEXT NOT NULL,
        job_id TEXT,
        content TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (sender_id) REFERENCES users (id),
        FOREIGN KEY (receiver_id) REFERENCES users (id),
        FOREIGN KEY (job_id) REFERENCES jobs (id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS reviews (
        id TEXT PRIMARY KEY,
        reviewer_id TEXT NOT NULL,
        reviewee_id TEXT NOT NULL,
        job_id TEXT NOT NULL,
        rating INTEGER CHECK(rating BETWEEN 1 AND 5),
        comment TEXT,
        FOREIGN KEY (reviewer_id) REFERENCES users (id),
        FOREIGN KEY (reviewee_id) REFERENCES users (id),
        FOREIGN KEY (job_id) REFERENCES jobs (id)
    )
''')
conn.commit()

# Mock data
if MOCK_DATA_MODE:
    cursor.execute("INSERT OR IGNORE INTO users (id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
                  ('1', 'poster1', hashlib.sha256('password'.encode()).hexdigest(), 'poster1@example.com', 'poster'))
    cursor.execute("INSERT OR IGNORE INTO users (id, username, password_hash, email, role) VALUES (?, ?, ?, ?, ?)",
                  ('2', 'handyman1', hashlib.sha256('password'.encode()).hexdigest(), 'handyman1@example.com', 'handyman'))
    
    cursor.execute("INSERT OR IGNORE INTO jobs (id, user_id, title, description, budget, location, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  ('1', '1', 'Fix a leaky faucet', 'My kitchen faucet is leaking and needs repair.', 50.0, '123 Main St', 'open'))
    cursor.execute("INSERT OR IGNORE INTO jobs (id, user_id, title, description, budget, location, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                  ('2', '1', 'Assemble furniture', 'Need help assembling a new bookshelf.', 30.0, '456 Oak Ave', 'open'))
    
    conn.commit()

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id, username, password_hash, email, role):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.email = email
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    if user:
        return User(id=user[0], username=user[1], password_hash=user[2], email=user[3], role=user[4])
    return None

# Routes
@app.route('/')
def homepage():
    cursor.execute("SELECT * FROM jobs WHERE status = 'open'")
    jobs = cursor.fetchall()
    return render_template('index.html', jobs=jobs)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, password_hash))
        user = cursor.fetchone()
        
        if user:
            user_obj = User(id=user[0], username=user[1], password_hash=user[2], email=user[3], role=user[4])
            login_user(user_obj)
            return redirect(url_for('homepage'))
        else:
            flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('homepage'))

@app.route('/post_job', methods=['GET', 'POST'])
@login_required
def post_job():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        budget = request.form['budget']
        location = request.form['location']
        
        cursor.execute("INSERT INTO jobs (id, user_id, title, description, budget, location, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (str(uuid.uuid4()), current_user.id, title, description, budget, location, 'open'))
        conn.commit()
        return redirect(url_for('homepage'))
    return render_template('post_job.html')

@app.route('/job/<job_id>')
def job_details(job_id):
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    job = cursor.fetchone()
    return render_template('job.html', job=job)

@app.route('/apply/<job_id>', methods=['POST'])
def apply_for_job(job_id):
    message = request.form['message']
    
    cursor.execute("INSERT INTO applications (id, job_id, user_id, message, status) VALUES (?, ?, ?, ?, ?)",
                  (str(uuid.uuid4()), job_id, current_user.id, message, 'pending'))
    conn.commit()
    return redirect(url_for('job_details', job_id=job_id))

@app.route('/dashboard')
@login_required
def dashboard():
    cursor.execute("SELECT * FROM jobs WHERE user_id = ?", (current_user.id,))
    my_jobs = cursor.fetchall()
    
    cursor.execute("SELECT * FROM applications WHERE user_id = ?", (current_user.id,))
    my_applications = cursor.fetchall()
    
    return render_template('dashboard.html', my_jobs=my_jobs, my_applications=my_applications)

@app.route('/chat/<job_id>')
@login_required
def chat(job_id):
    cursor.execute("SELECT * FROM messages WHERE job_id = ? ORDER BY timestamp", (job_id,))
    messages = cursor.fetchall()
    return render_template('chat.html', job_id=job_id, messages=messages)

@app.route('/send_message', methods=['POST'])
@login_required
def send_message():
    job_id = request.form['job_id']
    content = request.form['content']
    
    cursor.execute("SELECT user_id FROM jobs WHERE id = ?", (job_id,))
    job = cursor.fetchone()
    receiver_id = job[0] if current_user.id != job[0] else None
    
    if receiver_id:
        cursor.execute("INSERT INTO messages (id, sender_id, receiver_id, job_id, content) VALUES (?, ?, ?, ?, ?)",
                      (str(uuid.uuid4()), current_user.id, receiver_id, job_id, content))
        conn.commit()
    
    return redirect(url_for('chat', job_id=job_id))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)