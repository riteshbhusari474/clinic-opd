"""
Run this once after registering your doctor account to populate a few
demo patients and visits for testing/demo purposes.

Usage:
    python seed_data.py
"""
import random
from datetime import date, timedelta
from app import app
from models import db, Doctor, Patient, Visit, Diagnosis, Medication

NAMES = [
    "Rohan Sharma", "Priya Patel", "Amit Joshi", "Sneha Kulkarni",
    "Vikram Rao", "Anjali Deshpande", "Karan Mehta", "Neha Gupta",
    "Suresh Iyer", "Pooja Nair",
]
DIAGNOSES = ["Common Cold", "Hypertension", "Migraine", "Acid Reflux", "Type 2 Diabetes"]
MEDICINES = [("Paracetamol", "500mg", "3 days"), ("Amlodipine", "5mg", "30 days"),
             ("Cetirizine", "10mg", "5 days"), ("Metformin", "500mg", "30 days")]

with app.app_context():
    doctor = Doctor.query.first()
    if not doctor:
        print("No doctor found. Register a doctor first by running the app and visiting /register.")
        raise SystemExit(1)

    for i, name in enumerate(NAMES):
        mobile = f"98765{10000 + i}"
        patient = Patient.query.filter_by(mobile=mobile).first()
        if not patient:
            patient = Patient(
                name=name, mobile=mobile,
                address=f"{i+1} MG Road, Pune", age=random.randint(20, 65),
                gender=random.choice(["Male", "Female"]),
            )
            db.session.add(patient)

        visit = Visit(
            patient=patient,
            date=date.today() - timedelta(days=random.randint(0, 60)),
            weight=round(random.uniform(50, 85), 1),
            complaint=random.choice(["Fever", "Headache", "Stomach pain", "Fatigue"]),
            advice="Rest and hydration advised.",
            fees=random.choice([200, 300, 500]),
            payment_mode=random.choice(["Cash", "UPI", "Card"]),
        )
        visit.diagnoses.append(Diagnosis(text=random.choice(DIAGNOSES)))
        med = random.choice(MEDICINES)
        visit.medications.append(Medication(name=med[0], dosage=med[1], duration=med[2]))
        db.session.add(visit)

    db.session.commit()
    print(f"Seeded {len(NAMES)} demo patients with visit history.")
