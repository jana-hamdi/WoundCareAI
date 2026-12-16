
import uuid
from pathlib import Path

from werkzeug.utils import secure_filename


UPLOAD_FOLDER = Path("uploads")

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}


def save_image(file, upload_folder=UPLOAD_FOLDER):
    """
    Save an uploaded image using a unique filename.

    The image should be validated using validate_image()
    before calling this function.

    Returns:
        Path: The saved image path.
    """

    if file is None or not getattr(file, "filename", ""):
        raise ValueError("No image was provided.")

    # Sanitize original filename
    original_name = secure_filename(file.filename)

    if not original_name:
        raise ValueError("Invalid filename.")

    # Get file extension
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported image format.")

    # Generate a unique filename
    unique_name = f"{uuid.uuid4().hex}{extension}"

    # Create upload directory if it does not exist
    upload_folder = Path(upload_folder)

    upload_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save image
    image_path = upload_folder / unique_name

    file.stream.seek(0)
    file.save(image_path)

    return image_path
