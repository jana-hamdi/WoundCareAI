from flask import Blueprint

doctor = Blueprint("doctor", __name__, url_prefix="/doctor")


@doctor.route("/")
def dashboard():
    return "Doctor Dashboard"


@doctor.route("/patients")
def patient_list():
    return "Doctor Patient List"


@doctor.route("/patients/<int:patient_id>")
def patient_details(patient_id):
    return f"Patient ID: {patient_id}"


@doctor.route("/wounds/<int:wound_id>/visits")
def wound_visits(wound_id):
    return f"Visit history for wound: {wound_id}"


@doctor.route("/visits/<int:visit_id>")
def visit_details(visit_id):
    return f"Visit Details: {visit_id}"


@doctor.route("/visits/<int:visit_id>/notes")
def visit_notes(visit_id):
    return f"Doctor notes for visit: {visit_id}"


@doctor.route("/wounds/<int:wound_id>/progress")
def wound_progress(wound_id):
    return f"Progress comparison for wound: {wound_id}"


@doctor.route("/visits/<int:visit_id>/measurements")
def visit_measurements(visit_id):
    return f"Manual measurements for visit: {visit_id}"