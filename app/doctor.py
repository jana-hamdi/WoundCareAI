from flask import Blueprint, jsonify, abort, request
from flask_login import current_user
from .decorators import doctor_required
from .database import get_db
import math
import json

doctor = Blueprint("doctor", __name__, url_prefix="/doctor")

def get_assigned_wound(db, wound_id, doctor_id):
    return db.execute(
        """
        SELECT wounds.wound_id
        FROM wounds
        INNER JOIN doctor_patient
            ON wounds.patient_id = doctor_patient.patient_id
        WHERE wounds.wound_id = ?
        AND doctor_patient.doctor_id = ?
        """,
        (wound_id, doctor_id),
    ).fetchone()


@doctor.route("/")
@doctor_required
def dashboard():
    return "Doctor Dashboard"


@doctor.route("/patients")
@doctor_required
def patient_list():
    db = get_db()

    doctor_id = int(current_user.id.split(":")[1])

    patients = db.execute(
        """
        SELECT
            patients.patient_id,
            patients.name,
            patients.email,
            patients.phone
        FROM patients
        INNER JOIN doctor_patient
            ON patients.patient_id = doctor_patient.patient_id
        WHERE doctor_patient.doctor_id = ?
        ORDER BY patients.name
        """,
        (doctor_id,),
    ).fetchall()

    return jsonify([
        {
            "patient_id": patient["patient_id"],
            "name": patient["name"],
            "email": patient["email"],
            "phone": patient["phone"],
        }
        for patient in patients
    ])


@doctor.route("/patients/<int:patient_id>")
@doctor_required
def patient_details(patient_id):

    db = get_db()

    patient = db.execute(
        """
        SELECT
            patients.patient_id,
            patients.name,
            patients.email,
            patients.phone
        FROM patients
        INNER JOIN doctor_patient
            ON patients.patient_id = doctor_patient.patient_id
        WHERE doctor_patient.doctor_id = ?
        AND patients.patient_id = ?
        """,
        (int(current_user.id.split(":")[1]), patient_id),
    ).fetchone()

    if patient is None:
        abort(404)

    return jsonify({
        "patient_id": patient["patient_id"],
        "name": patient["name"],
        "email": patient["email"],
        "phone": patient["phone"],
    })


@doctor.route("/wounds/<int:wound_id>/visits")
@doctor_required
def wound_visits(wound_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])
    visits = db.execute(
        """
        SELECT
            visits.visit_id,
            visits.wound_id,
            visits.visit_date,
            visits.capture_method,
            visits.calibration_method,
            visits.calibration_status,
            visits.clinic_calibration_id,
            visits.pixel_area,
            visits.area_cm2,
            visits.color_distribution
        FROM visits
        INNER JOIN wounds
            ON visits.wound_id = wounds.wound_id
        INNER JOIN doctor_patient
            ON wounds.patient_id = doctor_patient.patient_id
        WHERE doctor_patient.doctor_id = ?
        AND wounds.wound_id = ?
        ORDER BY visits.visit_date DESC
        """,
        (doctor_id, wound_id),
    ).fetchall()

    if not visits:
       abort(404)

    return jsonify([
        {
            "visit_id": visit["visit_id"],
            "wound_id": visit["wound_id"],
            "visit_date": visit["visit_date"],
            "capture_method": visit["capture_method"],
            "calibration_method": visit["calibration_method"],
            "calibration_status": visit["calibration_status"],
            "clinic_calibration_id": visit["clinic_calibration_id"],
            "pixel_area": visit["pixel_area"],
            "area_cm2": visit["area_cm2"],
            "color_distribution": visit["color_distribution"],
        }
        for visit in visits
    ])



@doctor.route("/visits/<int:visit_id>")
@doctor_required
def visit_details(visit_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])

    visit = db.execute(
        """
        SELECT
            visits.visit_id,
            visits.wound_id,
            visits.visit_date,
            visits.capture_method,
            visits.calibration_method,
            visits.calibration_status,
            visits.clinic_calibration_id,
            visits.original_image_path,
            visits.mask_path,
            visits.overlay_path,
            visits.pixel_area,
            visits.area_cm2,
            visits.color_distribution,
            visits.doctor_notes,
            wounds.body_location
        FROM visits
        INNER JOIN wounds
            ON visits.wound_id = wounds.wound_id
        INNER JOIN doctor_patient
            ON wounds.patient_id = doctor_patient.patient_id
        WHERE doctor_patient.doctor_id = ?
        AND visits.visit_id = ?
        """,
        (doctor_id, visit_id),
    ).fetchone()

    if visit is None:
        abort(404)

    return jsonify({
        "visit_id": visit["visit_id"],
        "wound_id": visit["wound_id"],
        "body_location": visit["body_location"],
        "visit_date": visit["visit_date"],
        "capture_method": visit["capture_method"],
        "calibration_method": visit["calibration_method"],
        "calibration_status": visit["calibration_status"],
        "clinic_calibration_id": visit["clinic_calibration_id"],
        "original_image_path": visit["original_image_path"],
        "mask_path": visit["mask_path"],
        "overlay_path": visit["overlay_path"],
        "pixel_area": visit["pixel_area"],
        "area_cm2": visit["area_cm2"],
        "color_distribution": visit["color_distribution"],
        "doctor_notes": visit["doctor_notes"],
    })



