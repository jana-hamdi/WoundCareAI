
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
    Run wound analysis using the AI engine.

    Args:
        image_path: Path to the uploaded wound image.
        calibration_method: coin, doctor, or none.
        doctor_length_cm: Doctor-measured wound length.
        doctor_width_cm: Doctor-measured wound width.

    Returns:
        dict: AI analysis result.

    Raises:
        AIServiceError: If analysis fails or returns invalid data.
    """

    if not image_path:
        raise AIServiceError("Image path is required.")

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
        # Keep the original exception for internal debugging.
        # Do not expose internal paths or technical details to users.
        raise AIServiceError(
            "Wound analysis failed."
        ) from error
