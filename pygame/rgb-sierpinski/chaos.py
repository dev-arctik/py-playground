# pygame/rgb-sierpinski/chaos.py
# Pure chaos-game maths for the RGB Sierpinski sim: one step of the game and the weight-to-colour mapping.
# No pygame import, so tests/test_rgb_sierpinski.py can exercise it without a display.

# Unit weight vector for each corner: index 0 = red, 1 = green, 2 = blue
CORNER_WEIGHTS = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def step(point, weights, corner, k):
    """Move halfway from point to corner k, and the weights halfway to e_k.

    Barycentric coordinates are affine, so averaging the weights gives exactly the barycentric weights of the new point.
    """
    x, y = point
    cx, cy = corner
    e = CORNER_WEIGHTS[k]
    new_point = ((x + cx) / 2, (y + cy) / 2)
    new_weights = tuple((w + ek) / 2 for w, ek in zip(weights, e))
    return new_point, new_weights


def weights_to_rgb(weights):
    """Map (wR, wG, wB) to a vivid RGB colour by scaling so the strongest channel is 255."""
    peak = max(weights)
    # Max-channel normalisation keeps colours saturated instead of averaging to grey
    return tuple(round(255 * w / peak) for w in weights)
