# MediMate

A simple Flask app for the MediMate internship project.

## Setup

1. Open the project folder in the terminal.
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Initialize the database:
   ```powershell
   python -m flask --app app.py initdb
   ```
4. Run the app:
   ```powershell
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.

## What is included

- User registration and login
- Profile update page
- Address management
- Feedback submission
- Complaint submission with optional photo upload
- Category management
- Admin-style dashboard

## Notes

- The database file is created in the project folder after running `initdb`.
- Do not commit the database file to GitHub.
