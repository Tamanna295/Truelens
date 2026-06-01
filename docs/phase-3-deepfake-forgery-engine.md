# Phase 3 - Deepfake Forgery Engine

## Objective

Add the computer-vision inference layer for image manipulation detection using
a transfer-learning architecture. This phase does not expose HTTP routes yet;
it creates the reusable service layer that future FastAPI endpoints will call.

## Files Created

- `backend/app/models/image.py`
- `backend/app/services/image_preprocessor.py`
- `backend/app/services/image_forgery_inference.py`
- `backend/scripts/run_image_inference.py`
- `tests/test_image_preprocessor.py`
- `tests/test_image_forgery_inference.py`

## Model Contract

The inference service expects a fine-tuned EfficientNet-B0 checkpoint at:

```text
backend/ml_models/image_forgery_efficientnet_b0.pt
```

The checkpoint should contain a PyTorch state dict for a binary classifier with
classes ordered as:

```text
0 = authentic
1 = manipulated
```

Supported checkpoint formats:

- raw `state_dict`
- `{ "model_state_dict": state_dict }`
- `{ "state_dict": state_dict }`
- `{ "model": state_dict }`

## Why This Architecture

EfficientNet-B0 gives a strong transfer-learning baseline without the cost of a
large vision transformer. The service constructs the model architecture, loads
fine-tuned weights from disk, and keeps Grad-CAM localization in the inference
layer. That keeps HTTP routes thin and avoids loading the model per request.

The response includes a compact `heatmap_grid` and up to five high-activation
`anomaly_regions`, which gives the future frontend enough data to draw a visual
overlay without sending a large image-sized matrix over the API.

## Checkpoint

Place your fine-tuned checkpoint here:

```text
backend/ml_models/image_forgery_efficientnet_b0.pt
```

Then run:

```powershell
cd C:\Users\TAMANNA M DIGARI\truelens\backend
.\.venv\Scripts\Activate.ps1
python scripts\run_image_inference.py --image path\to\sample.jpg
```

To use a custom checkpoint path:

```powershell
python scripts\run_image_inference.py `
  --image path\to\sample.jpg `
  --model path\to\image_forgery_efficientnet_b0.pt
```

Run tests from the repository root:

```powershell
python -m pytest tests
```

Validate checkpoint compatibility without running an image:

```powershell
cd backend
python scripts\validate_image_checkpoint.py
```
