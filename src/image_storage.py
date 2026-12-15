
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename


UPLOAD_FOLDER = Path("uploads")


def save_image(file, upload_folder=UPLOAD_FOLDER):
    """
    Save an uploaded image using a unique filename.

    Returns:
        The saved image path.
    """

    if file is None or not file.filename:
        raise ValueError("No image was provided.")

    original_name = secure_filename(file.filename)

    if not original_name:
        raise ValueError("Invalid filename.")

    extension = Path(original_name).suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png"}:
        raise ValueError("Unsupported image format.")

    unique_name = f"{uuid.uuid4().hex}{extension}"

    upload_folder = Path(upload_folder)
    upload_folder.mkdir(parents=True, exist_ok=True)

    image_path = upload_folder / unique_name

    file.save(image_path)

    return image_path
