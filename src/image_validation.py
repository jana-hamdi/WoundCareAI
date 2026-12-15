
from PIL import Image, UnidentifiedImageError


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_IMAGE_SIZE_MB = 5


def validate_image(file):
    """
    Validate an uploaded image.

    Returns:
        (True, None) if the image is valid.
        (False, error_message) otherwise.
    """

    if file is None:
        return False, "No image was uploaded."

    filename = getattr(file, "filename", "")

    if not filename:
        return False, "No image was selected."

    extension = filename.lower().rsplit(".", 1)

    if len(extension) != 2 or f".{extension[1]}" not in ALLOWED_EXTENSIONS:
        return False, "Unsupported image format."

    file.stream.seek(0, 2)
    file_size = file.stream.tell()
    file.stream.seek(0)

    max_size = MAX_IMAGE_SIZE_MB * 1024 * 1024

    if file_size == 0:
        return False, "The uploaded file is empty."

    if file_size > max_size:
        return False, "Image size exceeds the 5 MB limit."

    try:
        image = Image.open(file.stream)
        image.verify()
        file.stream.seek(0)

    except (UnidentifiedImageError, OSError, ValueError):
        file.stream.seek(0)
        return False, "The uploaded file is not a valid image."

    file.stream.seek(0)
    return True, None
