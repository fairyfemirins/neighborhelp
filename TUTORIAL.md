# NeighborHelp - Tutorial

This tutorial guides you through setting up and using **NeighborHelp**, a hyper-local marketplace for odd jobs, repairs, and neighborhood help.

## Prerequisites
- Python 3.6+
- Flask (preinstalled or install via `pip install flask flask-login`)
- SQLite (preinstalled with Python)

## Setup
1. **Clone the repository** (or download the source code):
   ```bash
   git clone https://github.com/fairyfemirins/neighborhelp.git
   cd neighborhelp
   ```

2. **Run the app**:
   ```bash
   python app.py
   ```

3. **Open the app**:
   - Visit `http://localhost:5000` in your browser.

## Features
### 1. User Authentication
- **Login**: Use the mock credentials:
  - **Poster**: `poster1` / `password`
  - **Handyman**: `handyman1` / `password`
- **Logout**: Click "Logout" in the navigation bar.

### 2. Post a Job
1. Click "Post a Job" on the homepage.
2. Fill in the job details (title, description, budget, location).
3. Click "Post Job".

### 3. Browse Jobs
- View all open jobs on the homepage.
- Click "View Details" to see more information about a job.

### 4. Apply for a Job
1. Click "View Details" on a job listing.
2. Fill in your application message.
3. Click "Submit Application".

### 5. Dashboard
- **Posters**: View your posted jobs and applications.
- **Handymen**: View your applications.

### 6. Real-Time Chat
- **Not yet implemented**: This feature is planned for future releases.

## How It Works
- **Database**: SQLite stores users, jobs, applications, and messages.
- **Authentication**: Flask-Login manages user sessions.
- **Mock Data**: The app includes mock data for testing.

## Limitations
- **Real-Time Chat**: Uses polling instead of WebSockets.
- **Geolocation**: Mock data for testing (no GPS integration).
- **Payments**: No built-in payment processing.

## Future Enhancements
- **Mobile Apps**: iOS/Android support.
- **WebSockets**: Real-time chat with Socket.IO.
- **Geolocation**: GPS-based job filtering.
- **Payments**: Stripe/PayPal integration.