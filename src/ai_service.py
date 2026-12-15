
from src.wound_analysis import analyze_wound_image


class AIServiceError(Exception):
    """Raised when the AI analysis service fails."""
    pass


def run_ai_analysis(
    image_path,
    calibration_method="coin",
    doctor_length_cm=None,
    doctor_width_cm=None
):
    """
    Run wound analysis through the AI service.

    Args:
        image_path: Path of the uploaded wound image.
        calibration_method: "coin", "doctor", or "none".
        doctor_length_cm: Wound length measured by the doctor.
        doctor_width_cm: Wound width measured by the doctor.

    Returns:
        Dictionary containing the AI analysis results.

    Raises:
        AIServiceError: If the AI analysis fails.
    """

    try:
        result = analyze_wound_image(
            image_path=image_path,
            calibration_method=calibration_method,
            doctor_length_cm=doctor_length_cm,
            doctor_width_cm=doctor_width_cm
        )

        if not isinstance(result, dict):
            raise AIServiceError(
                "AI analysis returned an invalid result."
            )

        return result

    except AIServiceError:
        raise

    except Exception as error:
        raise AIServiceError(
            f"Wound analysis failed: {error}"
        ) from error
