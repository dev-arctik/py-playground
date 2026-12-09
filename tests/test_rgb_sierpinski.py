# tests/test_rgb_sierpinski.py
# Unit tests for the RGB Sierpinski maths in pygame/rgb-sierpinski/chaos.py.
# The sim folder name has a hyphen, so it is added to sys.path instead of imported as a package.
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pygame" / "rgb-sierpinski"))

from chaos import CORNER_WEIGHTS, step, weights_to_rgb  # noqa: E402

CORNERS = ((300.0, 20.0), (20.0, 520.0), (580.0, 520.0))


def barycentric(p, a, b, c):
    """Barycentric weights of p in triangle abc, computed from position (the reference the tracked weights must match)."""
    (px, py), (ax, ay), (bx, by), (cx, cy) = p, a, b, c
    det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    wa = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / det
    wb = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / det
    return wa, wb, 1 - wa - wb


def run_chaos(n, seed=0):
    """Yield (point, weights) for n chaos-game steps starting on the red corner."""
    rng = random.Random(seed)
    point, weights = CORNERS[0], CORNER_WEIGHTS[0]
    for _ in range(n):
        k = rng.randrange(3)
        point, weights = step(point, weights, CORNERS[k], k)
        yield point, weights


@pytest.mark.parametrize("w, rgb", [
    ((1, 0, 0), (255, 0, 0)),
    ((0, 1, 0), (0, 255, 0)),
    ((0, 0, 1), (0, 0, 255)),
])
def test_corner_maps_to_pure_colour(w, rgb):
    assert weights_to_rgb(w) == rgb


@pytest.mark.parametrize("w, rgb", [
    ((0.5, 0.5, 0), (255, 255, 0)),  # R-G midpoint: yellow
    ((0.5, 0, 0.5), (255, 0, 255)),  # R-B midpoint: magenta
    ((0, 0.5, 0.5), (0, 255, 255)),  # G-B midpoint: cyan
])
def test_edge_midpoint_maps_to_secondary_colour(w, rgb):
    assert weights_to_rgb(w) == rgb


def test_step_toward_corner_halves_distance_and_weights():
    point, weights = step(CORNERS[0], CORNER_WEIGHTS[0], CORNERS[1], 1)
    assert point == ((300 + 20) / 2, (20 + 520) / 2)
    assert weights == (0.5, 0.5, 0.0)


def test_weights_sum_to_one_and_rgb_in_range():
    for _, weights in run_chaos(10_000):
        assert sum(weights) == pytest.approx(1.0, abs=1e-12)
        assert all(0.0 <= w <= 1.0 for w in weights)
        assert all(0 <= ch <= 255 for ch in weights_to_rgb(weights))


def test_tracked_weights_match_barycentric_from_position():
    for point, weights in run_chaos(10_000, seed=42):
        expected = barycentric(point, *CORNERS)
        assert weights == pytest.approx(expected, abs=1e-9)
