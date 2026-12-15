
import io

from PIL import Image
from werkzeug.datastructures import FileStorage

from src.image_storage import save_image


def create_image_file(filename="wound.jpg"):
    image = Image.new("RGB", (100, 100), color="red")
    image_bytes = io.BytesIO()
    image.save(image_bytes, format="JPEG")
    image_bytes.seek(0)

    return FileStorage(
        stream=image_bytes,
        filename=filename
    )


def test_save_image_successfully(tmp_path):
    file = create_image_file()

    saved_path = save_image(file, tmp_path)

    assert saved_path.exists()
    assert saved_path.suffix == ".jpg"


def test_images_have_unique_names(tmp_path):
    first_file = create_image_file("wound.jpg")
    second_file = create_image_file("wound.jpg")

    first_path = save_image(first_file, tmp_path)
    second_path = save_image(second_file, tmp_path)

    assert first_path != second_path
    assert first_path.exists()
    assert second_path.exists()


def test_save_image_rejects_missing_file(tmp_path):
    try:
        save_image(None, tmp_path)
        assert False, "Expected ValueError"
    except ValueError:
        pass


def test_save_image_rejects_unsupported_extension(tmp_path):
    file = create_image_file("wound.gif")

    try:
        save_image(file, tmp_path)
        assert False, "Expected ValueError"
    except ValueError:
        pass
