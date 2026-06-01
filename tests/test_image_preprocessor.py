from io import BytesIO

import pytest
from PIL import Image

from app.services.image_preprocessor import ImageValidationError
from app.services.image_preprocessor import image_to_tensor, load_image_from_bytes


def test_load_image_from_bytes_converts_to_rgb() -> None:
    buffer = BytesIO()
    Image.new("RGBA", (16, 16), color=(255, 0, 0, 255)).save(
        buffer,
        format="PNG",
    )

    image = load_image_from_bytes(buffer.getvalue(), "sample.png")

    assert image.mode == "RGB"
    assert image.size == (16, 16)


def test_load_image_from_bytes_rejects_invalid_image() -> None:
    with pytest.raises(ImageValidationError):
        load_image_from_bytes(b"not-an-image", "bad.png")


def test_image_to_tensor_returns_batched_tensor() -> None:
    image = Image.new("RGB", (32, 32), color=(255, 255, 255))

    tensor = image_to_tensor(image, image_size=224)

    assert tuple(tensor.shape) == (1, 3, 224, 224)
