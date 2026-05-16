# NeighborHelp - Technical Whitepaper

## 1. Problem Statement
Busy individuals and families often struggle to find trusted help for odd jobs, repairs, and neighborhood tasks. Existing solutions (e.g., Craigslist, Facebook Marketplace) lack **local focus, trust mechanisms, and real-time communication**, making it difficult to connect with nearby handymen or neighbors.

## 2. Solution
**NeighborHelp** is a hyper-local marketplace that connects users with **trusted neighbors and skilled handymen** for reasonable fees. The app focuses on:
- **Local Jobs**: Tasks within a 5-mile radius.
- **Trust**: User profiles with ratings and reviews.
- **Real-Time Communication**: Chat between job posters and applicants.

## 3. Technical Design
### 3.1. Backend
- **Framework**: Flask (Python)
- **Database**: SQLite (for storing users, jobs, messages, and reviews)
- **Authentication**: Flask-Login

### 3.2. Frontend
- **Framework**: Bootstrap (HTML/CSS/JS)
- **Pages**:
  - **Homepage**: List of nearby jobs.
  - **Post Job**: Form to create a new job listing.
  - **Job Details**: View job details and apply.
  - **Dashboard**: User profile, active jobs, and messages.
  - **Chat**: Real-time messaging between users.

### 3.3. Database Schema
```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    role TEXT CHECK(role IN ('poster', 'handyman'))
);

CREATE TABLE jobs (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    budget REAL,
    location TEXT,
    status TEXT CHECK(status IN ('open', 'in_progress', 'completed')),
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE applications (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    message TEXT,
    status TEXT CHECK(status IN ('pending', 'accepted', 'rejected')),
    FOREIGN KEY (job_id) REFERENCES jobs (id),
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE messages (
    id TEXT PRIMARY KEY,
    sender_id TEXT NOT NULL,
    receiver_id TEXT NOT NULL,
    job_id TEXT,
    content TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users (id),
    FOREIGN KEY (receiver_id) REFERENCES users (id),
    FOREIGN KEY (job_id) REFERENCES jobs (id)
);

CREATE TABLE reviews (
    id TEXT PRIMARY KEY,
    reviewer_id TEXT NOT NULL,
    reviewee_id TEXT NOT NULL,
    job_id TEXT NOT NULL,
    rating INTEGER CHECK(rating BETWEEN 1 AND 5),
    comment TEXT,
    FOREIGN KEY (reviewer_id) REFERENCES users (id),
    FOREIGN KEY (reviewee_id) REFERENCES users (id),
    FOREIGN KEY (job_id) REFERENCES jobs (id)
);
```

### 3.4. Real-Time Chat
- **Approach**: Polling-based chat (for simplicity).
- **Fallback**: Mock data mode for offline testing.

## 4. Implementation
### 4.1. Backend Logic
```python
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import sqlite3
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret-key'

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize SQLite database
conn = sqlite3.connect('neighborhelp.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT,
        email TEXT UNIQUE,
        role TEXT
    )
''')
conn.commit()

# Routes
@app.route('/')
def homepage():
    cursor.execute("SELECT * FROM jobs WHERE status = 'open'")
    jobs = cursor.fetchall()
    return render_template('index.html', jobs=jobs)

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
```

### 4.2. Frontend Templates
- **Homepage (`templates/index.html`)**: List of nearby jobs.
- **Post Job (`templates/post_job.html`)**: Form to create a new job listing.
- **Job Details (`templates/job.html`)**: View job details and apply.
- **Dashboard (`templates/dashboard.html`)**: User profile, active jobs, and messages.
- **Chat (`templates/chat.html`)**: Real-time messaging.

## 5. Limitations
- **Real-Time Chat**: Uses polling instead of WebSockets.
- **Geolocation**: Mock data for testing (no GPS integration).
- **Payments**: No built-in payment processing.

## 6. Future Work
- **Mobile Apps**: iOS/Android support.
- **WebSockets**: Real-time chat with Socket.IO.
- **Geolocation**: GPS-based job filtering.
- **Payments**: Stripe/PayPal integration.