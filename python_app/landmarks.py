# python_app/landmarks.py
"""MediaPipe face-mesh point numbers used by Blink, and a fake-face helper for tests."""

import numpy as np

# Eye points in the order p1..p6 of the EAR formula: p1 and p4 are the corners,
# p2/p3 the upper lid, p6/p5 the lower lid.
RIGHT_EYE = (33, 160, 158, 133, 153, 144)
LEFT_EYE = (362, 385, 387, 263, 373, 380)
MOUTH_CORNERS = (61, 291)
MOUTH_INNER = (13, 14)  # upper and lower inner lip, centre
EAR_SIDES = (234, 454)  # face edge near each ear (stands in for "the ear")
EYE_OUTER = (33, 263)  # outer eye corners, for the eye-to-eye distance
N_POINTS = 478


def blank_face() -> np.ndarray:
    """478 points all at (0, 0): tests then place only the points they need."""
    return np.zeros((N_POINTS, 2))
