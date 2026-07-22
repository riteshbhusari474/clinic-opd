import os
from datetime import datetime, date
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for, session, send_file, flash
)

from models import db, Doctor, Patient, Visit, Diagnosis, Medication
import pdf_generator as pdfgen

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "clinic.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


def parse_date(s, fallback=None):
    if not s:
        return fallback
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        return fallback


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("doctor_id"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def current_doctor():
    did = session.get("doctor_id")
    return Doctor.query.get(did) if did else None


@app.route("/")
def index():
    if session.get("doctor_id"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f = request.form
        if not f.get("username") or not f.get("password"):
            flash("Username and password are required.")
            return render_template("register.html")
        existing = Doctor.query.filter_by(username=f.get("username", "").strip()).first()
        if existing:
            flash("That username is already taken. Please choose another.")
            return render_template("register.html")
        doctor = Doctor(
            name=f.get("name", "").strip(),
            clinic_name=f.get("clinic_name", "").strip(),
            mobile=f.get("mobile", "").strip(),
            address=f.get("address", "").strip(),
            qualification=f.get("qualification", "").strip(),
            specialization=f.get("specialization", "").strip(),
            username=f.get("username", "").strip(),
        )
        doctor.set_password(f.get("password"))
        db.session.add(doctor)
        db.session.commit()
        session["doctor_id"] = doctor.id
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        doctor = Doctor.query.filter_by(username=username).first()
        if doctor and doctor.check_password(password):
            session["doctor_id"] = doctor.id
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    doctor = current_doctor()
    total_patients = Patient.query.count()
    today_visits = Visit.query.filter(Visit.date == date.today()).count()
    return render_template(
        "dashboard.html", doctor=doctor, total_patients=total_patients, today_visits=today_visits
    )


@app.route("/patient/new", methods=["GET", "POST"])
@login_required
def patient_new():
    doctor = current_doctor()
    prefill = None
    mobile = request.args.get("mobile", "").strip()
    if mobile:
        prefill = Patient.query.filter_by(mobile=mobile).first()

    if request.method == "POST":
        f = request.form
        mobile_in = f.get("mobile", "").strip()
        patient = Patient.query.filter_by(mobile=mobile_in).first() if mobile_in else None
        if not patient:
            patient = Patient(name="", mobile=mobile_in)
            db.session.add(patient)

        patient.name = f.get("name", "").strip()
        patient.address = f.get("address", "").strip()
        patient.age = int(f.get("age")) if f.get("age") else None
        patient.gender = f.get("gender", "").strip()

        visit = Visit(
            patient=patient,
            date=parse_date(f.get("date"), date.today()),
            weight=float(f.get("weight")) if f.get("weight") else None,
            complaint=f.get("complaint", "").strip(),
            advice=f.get("advice", "").strip(),
            fees=float(f.get("fees")) if f.get("fees") else 0,
            payment_mode=f.get("payment_mode", "Cash"),
            certificate_reason=f.get("certificate_reason", "").strip(),
            certificate_details=f.get("certificate_details", "").strip(),
            treatment_from=parse_date(f.get("treatment_from")),
            treatment_to=parse_date(f.get("treatment_to")),
            rest_days=int(f.get("rest_days")) if f.get("rest_days") else None,
        )

        for diag_text in f.getlist("diagnosis[]"):
            diag_text = diag_text.strip()
            if diag_text:
                visit.diagnoses.append(Diagnosis(text=diag_text))

        med_names = f.getlist("med_name[]")
        med_doses = f.getlist("med_dose[]")
        med_durations = f.getlist("med_duration[]")
        for name, dose, duration in zip(med_names, med_doses, med_durations):
            if name.strip():
                visit.medications.append(
                    Medication(name=name.strip(), dosage=dose.strip(), duration=duration.strip())
                )

        db.session.add(visit)
        db.session.commit()
        return redirect(url_for("visit_actions", visit_id=visit.id))

    return render_template(
        "patient_form.html", doctor=doctor, prefill=prefill, today=date.today().isoformat()
    )


@app.route("/visit/<int:visit_id>/actions")
@login_required
def visit_actions(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    return render_template("visit_actions.html", visit=visit, patient=visit.patient)


@app.route("/patient/search", methods=["GET", "POST"])
@login_required
def patient_search():
    results = None
    if request.method == "POST":
        mobile = request.form.get("mobile", "").strip()
        results = Patient.query.filter(Patient.mobile.like(f"%{mobile}%")).all()
    return render_template("search.html", results=results)


@app.route("/patient/<int:patient_id>/history")
@login_required
def patient_history(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return render_template("patient_history.html", patient=patient)


@app.route("/reports", methods=["GET", "POST"])
@login_required
def reports():
    visits = None
    from_date = to_date = None
    if request.method == "POST":
        from_date = parse_date(request.form.get("from_date"))
        to_date = parse_date(request.form.get("to_date"))
        q = Visit.query
        if from_date:
            q = q.filter(Visit.date >= from_date)
        if to_date:
            q = q.filter(Visit.date <= to_date)
        visits = q.order_by(Visit.date.desc()).all()
    return render_template(
        "reports.html", visits=visits, from_date=from_date, to_date=to_date
    )


@app.route("/reports/pdf")
@login_required
def reports_pdf():
    doctor = current_doctor()
    from_date = parse_date(request.args.get("from_date"), date.today())
    to_date = parse_date(request.args.get("to_date"), date.today())
    visits = (
        Visit.query.filter(Visit.date >= from_date, Visit.date <= to_date)
        .order_by(Visit.date.asc())
        .all()
    )
    buf = pdfgen.generate_summary_report(doctor, visits, from_date, to_date)
    download = request.args.get("download") == "1"
    return send_file(
        buf, mimetype="application/pdf", as_attachment=download,
        download_name=f"report_{from_date}_{to_date}.pdf"
    )


@app.route("/reports/print")
@login_required
def reports_print():
    from_date = request.args.get("from_date", date.today().isoformat())
    to_date = request.args.get("to_date", date.today().isoformat())
    pdf_url = url_for("reports_pdf", from_date=from_date, to_date=to_date)
    return render_template("print_wrapper.html", pdf_url=pdf_url)


@app.route("/visit/<int:visit_id>/prescription.pdf")
@login_required
def prescription_pdf(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    buf = pdfgen.generate_prescription(current_doctor(), visit.patient, visit)
    download = request.args.get("download") == "1"
    return send_file(
        buf, mimetype="application/pdf", as_attachment=download,
        download_name=f"prescription_{visit.patient.name}_{visit.date}.pdf"
    )


@app.route("/visit/<int:visit_id>/receipt.pdf")
@login_required
def receipt_pdf(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    buf = pdfgen.generate_receipt(current_doctor(), visit.patient, visit, receipt_no=f"R-{visit.id:05d}")
    download = request.args.get("download") == "1"
    return send_file(
        buf, mimetype="application/pdf", as_attachment=download,
        download_name=f"receipt_{visit.patient.name}_{visit.date}.pdf"
    )


@app.route("/visit/<int:visit_id>/certificate.pdf")
@login_required
def certificate_pdf(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    buf = pdfgen.generate_certificate(current_doctor(), visit.patient, visit)
    download = request.args.get("download") == "1"
    return send_file(
        buf, mimetype="application/pdf", as_attachment=download,
        download_name=f"certificate_{visit.patient.name}_{visit.date}.pdf"
    )


@app.route("/visit/<int:visit_id>/doctor_report.pdf")
@login_required
def doctor_report_pdf(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    buf = pdfgen.generate_doctor_report(current_doctor(), visit.patient, visit)
    download = request.args.get("download") == "1"
    return send_file(
        buf, mimetype="application/pdf", as_attachment=download,
        download_name=f"doctor_report_{visit.patient.name}_{visit.date}.pdf"
    )


@app.route("/visit/<int:visit_id>/<doc_type>/print")
@login_required
def visit_doc_print(visit_id, doc_type):
    endpoint_map = {
        "prescription": "prescription_pdf",
        "receipt": "receipt_pdf",
        "certificate": "certificate_pdf",
        "doctor_report": "doctor_report_pdf",
    }
    if doc_type not in endpoint_map:
        return "Unknown document type", 404
    pdf_url = url_for(endpoint_map[doc_type], visit_id=visit_id)
    return render_template("print_wrapper.html", pdf_url=pdf_url)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
