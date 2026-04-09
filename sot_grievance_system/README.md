# SOT Student Grievance System

A full-stack web application designed for students to securely submit grievances to the administration, track status, and receive real-time feedback. Designed with a premium, responsive dynamic aesthetic.

## Technology Stack
- **Backend**: Python Flask, Flask-SQLAlchemy, Werkzeug
- **Database**: SQLite3
- **Frontend**: HTML5, custom CSS with Bootstrap 5 framework, minimal Vanilla JS for UI interactivity.

## Features
- Premium Glassmorphism UI
- Secure Student Registration & Authentication
- Admin Module with Status Tracking (Pending, In Progress, Resolved)
- Real time grievance overview and resolution updates
- Interactive dynamic animations

## Setup Instructions

1. Ensure Python is installed on your machine.
2. In the project root, open your terminal.
3. (Optional but recommended) activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On Mac/Linux
   source venv/bin/activate
   ```
4. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the application:
   ```bash
   python app.py
   ```
   *Note: On the first run, the database internal file `app.db` will be initialized and a master admin will be inserted into the system.*

## Default Credentials
- **Student**: Head over to http://127.0.0.1:5000/register to create test accounts!
- **Admin Username**: `admin`
- **Admin Password**: `admin123`
