# CBT School

A simple **Computer-Based Testing (CBT)** web application for a Nigerian secondary
school. Built for non-technical teachers and students on low-end Android phones
and slow (3G) connections: server-rendered pages, minimal JavaScript, big buttons,
clear icons.

## Roles
- **Admin** – manages classes, subjects, and user accounts (teachers & students).
- **Teacher** – uploads lesson notes, creates exams, takes attendance, views results.
- **Student** – reads notes, takes exams, sees results instantly, views own attendance.

There is **no public sign-up** – the Admin creates all accounts.

## Tech stack
- Python + **Django 5** (server-rendered templates)
- **SQLite** database (single-school internal use)
- WhiteNoise for static files
- No frontend build step, minimal CSS/JS (fast on slow networks)

## Nigerian context
- Terms: **1st / 2nd / 3rd Term**
- Classes: **JSS1–JSS3, SS1–SS3**
- English only

## Local setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # optional: demo classes, subjects & accounts
python manage.py runserver
```
Open http://127.0.0.1:8000/

### Demo accounts (after `seed_demo`)
| Role    | Username  | Password    |
|---------|-----------|-------------|
| Admin   | admin     | password123 |
| Teacher | teacher1  | password123 |
| Student | student1  | password123 |

## Configuration
Copy `.env.example` to `.env` for production settings (secret key, allowed hosts,
SMTP email for password reset). By default, password-reset emails are printed to
the server console (`console.EmailBackend`).

## Build progress
- [x] **Phase 1 – Authentication & roles**: login by username/email, 3 roles,
  admin-managed accounts, classes/subjects, teaching assignments, password reset
  via email, role dashboards.
- [ ] Phase 2 – Lesson notes
- [ ] Phase 3 – Exams
- [ ] Phase 4 – Attendance
- [ ] Phase 5 – Dashboards (full)
