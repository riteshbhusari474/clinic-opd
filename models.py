from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    clinic_name = db.Column(db.String(120))
    mobile = db.Column(db.String(20))
    address = db.Column(db.String(255))
    qualification = db.Column(db.String(120))
    specialization = db.Column(db.String(120))
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(20), index=True)
    address = db.Column(db.String(255))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    visits = db.relationship(
        "Visit", backref="patient", lazy=True, order_by="desc(Visit.date)"
    )


class Visit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patient.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    weight = db.Column(db.Float)
    complaint = db.Column(db.Text)
    advice = db.Column(db.Text)
    fees = db.Column(db.Float, default=0)
    payment_mode = db.Column(db.String(20), default="Cash")
    certificate_reason = db.Column(db.String(255))
    certificate_details = db.Column(db.Text)
    treatment_from = db.Column(db.Date)
    treatment_to = db.Column(db.Date)
    rest_days = db.Column(db.Integer)

    diagnoses = db.relationship(
        "Diagnosis", backref="visit", lazy=True, cascade="all, delete-orphan"
    )
    medications = db.relationship(
        "Medication", backref="visit", lazy=True, cascade="all, delete-orphan"
    )


class Diagnosis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey("visit.id"), nullable=False)
    text = db.Column(db.String(255), nullable=False)


class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey("visit.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    dosage = db.Column(db.String(120))
    duration = db.Column(db.String(120))
