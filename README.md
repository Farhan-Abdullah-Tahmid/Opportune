# Opportune17A - Unified Opportunity & Competition Flask App (Ready-to-run)

This is a minimal, ready-to-run Flask application that merges **Project 17A** (competitions & skills) with **Opportune** (job portal).
It uses **SQLite by default** for easy local testing. Instructions to switch to MySQL are included below.

## Quick run (SQLite, recommended for testing)

1. Make sure Python 3.11+ is installed.
2. Open a terminal and navigate to the project folder:
   ```bash
   cd Opportune17A
   ```
3. Create and activate a virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate   # mac/linux
   # venv\Scripts\activate  # Windows
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Initialize the database and create an admin user:
   ```bash
   python init_db.py
   ```
   This creates an admin user:
   - email: admin@example.com
   - password: adminpass

6. Run the app:
   ```bash
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

## Provided features
- User registration/login (Flask-Login)
- Admin flag for admin panel (create opportunities & competitions)
- Profile page showing matched opportunities based on user skills
- Simple competition pages and submission placeholder
- SQLite by default, easy to switch to MySQL via environment variable

## To use MySQL (optional)
1. Install MySQL and create a database (e.g., `opportune_db`).
2. Install MySQL driver:
   ```bash
   pip install mysql-connector-python
   ```
3. Set environment variable `DATABASE_URL` to:
   ```
   mysql+mysqlconnector://username:password@localhost/opportune_db
   ```
   Example (Linux/mac):
   ```bash
   export DATABASE_URL='mysql+mysqlconnector://root:secret@localhost/opportune_db'
   ```
4. Then run `python init_db.py` and `python app.py` as above.

## Notes
- This is a minimal educational scaffold. For production, add CSRF protection, input validation, file uploads, better password policies, and deploy behind a WSGI server.
