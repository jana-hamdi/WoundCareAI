
from pathlib import Path

from PIL import Image, UnidentifiedImageError


# Supported image formats
ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

# Maximum upload size: 10 MB
MAX_IMAGE_SIZE_MB = 10
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024

# Extension-to-Pillow-format mapping
ALLOWED_IMAGE_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".webp": "WEBP"
}

# Allowed MIME types
ALLOWED_MIME_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}


def validate_image(file):
    """
    Validate an uploaded image.

    Checks:
    1. File exists.
    2. Filename is provided.
    3. Extension is supported.
    4. File is not empty.
    5. File size does not exceed 10 MB.
    6. MIME type is supported when provided.
    7. Actual image content is valid.
    8. Actual image format matches the file extension.

    Returns:
        (True, None) if valid.
        (False, error_message) if invalid.
    """

    if file is None:
        return False, "No image was uploaded."

    filename = getattr(file, "filename", "")

    if not filename:
        return False, "No image was selected."

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Unsupported image format."

    # Check file size
    try:
        file.stream.seek(0, 2)
        file_size = file.stream.tell()
        file.stream.seek(0)

    except (AttributeError, OSError):
        return False, "Unable to read uploaded file."

    if file_size == 0:
        return False, "The uploaded file is empty."

    if file_size > MAX_IMAGE_SIZE_BYTES:
        return False, "Image size exceeds the 10 MB limit."

    # Check MIME type if provided
    mime_type = getattr(file, "mimetype", None)

    if mime_type and mime_type != "application/octet-stream":
        if mime_type not in ALLOWED_MIME_TYPES:
            return False, "Unsupported image MIME type."

    try:
        # Open image and check its actual format
        image = Image.open(file.stream)

        actual_format = image.format

        expected_format = ALLOWED_IMAGE_FORMATS[extension]

        if actual_format != expected_format:
            file.stream.seek(0)
            return False, "Image content does not match its extension."

        # Verify image integrity
        image.verify()

        file.stream.seek(0)

        # Reopen image to ensure it can actually be decoded
        with Image.open(file.stream) as decoded_image:
            decoded_image.load()

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):
        file.stream.seek(0)
        return False, "The uploaded file is not a valid image."

    finally:
        file.stream.seek(0)

    return True, None
