"""Image validation and tensor conversion for forgery detection."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import torch
from PIL import Image, UnidentifiedImageError
from torchvision import transforms

MAX_IMAGE_UPLOAD_MB = 10
SUPPORTED_IMAGE_MODES = {"RGB", "RGBA", "L"}


class ImageValidationError(ValueError):
    """Raised when an uploaded image cannot be safely processed."""


def load_image_from_path(path: Path) -> Image.Image:
    """Load an image from disk and normalize it to RGB."""

    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")
    with path.open("rb") as image_file:
        return load_image_from_bytes(image_file.read(), path.name)


def load_image_from_bytes(
    image_bytes: bytes,
    filename: str = "uploaded-image",
    max_upload_mb: int = MAX_IMAGE_UPLOAD_MB,
) -> Image.Image:
    """Validate raw image bytes and return an RGB Pillow image."""

    max_bytes = max_upload_mb * 1024 * 1024
    if len(image_bytes) > max_bytes:
        raise ImageValidationError(
            f"{filename} is larger than the {max_upload_mb} MB upload limit."
        )

    try:
        image = Image.open(BytesIO(image_bytes))
        image.verify()
        image = Image.open(BytesIO(image_bytes))
    except UnidentifiedImageError as exc:
        raise ImageValidationError(f"{filename} is not a supported image.") from exc

    if image.mode not in SUPPORTED_IMAGE_MODES:
        raise ImageValidationError(f"{filename} has unsupported mode {image.mode}.")

    return image.convert("RGB")


def image_to_tensor(image: Image.Image, image_size: int) -> torch.Tensor:
    """Convert a Pillow image to a normalized model tensor."""

    transform = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ]
    )
    return transform(image).unsqueeze(0)
