"""
perception/feature_extractor.py
================================
Stateful, frame-level feature extractor — the heart of the pipeline.

For every processed frame it produces **one** ``FrameFeatures`` dataclass
containing exactly 11 features in fixed column order:

    Index  Name               Description
    ─────  ─────────────────  ────────────────────────────────────────────────
    0      left_wrist_x       Left wrist X, normalised [0, 1]
    1      left_wrist_y       Left wrist Y, normalised [0, 1]
    2      right_wrist_x      Right wrist X, normalised [0, 1]
    3      right_wrist_y      Right wrist Y, normalised [0, 1]
    4      body_center_x      Hip centre X, normalised [0, 1]
    5      body_center_y      Hip centre Y, normalised [0, 1]
    6      shelf_id           Shelf integer ID (−1 if outside all ROIs)
    7      shelf_row          Row index within shelf (−1 if outside)
    8      shelf_col          Column index within shelf (−1 if outside)
    9      hand_velocity      max(vel_left, vel_right) across this frame
    10     hand_acceleration  hand_velocity[t] − hand_velocity[t−1]

Velocity
--------
Computed independently for the left and right wrist using the Euclidean
distance between their normalised positions in the current frame and the
previous frame.  The per-frame ``hand_velocity`` is the **maximum** of the
two per-wrist velocities.

Acceleration
------------
``hand_velocity[t] − hand_velocity[t−1]``.

First and second frames receive 0.0 for velocity and acceleration
respectively because there is no prior history.

The extractor is **deterministic** and **classifier-agnostic**: it applies
no scaling or encoding. All classifiers consume the identical values.
"""

from __future__ import annotations

import logging
import math
from dataclasses import astuple, dataclass, field, fields
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np

from perception.pose import PoseResult
from perception.shelf_mapper import ShelfLocation

logger = logging.getLogger(__name__)

# Canonical feature names — must stay in sync with the field order below.
FEATURE_NAMES: List[str] = [
    "left_wrist_x",
    "left_wrist_y",
    "right_wrist_x",
    "right_wrist_y",
    "body_center_x",
    "body_center_y",
    "shelf_id",
    "shelf_row",
    "shelf_col",
    "hand_velocity",
    "hand_acceleration",
]
NUM_FEATURES: int = len(FEATURE_NAMES)  # 11


# ── Data contract ─────────────────────────────────────────────────────────────

@dataclass
class FrameFeatures:
    """Exactly 11 features for one processed video frame.

    Fields are defined in the canonical order used for CSV columns and NumPy
    arrays.  Use ``FrameFeatures.to_array()`` to obtain a float32 ndarray of
    shape ``(11,)``.

    Attributes
    ----------
    frame_idx:
        Zero-based frame index within the video (not a feature; stored for
        traceability and CSV debugging only).
    left_wrist_x, left_wrist_y:
        Normalised coordinates of the left wrist in ``[0, 1]``.
    right_wrist_x, right_wrist_y:
        Normalised coordinates of the right wrist in ``[0, 1]``.
    body_center_x, body_center_y:
        Normalised coordinates of the hip mid-point in ``[0, 1]``.
    shelf_id:
        Integer shelf index; ``-1`` when the dominant hand is outside all ROIs.
    shelf_row:
        Row index within the shelf; ``-1`` when outside all ROIs.
    shelf_col:
        Column index within the shelf; ``-1`` when outside all ROIs.
    hand_velocity:
        Maximum Euclidean wrist velocity for this frame (normalised units/frame).
    hand_acceleration:
        Change in ``hand_velocity`` since the previous frame.
    """

    frame_idx: int

    # ── Feature fields (order = CSV column order) ──────────────────────────
    left_wrist_x: float = 0.0
    left_wrist_y: float = 0.0
    right_wrist_x: float = 0.0
    right_wrist_y: float = 0.0
    body_center_x: float = 0.0
    body_center_y: float = 0.0
    shelf_id: float = -1.0
    shelf_row: float = -1.0
    shelf_col: float = -1.0
    hand_velocity: float = 0.0
    hand_acceleration: float = 0.0

    def to_array(self) -> np.ndarray:
        """Return the 11 feature values as a float32 ndarray of shape (11,).

        ``frame_idx`` is intentionally excluded from the numeric array.
        """
        return np.array(
            [
                self.left_wrist_x,
                self.left_wrist_y,
                self.right_wrist_x,
                self.right_wrist_y,
                self.body_center_x,
                self.body_center_y,
                self.shelf_id,
                self.shelf_row,
                self.shelf_col,
                self.hand_velocity,
                self.hand_acceleration,
            ],
            dtype=np.float32,
        )

    def to_dict(self) -> dict:
        """Return a flat dict suitable for ``csv.DictWriter``."""
        d = {"frame_idx": self.frame_idx}
        arr = self.to_array()
        for name, val in zip(FEATURE_NAMES, arr):
            d[name] = float(val)
        return d


# ── Extractor ─────────────────────────────────────────────────────────────────

