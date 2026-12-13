# SmartHire AI (core version)
Recruiter accounts, jobs, PDF/DOCX upload, explainable rule-based matching, review stages, optional status email, password reset, light/dark theme.

## Run (Python 3.12)
    python -m venv venv
    venv\Scripts\activate          # Windows
    source venv/bin/activate       # macOS/Linux
    pip install -r requirements.txt
    copy .env.example .env         # macOS/Linux: cp .env.example .env
    python manage.py makemigrations core
    python manage.py migrate
    python manage.py test core
    python manage.py createsuperuser
    python manage.py runserver
Open http://127.0.0.1:8000

## Configuration
- PostgreSQL: run `CREATE DATABASE smarthire;`, then set DB_NAME=smarthire and DB_PASSWORD in .env. Without DB_NAME, SQLite is used.
- Email: set the EMAIL_* values (SMTP with TLS). Without them, emails print in the terminal.
- No external API keys are needed. Bootstrap loads from a CDN.

## Deployment (not yet tested)
Set DEBUG=0, a strong SECRET_KEY, ALLOWED_HOSTS and PostgreSQL. Serve config.wsgi with a WSGI server over HTTPS, run `collectstatic`, and serve /static/ from the web server (needed for Django admin).

## Not included
OpenAI analysis, spaCy and semantic similarity, REST API and JWT, real-time notifications, email verification, charts, CSV/PDF export, candidate portal, Docker.
