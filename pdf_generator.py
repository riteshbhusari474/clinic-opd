from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors


def _header(c, doctor, title, width, height):
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, height - 20 * mm, doctor.clinic_name or "Clinic")
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, height - 26 * mm, f"Dr. {doctor.name}  |  {doctor.qualification or ''}")
    c.drawString(20 * mm, height - 31 * mm, f"{doctor.specialization or ''}")
    c.drawString(20 * mm, height - 36 * mm, f"{doctor.address or ''}  |  {doctor.mobile or ''}")
    c.setStrokeColor(colors.black)
    c.line(20 * mm, height - 40 * mm, width - 20 * mm, height - 40 * mm)
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(width / 2, height - 48 * mm, title)
    return height - 56 * mm


def _patient_block(c, patient, visit, y, width):
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, y, f"Patient: {patient.name}")
    c.drawString(width - 70 * mm, y, f"Date: {visit.date.strftime('%d-%m-%Y')}")
    y -= 6 * mm
    c.drawString(20 * mm, y, f"Age/Gender: {patient.age or '-'} / {patient.gender or '-'}")
    c.drawString(width - 70 * mm, y, f"Mobile: {patient.mobile or '-'}")
    y -= 6 * mm
    if visit.weight:
        c.drawString(20 * mm, y, f"Weight: {visit.weight} kg")
        y -= 6 * mm
    y -= 4 * mm
    c.line(20 * mm, y, width - 20 * mm, y)
    return y - 8 * mm


def generate_prescription(doctor, patient, visit):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = _header(c, doctor, "PRESCRIPTION", width, height)
    y = _patient_block(c, patient, visit, y, width)

    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Complaint:")
    c.setFont("Helvetica", 10)
    c.drawString(50 * mm, y, visit.complaint or "-")
    y -= 8 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Diagnosis:")
    y -= 6 * mm
    c.setFont("Helvetica", 10)
    if visit.diagnoses:
        for d in visit.diagnoses:
            c.drawString(25 * mm, y, f"- {d.text}")
            y -= 5.5 * mm
    else:
        c.drawString(25 * mm, y, "-")
        y -= 5.5 * mm

    y -= 4 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20 * mm, y, "Rx")
    y -= 8 * mm
    c.setFont("Helvetica", 10)
    if visit.medications:
        for i, m in enumerate(visit.medications, 1):
            line = f"{i}. {m.name}"
            if m.dosage:
                line += f"  —  {m.dosage}"
            if m.duration:
                line += f"  x  {m.duration}"
            c.drawString(25 * mm, y, line)
            y -= 6 * mm
    else:
        c.drawString(25 * mm, y, "-")
        y -= 6 * mm

    y -= 6 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Advice:")
    c.setFont("Helvetica", 10)
    c.drawString(45 * mm, y, visit.advice or "-")

    c.setFont("Helvetica", 9)
    c.drawString(width - 70 * mm, 25 * mm, "_________________________")
    c.drawString(width - 68 * mm, 20 * mm, "Doctor's Signature")

    c.showPage()
    c.save()
    buf.seek(0)
    return buf


def generate_receipt(doctor, patient, visit, receipt_no):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = _header(c, doctor, "CONSULTATION RECEIPT", width, height)

    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, y, f"Receipt No: {receipt_no}")
    c.drawString(width - 70 * mm, y, f"Date: {visit.date.strftime('%d-%m-%Y')}")
    y -= 8 * mm
    c.drawString(20 * mm, y, f"Received from: {patient.name}")
    y -= 6 * mm
    c.drawString(20 * mm, y, f"Mobile: {patient.mobile or '-'}")
    y -= 12 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, "Towards: Consultation Fees")
    y -= 10 * mm
    c.setFont("Helvetica-Bold", 14)
    c.drawString(20 * mm, y, f"Amount: Rs. {visit.fees or 0:.2f}")
    y -= 8 * mm
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, y, f"Payment Mode: {visit.payment_mode or '-'}")

    c.setFont("Helvetica", 9)
    c.drawString(width - 70 * mm, 25 * mm, "_________________________")
    c.drawString(width - 68 * mm, 20 * mm, "Authorized Signature")

    c.showPage()
    c.save()
    buf.seek(0)
    return buf


