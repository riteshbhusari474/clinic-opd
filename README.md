# Clinic / OPD Software (Flask + SQLite)

A web-based clinic management system: doctor login, patient registration,
multi-diagnosis / multi-medicine visits, PDF prescription/receipt/certificate/
doctor-report printing, and date-range patient reports.

## Project structure

```
clinic_opd/
  app.py              Flask routes
  models.py           SQLAlchemy models (Doctor, Patient, Visit, Diagnosis, Medication)
  pdf_generator.py     PDF generation (reportlab)
  seed_data.py         Optional demo data script
  requirements.txt
  Procfile             For Render/Heroku-style deployment
  templates/           Jinja2 HTML templates
  static/style.css
```

## Run locally

```bash
cd clinic_opd
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py
```

Visit `http://127.0.0.1:5000` — first run takes you to **doctor registration**
(only shown once). After that, you'll always land on **login**.

Optional: after registering, seed some demo patients so reports/search have
data to show:

```bash
python seed_data.py
```

## Deploying online (Render — free tier friendly)

SQLite is a single file, and most free serverless hosts (like Vercel) wipe
the filesystem on every request, so **use Render or Railway** (persistent
containers) rather than a serverless platform for this app.

1. Push this folder to a GitHub repo.
2. On [render.com](https://render.com) → **New + → Web Service** → connect
   your repo.
3. Settings:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
   - **Environment variable:** `SECRET_KEY` = any random string
4. Render gives your app a URL like `https://your-app.onrender.com` —
   note that on the **free tier, the filesystem (and so your SQLite data)
   resets on redeploy/restart**. For a real submission demo this is usually
   fine; for anything you want to persist long-term, upgrade to a paid
   instance with a persistent disk, or swap SQLite for Render's free
   managed Postgres (change `SQLALCHEMY_DATABASE_URI` accordingly — the
   SQLAlchemy models don't need to change).

## Notes on data

No external dataset is required — this is a transactional app, not a
machine-learning project. All data comes from real usage (the doctor
entering patients). `seed_data.py` only exists to make your demo/screenshots
look populated; delete `clinic.db` and skip it for a clean submission.

## Disclaimer

This is a student/mini-project prototype. It has no encryption at rest,
no audit logging, and a single shared doctor login — it is **not** suitable
for real patient data without significant hardening (proper auth, HTTPS,
encrypted storage, backups, access controls).
