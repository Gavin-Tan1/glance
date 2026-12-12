"""Head pitch/yaw/roll estimation via solvePnP against a generic 3D face model."""

import cv2
import numpy as np

from glance.landmarks import CHIN, LEFT_EYE_OUTER, LEFT_MOUTH, NOSE_TIP, RIGHT_EYE_OUTER, RIGHT_MOUTH

# A generic head model in arbitrary units, corresponding to the 2D landmarks
# above. Good enough for relative pitch tracking; not a precise personal fit.
_MODEL_POINTS_3D = np.array(
    [
        (0.0, 0.0, 0.0),  # nose tip
        (0.0, -330.0, -65.0),  # chin
        (-225.0, 170.0, -135.0),  # left eye outer corner
        (225.0, 170.0, -135.0),  # right eye outer corner
        (-150.0, -150.0, -125.0),  # left mouth corner
        (150.0, -150.0, -125.0),  # right mouth corner
    ],
    dtype=np.float64,
)

_LANDMARK_INDICES = [NOSE_TIP, CHIN, LEFT_EYE_OUTER, RIGHT_EYE_OUTER, LEFT_MOUTH, RIGHT_MOUTH]


def estimate_pitch_deg(face_landmarks, frame_width: int, frame_height: int) -> float | None:
    """Returns head pitch in degrees (positive = chin down / looking down)."""
    image_points = np.array(
        [
            (face_landmarks[i].x * frame_width, face_landmarks[i].y * frame_height)
            for i in _LANDMARK_INDICES
        ],
        dtype=np.float64,
    )

    focal_length = frame_width
    center = (frame_width / 2, frame_height / 2)
    camera_matrix = np.array(
        [[focal_length, 0, center[0]], [0, focal_length, center[1]], [0, 0, 1]],
        dtype=np.float64,
    )
    dist_coeffs = np.zeros((4, 1))

    ok, rotation_vec, _ = cv2.solvePnP(
        _MODEL_POINTS_3D, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
    )
    if not ok:
        return None

    rotation_mat, _ = cv2.Rodrigues(rotation_vec)
    projection_mat = np.hstack((rotation_mat, np.zeros((3, 1))))
    euler_angles = cv2.decomposeProjectionMatrix(projection_mat)[6]
    pitch = float(euler_angles[0][0])
    return pitch
