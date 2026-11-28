# Student Management System

A compact Student Management System built using Python and Django.

## Main features
- Dashboard showing total student count
- Add student details
- View student records
- Edit student records
- Delete student records
- Search by name, roll number, email or department
- SQLite database (created automatically)

## Technologies
- Python
- Django
- SQLite
- HTML and CSS

## Run the project

1. Install Python 3.10 or newer.
2. Open a terminal inside this folder.
3. Install Django:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the project:

   ```bash
   python app.py runserver
   ```

5. Open http://127.0.0.1:8000/ in your browser.

## GitHub upload

1. Create a new repository named `student-management-system`.
2. Click **Add file → Upload files**.
3. Upload these four files: `README.md`, `app.py`, `student_model.py`, and `requirements.txt`.
4. Click **Commit changes**.

This is a compact learning/demo project. Before public production use, configure a secure secret key, set DEBUG=False, configure allowed hosts, and add authentication/authorization.