class FeatureExtractor:
    """Stateful per-frame feature extractor.

    Maintains rolling state (previous wrist positions, previous velocity)
    to compute velocity and acceleration without requiring the caller to
    manage history.

    A single ``FeatureExtractor`` instance should be created per video and
    then discarded. Calling :meth:`reset` between videos achieves the same
    effect without reinstantiation.

    Parameters
    ----------
    dominant_hand:
        Not used for velocity selection (max is taken).  Reserved for
        future extension.

    Examples
    --------
    >>> extractor = FeatureExtractor()
    >>> for frame_idx, (pose, shelf) in enumerate(frame_stream):
    ...     features: FrameFeatures = extractor.extract(frame_idx, pose, shelf)
    """

    def __init__(self, dominant_hand: str = "right") -> None:
        self._dominant_hand = dominant_hand
        self._prev_lw: Optional[Tuple[float, float]] = None  # (x_norm, y_norm)
        self._prev_rw: Optional[Tuple[float, float]] = None
        self._prev_velocity: float = 0.0
        logger.debug("FeatureExtractor initialised.")

    # ── Public API ────────────────────────────────────────────────────────────

    def extract(
        self,
        frame_idx: int,
        pose: PoseResult,
        shelf: ShelfLocation,
    ) -> FrameFeatures:
        """Extract one ``FrameFeatures`` object for the given frame.

        Parameters
        ----------
        frame_idx:
            Zero-based index of the current frame within the video.
        pose:
            Output of ``PoseEstimator.estimate()`` for this frame.
        shelf:
            Output of ``ShelfMapper.map_normalised()`` for the dominant hand
            position in this frame.

        Returns
        -------
        FrameFeatures
            One ``FrameFeatures`` object.  When pose is not detected, wrist
            and body coordinates are carried forward from the previous frame
            (or zero-initialised for the first frame).
        """
        if pose.detected:
            lw_lm = pose.get("left_wrist")
            rw_lm = pose.get("right_wrist")

            lw_x = lw_lm.x_norm if lw_lm else 0.0
            lw_y = lw_lm.y_norm if lw_lm else 0.0
            rw_x = rw_lm.x_norm if rw_lm else 0.0
            rw_y = rw_lm.y_norm if rw_lm else 0.0
            bc_x, bc_y = pose.hip_center_norm
        else:
            # Carry forward the last known wrist/body coords.
            lw_x = self._prev_lw[0] if self._prev_lw else 0.0
            lw_y = self._prev_lw[1] if self._prev_lw else 0.0
            rw_x = self._prev_rw[0] if self._prev_rw else 0.0
            rw_y = self._prev_rw[1] if self._prev_rw else 0.0
            bc_x, bc_y = 0.0, 0.0

        # ── Velocity (max of both wrists) ──────────────────────────────────
        vel_left = self._euclidean_velocity(
            (lw_x, lw_y), self._prev_lw
        )
        vel_right = self._euclidean_velocity(
            (rw_x, rw_y), self._prev_rw
        )
        hand_velocity = max(vel_left, vel_right)

        # ── Acceleration ───────────────────────────────────────────────────
        hand_acceleration = hand_velocity - self._prev_velocity

        # ── Update rolling state ───────────────────────────────────────────
        self._prev_lw = (lw_x, lw_y)
        self._prev_rw = (rw_x, rw_y)
        self._prev_velocity = hand_velocity

        features = FrameFeatures(
            frame_idx=frame_idx,
            left_wrist_x=lw_x,
            left_wrist_y=lw_y,
            right_wrist_x=rw_x,
            right_wrist_y=rw_y,
            body_center_x=bc_x,
            body_center_y=bc_y,
            shelf_id=float(shelf.shelf_id),
            shelf_row=float(shelf.row),
            shelf_col=float(shelf.col),
            hand_velocity=hand_velocity,
            hand_acceleration=hand_acceleration,
        )

        logger.debug(
            "frame=%d vel=%.4f acc=%.4f shelf_id=%d",
            frame_idx,
            hand_velocity,
            hand_acceleration,
            shelf.shelf_id,
        )
        return features

    def reset(self) -> None:
        """Reset rolling state.  Call between videos."""
        self._prev_lw = None
        self._prev_rw = None
        self._prev_velocity = 0.0
        logger.debug("FeatureExtractor state reset.")

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _euclidean_velocity(
        current: Tuple[float, float],
        previous: Optional[Tuple[float, float]],
    ) -> float:
        """Return Euclidean distance between current and previous position.

        Returns ``0.0`` when ``previous`` is ``None`` (i.e., first frame).

        Parameters
        ----------
        current:
            ``(x_norm, y_norm)`` in the current frame.
        previous:
            ``(x_norm, y_norm)`` from the previous frame, or ``None``.

        Returns
        -------
        float
            Velocity in normalised units per frame.
        """
        if previous is None:
            return 0.0
        dx = current[0] - previous[0]
        dy = current[1] - previous[1]
        return math.sqrt(dx * dx + dy * dy)