@doctor.route("/visits/<int:visit_id>/notes", methods=["GET", "PUT"])
@doctor_required
def visit_notes(visit_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])

    visit = db.execute(
        """
        SELECT visits.visit_id, visits.doctor_notes
        FROM visits
        INNER JOIN wounds
            ON visits.wound_id = wounds.wound_id
        INNER JOIN doctor_patient
            ON wounds.patient_id = doctor_patient.patient_id
        WHERE doctor_patient.doctor_id = ?
        AND visits.visit_id = ?
        """,
        (doctor_id, visit_id),
    ).fetchone()

    if visit is None:
        abort(404)

    if request.method == "GET":
        return jsonify({
            "visit_id": visit["visit_id"],
            "doctor_notes": visit["doctor_notes"],
        })

    data = request.get_json()

    if not data or not isinstance(data.get("notes"), str):
        return jsonify({"error": "Notes must be provided as text"}), 400

    db.execute(
        "UPDATE visits SET doctor_notes = ? WHERE visit_id = ?",
        (data["notes"], visit_id),
    )
    db.commit()

    return jsonify({
        "message": "Notes saved successfully",
        "visit_id": visit_id,
        "doctor_notes": data["notes"],
    }), 200



@doctor.route("/wounds/<int:wound_id>/progress")
@doctor_required
def wound_progress(wound_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])

    # Verify wound access, even when it has no visits.
    wound = get_assigned_wound(db, wound_id, doctor_id)

    if wound is None:
        abort(404)

    visits = db.execute(
        """
        SELECT
            visit_id,
            visit_date,
            capture_method,
            calibration_method,
            calibration_status,
            clinic_calibration_id,
            pixel_area,
            area_cm2
        FROM visits
        WHERE wound_id = ?
        ORDER BY visit_date ASC, visit_id ASC
        """,
        (wound_id,),
    ).fetchall()

    result = []

    for visit in visits:
        if (
            visit["capture_method"] == "clinic"
            and visit["calibration_method"] == "doctor_measurement"
            and visit["clinic_calibration_id"] is not None
        ):
            comparison_group = (
                f"clinic:{visit['clinic_calibration_id']}"
            )

        elif (
            visit["capture_method"] == "home"
            and visit["calibration_method"] == "coin"
        ):
            comparison_group = "home:coin"

        else:
            comparison_group = None

        result.append({
            "visit_id": visit["visit_id"],
            "visit_date": visit["visit_date"],
            "capture_method": visit["capture_method"],
            "calibration_method": visit["calibration_method"],
            "calibration_status": visit["calibration_status"],
            "pixel_area": visit["pixel_area"],
            "area_cm2": visit["area_cm2"],
            "comparison_group": comparison_group,
            "can_compare": (
                comparison_group is not None
                and visit["area_cm2"] is not None
                and visit["calibration_status"] == "approximate"
            ),
        })

    return jsonify(result)




@doctor.route("/visits/<int:visit_id>/measurements")
@doctor_required
def visit_measurements(visit_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])

    visit = db.execute(
        """
        SELECT
            visits.visit_id,
            visits.wound_id,
            visits.capture_method,
            visits.calibration_method,
            visits.calibration_status,
            calibration_profiles.calibration_id,
            calibration_profiles.reference_length_cm,
            calibration_profiles.reference_width_cm,
            calibration_profiles.pixels_per_cm_x,
            calibration_profiles.pixels_per_cm_y,
            calibration_profiles.created_at
        FROM visits
        INNER JOIN wounds
            ON visits.wound_id = wounds.wound_id
        INNER JOIN doctor_patient
            ON wounds.patient_id = doctor_patient.patient_id
        LEFT JOIN calibration_profiles
            ON visits.clinic_calibration_id = calibration_profiles.calibration_id
        WHERE doctor_patient.doctor_id = ?
        AND visits.visit_id = ?
        """,
        (doctor_id, visit_id),
    ).fetchone()

    if visit is None:
        abort(404)

    return jsonify({
        "visit_id": visit["visit_id"],
        "wound_id": visit["wound_id"],
        "capture_method": visit["capture_method"],
        "calibration_method": visit["calibration_method"],
        "calibration_status": visit["calibration_status"],
        "calibration": None if visit["calibration_id"] is None else {
            "calibration_id": visit["calibration_id"],
            "reference_length_cm": visit["reference_length_cm"],
            "reference_width_cm": visit["reference_width_cm"],
            "pixels_per_cm_x": visit["pixels_per_cm_x"],
            "pixels_per_cm_y": visit["pixels_per_cm_y"],
            "created_at": visit["created_at"],
        }
    })

