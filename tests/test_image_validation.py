
import io

from werkzeug.datastructures import FileStorage

from src.image_validation import validate_image


def create_image_file(filename="wound.jpg"):
    from PIL import Image

    image = Image.new("RGB", (100, 100), color="red")
    image_bytes = io.BytesIO()
    image.save(image_bytes, format="JPEG")
    image_bytes.seek(0)

    return FileStorage(
        stream=image_bytes,
        filename=filename,
        content_type="image/jpeg"
    )


def test_valid_image():
    file = create_image_file()

    is_valid, error = validate_image(file)

    assert is_valid is True
    assert error is None


def test_missing_file():
    is_valid, error = validate_image(None)

    assert is_valid is False
    assert error == "No image was uploaded."


def test_unsupported_extension():
    file = create_image_file("wound.gif")

    is_valid, error = validate_image(file)

    assert is_valid is False
    assert error == "Unsupported image format."


def test_empty_file():
    file = FileStorage(
        stream=io.BytesIO(b""),
        filename="empty.jpg"
    )

    is_valid, error = validate_image(file)

    assert is_valid is False
    assert error == "The uploaded file is empty."


def test_invalid_image_content():
    file = FileStorage(
        stream=io.BytesIO(b"This is not an image"),
        filename="fake.jpg"
    )

    is_valid, error = validate_image(file)

    assert is_valid is False
    assert error == "The uploaded file is not a valid image."
