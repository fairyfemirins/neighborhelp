# NeighborHelp

**NeighborHelp** is a hyper-local marketplace for odd jobs, repairs, and neighborhood help. Connect with trusted neighbors and skilled handymen for reasonable fees.

## Features
- **Post Jobs**: Describe the task (e.g., "Fix a leaky faucet") and set a budget.
- **Browse Listings**: View nearby jobs and apply to complete them.
- **User Profiles**: Build trust with ratings and reviews.
- **Real-Time Chat**: Communicate with job posters and applicants.
- **Mock Data Mode**: Test the app offline with mock data.

## Technical Architecture
- **Backend**: Python + Flask
- **Database**: SQLite
- **Frontend**: Bootstrap
- **Authentication**: Flask-Login

## Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/fairyfemirins/neighborhelp.git
   cd neighborhelp
   ```
2. Set up a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # OR
   venv\Scripts\activate  # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open `http://localhost:5000` in your browser.

## License
MIT