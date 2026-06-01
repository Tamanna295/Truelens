"""Create a minimal image forgery checkpoint for testing purposes."""

from __future__ import annotations

import sys
from pathlib import Path

import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.image_forgery_inference import (
    DEFAULT_IMAGE_MODEL_PATH,
    build_efficientnet_classifier,
)


def main() -> None:
    """Create a minimal EfficientNet-B0 checkpoint for testing."""
    
    print("Creating minimal image forgery checkpoint for testing...")
    
    # Build the model architecture
    model = build_efficientnet_classifier()
    
    # Initialize with random weights for testing
    # In production, this should be replaced with a properly trained model
    model.eval()
    
    # Save the checkpoint
    checkpoint_path = DEFAULT_IMAGE_MODEL_PATH
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    
    torch.save(model.state_dict(), checkpoint_path)
    
    print(f"Checkpoint created at: {checkpoint_path}")
    print("Note: This is a minimal checkpoint with random weights for testing.")
    print("For production use, train the model on a proper image forgery dataset.")


if __name__ == "__main__":
    main()
