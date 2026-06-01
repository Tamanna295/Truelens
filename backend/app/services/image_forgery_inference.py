"""Transfer-learning image forgery inference with Grad-CAM localization."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from torch import nn
from torchvision import models

from app.models.image import AnomalyRegion, ImageForgeryPrediction
from app.services.image_preprocessor import image_to_tensor, load_image_from_path

DEFAULT_IMAGE_MODEL_PATH = Path(__file__).resolve().parents[2] / "ml_models" / (
    "image_forgery_efficientnet_b0.pt"
)
CLASS_NAMES = ("authentic", "manipulated")


class ImageForgeryModelNotFoundError(FileNotFoundError):
    """Raised when the fine-tuned image model checkpoint is missing."""


@dataclass(frozen=True)
class ImageForgeryModelConfig:
    """Runtime configuration for the image forgery model."""

    checkpoint_path: Path = DEFAULT_IMAGE_MODEL_PATH
    image_size: int = 224
    device: str = "cpu"
    heatmap_size: int = 32
    anomaly_threshold: float = 0.6


class ImageForgeryDetector:
    """EfficientNet transfer-learning inference wrapper.

    The expected checkpoint is a fine-tuned EfficientNet-B0 binary classifier
    with classes ordered as `authentic` then `manipulated`.
    """

    def __init__(self, config: ImageForgeryModelConfig | None = None) -> None:
        self.config = config or ImageForgeryModelConfig()
        self.device = torch.device(self.config.device)
        self.model = build_efficientnet_classifier()
        self.model.to(self.device)
        self.model.eval()
        self._load_checkpoint(self.config.checkpoint_path)

    def predict_path(self, image_path: Path) -> ImageForgeryPrediction:
        """Run forgery detection on a local image path."""

        image = load_image_from_path(image_path)
        return self.predict_image(image)

    def predict_image(self, image: Image.Image) -> ImageForgeryPrediction:
        """Run forgery detection and anomaly localization on one image."""

        width, height = image.size
        tensor = image_to_tensor(image, self.config.image_size).to(self.device)
        logits, heatmap = self._forward_with_gradcam(tensor, (width, height))
        probabilities = torch.softmax(logits, dim=1).detach().cpu().numpy()[0]

        authentic_probability = float(probabilities[0])
        forgery_probability = float(probabilities[1])
        label = (
            "manipulated"
            if forgery_probability >= authentic_probability
            else "authentic"
        )
        confidence = max(authentic_probability, forgery_probability)

        return ImageForgeryPrediction(
            label=label,
            confidence=round(confidence, 4),
            forgery_probability=round(forgery_probability, 4),
            authenticity_probability=round(authentic_probability, 4),
            image_width=width,
            image_height=height,
            heatmap_grid=_downsample_heatmap(heatmap, self.config.heatmap_size),
            anomaly_regions=_extract_anomaly_regions(
                heatmap,
                self.config.anomaly_threshold,
            ),
        )

    def _load_checkpoint(self, checkpoint_path: Path) -> None:
        """Load fine-tuned model weights from disk."""

        if not checkpoint_path.exists():
            raise ImageForgeryModelNotFoundError(
                f"Image model checkpoint was not found at {checkpoint_path}. "
                "Place a fine-tuned EfficientNet-B0 checkpoint there or pass "
                "`--model path\\to\\checkpoint.pt` to the inference script."
            )

        checkpoint = torch.load(
            checkpoint_path,
            map_location=self.device,
            weights_only=True,
        )
        state_dict = _extract_state_dict(checkpoint)
        self.model.load_state_dict(state_dict)

    def _forward_with_gradcam(
        self,
        tensor: torch.Tensor,
        original_size: tuple[int, int],
    ) -> tuple[torch.Tensor, np.ndarray]:
        """Run a forward pass and compute a manipulated-class Grad-CAM map."""

        activations: list[torch.Tensor] = []
        gradients: list[torch.Tensor] = []
        target_layer = self.model.features[-1]

        def save_activation(
            _module: nn.Module,
            _inputs: tuple[torch.Tensor, ...],
            output: torch.Tensor,
        ) -> None:
            activations.append(output)

        def save_gradient(
            _module: nn.Module,
            _grad_input: tuple[torch.Tensor, ...],
            grad_output: tuple[torch.Tensor, ...],
        ) -> None:
            gradients.append(grad_output[0])

        forward_handle = target_layer.register_forward_hook(save_activation)
        backward_handle = target_layer.register_full_backward_hook(save_gradient)

        try:
            self.model.zero_grad(set_to_none=True)
            logits = self.model(tensor)
            manipulated_score = logits[:, CLASS_NAMES.index("manipulated")].sum()
            manipulated_score.backward()
            heatmap = _build_gradcam_heatmap(
                activations[-1],
                gradients[-1],
                original_size,
            )
            return logits.detach(), heatmap
        finally:
            forward_handle.remove()
            backward_handle.remove()


def build_efficientnet_classifier() -> nn.Module:
    """Create the EfficientNet-B0 binary classifier architecture."""

    model = models.efficientnet_b0(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, len(CLASS_NAMES))
    return model


@lru_cache
def get_image_forgery_detector(
    checkpoint_path: str = str(DEFAULT_IMAGE_MODEL_PATH),
) -> ImageForgeryDetector:
    """Return a cached image detector to avoid per-request model loading."""

    return ImageForgeryDetector(
        ImageForgeryModelConfig(checkpoint_path=Path(checkpoint_path))
    )


def _extract_state_dict(checkpoint: Any) -> dict[str, torch.Tensor]:
    """Support common checkpoint formats produced by training scripts."""

    if isinstance(checkpoint, dict):
        for key in ("model_state_dict", "state_dict", "model"):
            candidate = checkpoint.get(key)
            if isinstance(candidate, dict):
                return _strip_module_prefix(candidate)
        if all(isinstance(value, torch.Tensor) for value in checkpoint.values()):
            return _strip_module_prefix(checkpoint)

    raise TypeError(
        "Unsupported checkpoint format. Expected a state_dict or a dict "
        "containing `model_state_dict`, `state_dict`, or `model`."
    )


def _strip_module_prefix(
    state_dict: dict[str, torch.Tensor],
) -> dict[str, torch.Tensor]:
    """Remove DataParallel `module.` prefixes when present."""

    return {
        key.removeprefix("module."): value
        for key, value in state_dict.items()
    }


def _build_gradcam_heatmap(
    activation: torch.Tensor,
    gradient: torch.Tensor,
    original_size: tuple[int, int],
) -> np.ndarray:
    """Build a normalized Grad-CAM heatmap at original image resolution."""

    weights = gradient.mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((weights * activation).sum(dim=1)).squeeze(0)
    cam = cam.detach().cpu().numpy()
    cam -= cam.min()
    max_value = cam.max()
    if max_value > 0:
        cam /= max_value

    width, height = original_size
    return cv2.resize(cam, (width, height), interpolation=cv2.INTER_CUBIC)


def _downsample_heatmap(heatmap: np.ndarray, size: int) -> list[list[float]]:
    """Return a compact heatmap grid for API responses and frontend overlays."""

    resized = cv2.resize(heatmap, (size, size), interpolation=cv2.INTER_AREA)
    return [
        [round(float(value), 4) for value in row]
        for row in resized.tolist()
    ]


def _extract_anomaly_regions(
    heatmap: np.ndarray,
    threshold: float,
) -> list[AnomalyRegion]:
    """Extract bounding boxes from high-activation heatmap regions."""

    binary_map = (heatmap >= threshold).astype("uint8") * 255
    contours, _ = cv2.findContours(
        binary_map,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    regions: list[AnomalyRegion] = []
    image_area = heatmap.shape[0] * heatmap.shape[1]
    min_area = max(16, int(image_area * 0.0025))

    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)
        if width * height < min_area:
            continue
        region = heatmap[y : y + height, x : x + width]
        regions.append(
            AnomalyRegion(
                x=int(x),
                y=int(y),
                width=int(width),
                height=int(height),
                score=round(float(region.mean()), 4),
            )
        )

    regions.sort(key=lambda region: region.score, reverse=True)
    return regions[:5]