def generate_certificate(doctor, patient, visit):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = _header(c, doctor, "MEDICAL CERTIFICATE", width, height)

    c.setFont("Helvetica", 11)
    text = (
        f"This is to certify that I have examined Mr./Ms. {patient.name}, "
        f"aged {patient.age or '-'} years, {patient.gender or ''}, "
        f"residing at {patient.address or '-'}, on {visit.date.strftime('%d-%m-%Y')}."
    )
    y = _wrap_text(c, text, 20 * mm, y, width - 40 * mm, 11)
    y -= 8 * mm

    if visit.certificate_reason:
        y = _wrap_text(
            c, f"Reason: {visit.certificate_reason}", 20 * mm, y, width - 40 * mm, 11
        )
        y -= 6 * mm
    if visit.certificate_details:
        y = _wrap_text(
            c, f"Details: {visit.certificate_details}", 20 * mm, y, width - 40 * mm, 11
        )
        y -= 6 * mm

    if visit.treatment_from and visit.treatment_to:
        y = _wrap_text(
            c,
            f"Advised rest / treatment from {visit.treatment_from.strftime('%d-%m-%Y')} "
            f"to {visit.treatment_to.strftime('%d-%m-%Y')}"
            + (f" ({visit.rest_days} days)" if visit.rest_days else ""),
            20 * mm,
            y,
            width - 40 * mm,
            11,
        )

    c.setFont("Helvetica", 9)
    c.drawString(width - 70 * mm, 25 * mm, "_________________________")
    c.drawString(width - 68 * mm, 20 * mm, "Doctor's Signature")

    c.showPage()
    c.save()
    buf.seek(0)
    return buf


def generate_doctor_report(doctor, patient, visit):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = _header(c, doctor, "DOCTOR REPORT", width, height)
    y = _patient_block(c, patient, visit, y, width)

    rows = [
        ("Complaint", visit.complaint or "-"),
        ("Diagnosis", ", ".join(d.text for d in visit.diagnoses) or "-"),
        ("Medication", ", ".join(m.name for m in visit.medications) or "-"),
        ("Advice", visit.advice or "-"),
        ("Fees", f"Rs. {visit.fees or 0:.2f} ({visit.payment_mode or '-'})"),
    ]
    c.setFont("Helvetica", 10)
    for label, value in rows:
        c.setFont("Helvetica-Bold", 10)
        c.drawString(20 * mm, y, f"{label}:")
        c.setFont("Helvetica", 10)
        y = _wrap_text(c, value, 55 * mm, y, width - 75 * mm, 10, first_line_only_indent=True)
        y -= 7 * mm

    c.showPage()
    c.save()
    buf.seek(0)
    return buf


def generate_summary_report(doctor, visits, from_date, to_date):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = _header(c, doctor, "PATIENT REPORT", width, height)

    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, y, f"From {from_date.strftime('%d-%m-%Y')} to {to_date.strftime('%d-%m-%Y')}")
    y -= 10 * mm

    c.setFont("Helvetica-Bold", 9)
    headers = ["Date", "Patient", "Mobile", "Fees", "Mode"]
    xpos = [20, 60, 110, 145, 170]
    for h, x in zip(headers, xpos):
        c.drawString(x * mm, y, h)
    y -= 5 * mm
    c.line(20 * mm, y, width - 20 * mm, y)
    y -= 5 * mm

    c.setFont("Helvetica", 9)
    total_fees = 0
    for v in visits:
        if y < 25 * mm:
            c.showPage()
            y = height - 25 * mm
        c.drawString(20 * mm, y, v.date.strftime("%d-%m-%Y"))
        c.drawString(60 * mm, y, v.patient.name[:22])
        c.drawString(110 * mm, y, v.patient.mobile or "-")
        c.drawString(145 * mm, y, f"{v.fees or 0:.2f}")
        c.drawString(170 * mm, y, v.payment_mode or "-")
        total_fees += v.fees or 0
        y -= 6 * mm

    y -= 4 * mm
    c.line(20 * mm, y, width - 20 * mm, y)
    y -= 8 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, f"Total Patients: {len(visits)}")
    c.drawString(110 * mm, y, f"Total Fees Collected: Rs. {total_fees:.2f}")

    c.showPage()
    c.save()
    buf.seek(0)
    return buf


def _wrap_text(c, text, x, y, max_width, font_size, first_line_only_indent=False):
    c.setFont("Helvetica", font_size)
    words = text.split(" ")
    line = ""
    first = True
    for w in words:
        test = (line + " " + w).strip()
        if c.stringWidth(test, "Helvetica", font_size) > max_width and line:
            c.drawString(x, y, line)
            y -= (font_size + 3)
            line = w
            first = False
        else:
            line = test
    if line:
        c.drawString(x, y, line)
    return y
