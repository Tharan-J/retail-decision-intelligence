"""
perception/tracker.py
=====================
ByteTrack-based multi-object tracker.

Wraps ``supervision.ByteTrack`` to assign and maintain persistent integer
track IDs across all frames of a video.  The output is a list of
``TrackedPerson`` dataclass instances that carry both the bounding box and
the stable track ID for downstream consumers.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List

import numpy as np
import supervision as sv
import yaml

from perception.detector import DetectionResult

logger = logging.getLogger(__name__)


# ── Data contract ─────────────────────────────────────────────────────────────

@dataclass
class TrackedPerson:
    """One tracked person in a single frame.

    Attributes
    ----------
    track_id:
        Persistent integer ID assigned by ByteTrack.  Stable across frames.
    bbox:
        Bounding box ``[x1, y1, x2, y2]`` in pixel space (ints).
    confidence:
        Detection confidence carried from the YOLO detection.
    """

    track_id: int
    bbox: List[int]
    confidence: float

    @property
    def x1(self) -> int:
        return self.bbox[0]

    @property
    def y1(self) -> int:
        return self.bbox[1]

    @property
    def x2(self) -> int:
        return self.bbox[2]

    @property
    def y2(self) -> int:
        return self.bbox[3]

    @property
    def center(self) -> tuple[float, float]:
        """Return (cx, cy) of the bounding box."""
        return (self.x1 + self.x2) / 2.0, (self.y1 + self.y2) / 2.0

    @property
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1


# ── Tracker ───────────────────────────────────────────────────────────────────

class ByteTrackTracker:
    """ByteTrack multi-object tracker for person detections.

    Maintains persistent track IDs across the lifetime of one video.
    A fresh ``ByteTrackTracker`` instance should be created per video so
    that track IDs reset between videos.

    Parameters
    ----------
    config_path:
        Path to ``model.yaml``.  Reads the ``tracker`` section.

    Examples
    --------
    >>> tracker = ByteTrackTracker("configs/model.yaml")
    >>> for frame_detections in video_detections:
    ...     tracked = tracker.update(frame_detections)
    ...     for person in tracked:
    ...         print(person.track_id, person.bbox)
    """

    def __init__(self, config_path: str | Path = "configs/model.yaml") -> None:
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Model config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        trk_cfg = cfg["tracker"]

        self._tracker = sv.ByteTrack(
            track_activation_threshold=float(
                trk_cfg.get("track_activation_threshold", 0.25)
            ),
            lost_track_buffer=int(trk_cfg.get("lost_track_buffer", 30)),
            minimum_matching_threshold=float(
                trk_cfg.get("minimum_matching_threshold", 0.8)
            ),
            frame_rate=int(trk_cfg.get("frame_rate", 15)),
        )

        logger.info(
            "ByteTrackTracker initialised | activation=%.2f buffer=%d match=%.2f fps=%d",
            trk_cfg.get("track_activation_threshold", 0.25),
            trk_cfg.get("lost_track_buffer", 30),
            trk_cfg.get("minimum_matching_threshold", 0.8),
            trk_cfg.get("frame_rate", 15),
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def update(
        self,
        detections: List[DetectionResult],
        frame: np.ndarray | None = None,
    ) -> List[TrackedPerson]:
        """Update the tracker with detections from one frame.

        Parameters
        ----------
        detections:
            Person detections from ``PersonDetector.detect()``.
        frame:
            The current BGR frame (optional).  Some ByteTrack variants use
            the frame for appearance features; the supervision wrapper does
            not require it but accepts it for API compatibility.

        Returns
        -------
        List[TrackedPerson]
            All currently active tracked persons, each with a stable ID.
            Returns an empty list when no persons are tracked.
        """
        if not detections:
            # Still update the tracker so it can age out lost tracks.
            sv_detections = sv.Detections.empty()
            tracked_sv = self._tracker.update_with_detections(sv_detections)
            return []

        # Build supervision Detections from our DetectionResult list.
        xyxy = np.array(
            [d.to_xyxy_array() for d in detections], dtype=np.float32
        )
        confidences = np.array(
            [d.confidence for d in detections], dtype=np.float32
        )
        class_ids = np.zeros(len(detections), dtype=int)

        sv_detections = sv.Detections(
            xyxy=xyxy,
            confidence=confidences,
            class_id=class_ids,
        )

        tracked_sv = self._tracker.update_with_detections(sv_detections)

        tracked_persons: List[TrackedPerson] = []
        for i in range(len(tracked_sv)):
            x1, y1, x2, y2 = (int(v) for v in tracked_sv.xyxy[i])
            track_id = int(tracked_sv.tracker_id[i])
            conf = float(tracked_sv.confidence[i])

            tracked_persons.append(
                TrackedPerson(
                    track_id=track_id,
                    bbox=[x1, y1, x2, y2],
                    confidence=conf,
                )
            )

        logger.debug(
            "tracker.update | active_tracks=%d",
            len(tracked_persons),
        )
        return tracked_persons

    def reset(self) -> None:
        """Reset tracker state.  Call between videos to restart track IDs."""
        self._tracker.reset()
        logger.debug("ByteTrackTracker reset.")
