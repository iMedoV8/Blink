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

# Closed contour walks from MediaPipe FaceMesh (outer lip loop only).
# https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/python/solutions/face_mesh_connections.py
# fmt: off
FACE_OVAL = (
    10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400,
    377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109,
)
RIGHT_EYE_CONTOUR = (33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246)
LEFT_EYE_CONTOUR = (263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466)
OUTER_LIPS = (
    61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185,
)
# fmt: on
FACE_OVERLAY_INDICES = FACE_OVAL + RIGHT_EYE_CONTOUR + LEFT_EYE_CONTOUR + OUTER_LIPS


def blank_face() -> np.ndarray:
    """478 points all at (0, 0): tests then place only the points they need."""
    return np.zeros((N_POINTS, 2))