@doctor.route("/wounds/<int:wound_id>/visits", methods=["POST"])
@doctor_required
def create_visit(wound_id):
    db = get_db()
    doctor_id = int(current_user.id.split(":")[1])

    # Verify that the wound belongs to an assigned patient.
    wound = get_assigned_wound(db, wound_id, doctor_id)

    if wound is None:
        abort(404)

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({"error": "JSON data is required"}), 400

    capture_method = data.get("capture_method")
    original_image_path = data.get("original_image_path")
    analysis = data.get("analysis")

    if capture_method not in ("clinic", "home"):
        return jsonify({"error": "Invalid capture_method"}), 400

    if not isinstance(original_image_path, str) or not original_image_path.strip():
        return jsonify({"error": "original_image_path is required"}), 400

    if not isinstance(analysis, dict):
        return jsonify({"error": "AI analysis result is required"}), 400

    pixel_area = analysis.get("pixel_area")

    if (
        isinstance(pixel_area, bool)
        or not isinstance(pixel_area, int)
        or pixel_area < 0
    ):
        return jsonify({"error": "AI pixel_area must be a non-negative integer"}), 400

    calibration_id = None
    area_cm2 = analysis.get("area_cm2")
    calibration_method = analysis.get("calibration_method")
    calibration_status = analysis.get("calibration_status")

    try:
        if capture_method == "clinic":
            # Reuse the existing calibration for all later clinic visits.
            profile = db.execute(
                """
                SELECT *
                FROM calibration_profiles
                WHERE wound_id = ? AND is_active = 1
                """,
                (wound_id,),
            ).fetchone()

            if profile is not None:
                calibration_id = profile["calibration_id"]
                calibration_method = "doctor_measurement"
                calibration_status = profile["calibration_status"]

                area_cm2 = pixel_area / (
                    profile["pixels_per_cm_x"] * profile["pixels_per_cm_y"]
                )

            else:
                # Only the first clinic visit requires doctor measurements.
                length = data.get("doctor_length_cm")
                width = data.get("doctor_width_cm")
                px_x = analysis.get("pixels_per_cm_x")
                px_y = analysis.get("pixels_per_cm_y")

                values = (length, width, px_x, px_y)

                if any(
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                    or value <= 0
                    for value in values
                ):
                    return jsonify({
                        "error": (
                            "The first clinic visit requires positive doctor "
                            "measurements and AI calibration scales."
                        )
                    }), 400

                calibration_method = "doctor_measurement"
                calibration_status = "approximate"

                cursor = db.execute(
                    """
                    INSERT INTO calibration_profiles (
                        wound_id,
                        reference_length_cm,
                        reference_width_cm,
                        pixels_per_cm_x,
                        pixels_per_cm_y,
                        calibration_status,
                        is_active
                    )
                    VALUES (?, ?, ?, ?, ?, 'approximate', 1)
                    """,
                    (wound_id, length, width, px_x, px_y),
                )

                calibration_id = cursor.lastrowid

        else:
            # Home visits use the AI coin calibration or no calibration.
            if calibration_method not in ("coin", "none"):
                return jsonify({"error": "Invalid home calibration method"}), 400

            if calibration_method == "none":
                area_cm2 = None

        color_distribution = analysis.get("color_distribution")

        if color_distribution is not None:
            color_distribution = json.dumps(color_distribution)

        cursor = db.execute(
            """
            INSERT INTO visits (
                wound_id,
                visit_date,
                capture_method,
                calibration_method,
                calibration_status,
                clinic_calibration_id,
                original_image_path,
                mask_path,
                overlay_path,
                pixel_area,
                area_cm2,
                color_distribution
            )
            VALUES (
                ?, datetime('now'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            """,
            (
                wound_id,
                capture_method,
                calibration_method,
                calibration_status,
                calibration_id,
                original_image_path,
                analysis.get("mask_path"),
                analysis.get("overlay_path"),
                pixel_area,
                area_cm2,
                color_distribution,
            ),
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    return jsonify({
        "message": "Visit saved successfully",
        "visit_id": cursor.lastrowid,
        "wound_id": wound_id,
        "capture_method": capture_method,
        "calibration_method": calibration_method,
        "calibration_status": calibration_status,
        "clinic_calibration_id": calibration_id,
        "pixel_area": pixel_area,
        "area_cm2": area_cm2,
    }), 201
