import numpy as np

from app.services.image_forgery_inference import _downsample_heatmap
from app.services.image_forgery_inference import _extract_anomaly_regions


def test_downsample_heatmap_returns_compact_grid() -> None:
    heatmap = np.ones((64, 64), dtype=np.float32)

    grid = _downsample_heatmap(heatmap, size=8)

    assert len(grid) == 8
    assert len(grid[0]) == 8
    assert grid[0][0] == 1.0


def test_extract_anomaly_regions_returns_high_activation_box() -> None:
    heatmap = np.zeros((100, 100), dtype=np.float32)
    heatmap[20:60, 30:70] = 0.9

    regions = _extract_anomaly_regions(heatmap, threshold=0.6)

    assert len(regions) == 1
    assert regions[0].x == 30
    assert regions[0].y == 20
    assert regions[0].width == 40
    assert regions[0].height == 40
