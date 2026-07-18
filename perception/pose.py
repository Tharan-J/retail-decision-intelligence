"""
perception/pose.py
==================
MediaPipe-based single-person pose estimator.

Extracts a fixed set of 8 anatomical landmarks required by the feature
extractor.  All coordinates are returned in both normalised (0–1) and pixel
form so callers can use whichever is appropriate without re-computing.

Landmark indices used (MediaPipe Pose):
    0   → nose          (head proxy)
    11  → left_shoulder
    12  → right_shoulder
    13  → left_elbow
    14  → right_elbow
    15  → left_wrist
    16  → right_wrist
    23  → left_hip
    24  → right_hip      (hip centre = mean of 23 & 24)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np
import yaml

logger = logging.getLogger(__name__)

# ── Landmark index registry ────────────────────────────────────────────────────

_LANDMARK_INDICES: Dict[str, int] = {
    "nose":            0,
    "left_shoulder":   11,
    "right_shoulder":  12,
    "left_elbow":      13,
    "right_elbow":     14,
    "left_wrist":      15,
    "right_wrist":     16,
    "left_hip":        23,
    "right_hip":       24,
}

_REQUIRED_NAMES = list(_LANDMARK_INDICES.keys())


# ── Data contract ─────────────────────────────────────────────────────────────

@dataclass
class LandmarkPoint:
    """Pixel and normalised coordinates for a single body landmark.

    Attributes
    ----------
    x_norm, y_norm:
        Normalised coordinates in ``[0, 1]`` (MediaPipe native).
    x_px, y_px:
        Pixel coordinates in the *original* (non-resized) frame.
    """

    x_norm: float
    y_norm: float
    x_px: float
    y_px: float


@dataclass
class PoseResult:
    """All extracted landmarks for one person in one frame.

    Attributes
    ----------
    landmarks:
        Dictionary keyed by landmark name (see ``_REQUIRED_NAMES``).
    hip_center_norm:
        Normalised ``(x, y)`` of the midpoint between left and right hip.
    hip_center_px:
        Pixel ``(x, y)`` of the hip midpoint.
    detected:
        ``True`` when MediaPipe returned a valid pose for this frame.
    """

    landmarks: Dict[str, LandmarkPoint] = field(default_factory=dict)
    hip_center_norm: Tuple[float, float] = (0.0, 0.0)
    hip_center_px: Tuple[float, float] = (0.0, 0.0)
    detected: bool = False

    def get(self, name: str) -> Optional[LandmarkPoint]:
        """Return a landmark by name, or ``None`` if not detected."""
        return self.landmarks.get(name)


# ── Estimator ─────────────────────────────────────────────────────────────────

class PoseEstimator:
    """MediaPipe Pose estimator.

    Designed for **video-mode** inference (``static_image_mode=False``),
    which is faster because MediaPipe tracks landmarks across frames.

    Parameters
    ----------
    config_path:
        Path to ``model.yaml``.  Reads the ``pose`` section.

    Notes
    -----
    The estimator operates on the full frame passed to it.  The pipeline
    crops to the person bounding box before calling ``estimate`` so that
    MediaPipe only sees one person at a time.

    Examples
    --------
    >>> estimator = PoseEstimator("configs/model.yaml")
    >>> result = estimator.estimate(person_crop, crop_offset=(x1, y1),
    ...                             frame_width=3840, frame_height=2160)
    >>> lw = result.get("left_wrist")
    >>> print(lw.x_px, lw.y_px)
    """

    def __init__(self, config_path: str | Path = "configs/model.yaml") -> None:
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Model config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        pose_cfg = cfg.get("pose", {})

        self._pose = mp.solutions.pose.Pose(
            static_image_mode=bool(pose_cfg.get("static_image_mode", False)),
            model_complexity=int(pose_cfg.get("model_complexity", 1)),
            min_detection_confidence=float(
                pose_cfg.get("min_detection_confidence", 0.5)
            ),
            min_tracking_confidence=float(
                pose_cfg.get("min_tracking_confidence", 0.5)
            ),
        )

        logger.info(
            "PoseEstimator initialised | complexity=%d det_conf=%.2f trk_conf=%.2f",
            pose_cfg.get("model_complexity", 1),
            pose_cfg.get("min_detection_confidence", 0.5),
            pose_cfg.get("min_tracking_confidence", 0.5),
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def estimate(
        self,
        frame: np.ndarray,
        crop_offset: Tuple[int, int] = (0, 0),
        frame_width: int = 3840,
        frame_height: int = 2160,
    ) -> PoseResult:
        """Estimate pose landmarks for a single BGR frame or crop.

        Parameters
        ----------
        frame:
            BGR image (full frame or person crop).
        crop_offset:
            ``(x1, y1)`` pixel offset of the crop within the full frame.
            Set to ``(0, 0)`` when passing the full frame.
        frame_width, frame_height:
            Dimensions of the **original** full frame, used to convert
            normalised coords to pixel coords correctly.

        Returns
        -------
        PoseResult
            Populated ``PoseResult`` on success; ``detected=False`` sentinel
            when MediaPipe fails to detect a pose.
        """
        ox, oy = crop_offset
        crop_h, crop_w = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_result = self._pose.process(rgb)

        if not mp_result.pose_landmarks:
            logger.debug("PoseEstimator: no landmarks detected.")
            return PoseResult(detected=False)

        lm_list = mp_result.pose_landmarks.landmark
        extracted: Dict[str, LandmarkPoint] = {}

        for name, idx in _LANDMARK_INDICES.items():
            lm = lm_list[idx]

            # Normalised coords are relative to the crop — convert to full frame.
            x_px_crop = lm.x * crop_w
            y_px_crop = lm.y * crop_h

            x_px_full = x_px_crop + ox
            y_px_full = y_px_crop + oy

            x_norm = np.clip(x_px_full / frame_width, 0.0, 1.0)
            y_norm = np.clip(y_px_full / frame_height, 0.0, 1.0)

            extracted[name] = LandmarkPoint(
                x_norm=float(x_norm),
                y_norm=float(y_norm),
                x_px=float(x_px_full),
                y_px=float(y_px_full),
            )

        # Hip centre — average of left_hip and right_hip.
        lh = extracted["left_hip"]
        rh = extracted["right_hip"]
        hip_cx_px = (lh.x_px + rh.x_px) / 2.0
        hip_cy_px = (lh.y_px + rh.y_px) / 2.0
        hip_cx_norm = np.clip(hip_cx_px / frame_width, 0.0, 1.0)
        hip_cy_norm = np.clip(hip_cy_px / frame_height, 0.0, 1.0)

        logger.debug("PoseEstimator: landmarks extracted successfully.")
        return PoseResult(
            landmarks=extracted,
            hip_center_norm=(float(hip_cx_norm), float(hip_cy_norm)),
            hip_center_px=(hip_cx_px, hip_cy_px),
            detected=True,
        )

    def close(self) -> None:
        """Release MediaPipe resources."""
        self._pose.close()

    def __enter__(self) -> "PoseEstimator":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
