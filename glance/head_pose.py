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

    # Extract Euler angles directly from the rotation matrix via atan2, rather
    # than cv2.decomposeProjectionMatrix: its RQ decomposition is numerically
    # unstable here and intermittently flips the pitch to its ~180-degree
    # mirror (e.g. reporting -171 instead of 9), even for a near-static face.
    sy = np.sqrt(rotation_mat[0, 0] ** 2 + rotation_mat[1, 0] ** 2)
    if sy < 1e-6:
        pitch = np.degrees(np.arctan2(-rotation_mat[1, 2], rotation_mat[1, 1]))
    else:
        pitch = np.degrees(np.arctan2(rotation_mat[2, 1], rotation_mat[2, 2]))

    # The model's object-space axes (y-up, z-toward-viewer) are 180 degrees
    # rotated about x from OpenCV's camera axes (y-down, z-into-scene), so a
    # person facing the camera normally comes out near +-180 degrees here
    # rather than near 0. That puts neutral right on atan2's wrap boundary,
    # where a tiny real head movement flips the sign and looks like huge
    # noise. Re-center so neutral is near 0 and the wrap sits at the back of
    # the head, well outside any pose this app ever sees.
    pitch -= 180.0
    if pitch < -180.0:
        pitch += 360.0

    return float(pitch)
