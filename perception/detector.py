"""
perception/detector.py
======================
YOLO11n-based person detector.

The detector is loaded once, configured from model.yaml, and is never
fine-tuned.  It returns a list of DetectionResult dataclass instances
so that the rest of the pipeline is decoupled from the Ultralytics API.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

import cv2
import numpy as np
import yaml
from ultralytics import YOLO

logger = logging.getLogger(__name__)


# ── Data contract ─────────────────────────────────────────────────────────────

@dataclass
class DetectionResult:
    """Single person detection for one frame.

    Attributes
    ----------
    bbox:
        Bounding box in pixel space ``[x1, y1, x2, y2]`` (ints).
    confidence:
        Detection confidence in ``[0, 1]``.
    class_id:
        COCO class index (always 0 = person for this detector).
    class_name:
        Human-readable class label (always ``"person"``).
    latency_ms:
        Wall-clock inference time for the frame in milliseconds.
    """

    bbox: List[int]
    confidence: float
    class_id: int
    class_name: str
    latency_ms: float = field(default=0.0, repr=False)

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
    def width(self) -> int:
        return self.x2 - self.x1

    @property
    def height(self) -> int:
        return self.y2 - self.y1

    @property
    def center(self) -> tuple[float, float]:
        """Return (cx, cy) of the bounding box."""
        return (self.x1 + self.x2) / 2.0, (self.y1 + self.y2) / 2.0

    def to_xyxy_array(self) -> np.ndarray:
        """Return bbox as float32 ndarray of shape (4,) for supervision."""
        return np.array(self.bbox, dtype=np.float32)


# ── Detector ──────────────────────────────────────────────────────────────────

class PersonDetector:
    """YOLO11n person detector.

    Loads a pre-trained YOLO11n checkpoint and filters results to the
    ``person`` class only (COCO class 0).

    Parameters
    ----------
    config_path:
        Path to ``model.yaml``.  Reads ``detector`` and ``classes`` keys.

    Examples
    --------
    >>> detector = PersonDetector("configs/model.yaml")
    >>> detections = detector.detect(frame)
    >>> for d in detections:
    ...     print(d.bbox, d.confidence)
    """

    def __init__(self, config_path: str | Path = "configs/model.yaml") -> None:
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Model config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        det_cfg = cfg["detector"]
        self._model = YOLO(det_cfg["model"])
        self._confidence: float = float(det_cfg["confidence"])
        self._iou_threshold: float = float(det_cfg.get("iou_threshold", 0.45))
        self._device: str = str(det_cfg["device"])
        self._person_class_id: int = int(cfg["classes"]["person"])

        logger.info(
            "PersonDetector initialised | model=%s conf=%.2f iou=%.2f device=%s",
            det_cfg["model"],
            self._confidence,
            self._iou_threshold,
            self._device,
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def detect(self, frame: np.ndarray) -> List[DetectionResult]:
        """Run YOLO11n inference on a single BGR frame.

        Parameters
        ----------
        frame:
            BGR image as a NumPy array (H, W, 3).

        Returns
        -------
        List[DetectionResult]
            All person detections for this frame.  Empty list when no
            persons are detected.
        """
        t0 = time.perf_counter()

        results = self._model.predict(
            source=frame,
            conf=self._confidence,
            iou=self._iou_threshold,
            device=self._device,
            classes=[self._person_class_id],
            verbose=False,
        )

        latency_ms = (time.perf_counter() - t0) * 1_000.0
        detections: List[DetectionResult] = []

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls.item())
                if cls_id != self._person_class_id:
                    continue  # safety guard; predict already filters by class

                x1, y1, x2, y2 = (int(v) for v in box.xyxy[0].tolist())
                conf = float(box.conf.item())

                detections.append(
                    DetectionResult(
                        bbox=[x1, y1, x2, y2],
                        confidence=conf,
                        class_id=cls_id,
                        class_name="person",
                        latency_ms=latency_ms,
                    )
                )

        logger.debug(
            "detect | found=%d latency=%.1f ms",
            len(detections),
            latency_ms,
        )
        return detections

    def detect_batch(
        self, frames: List[np.ndarray]
    ) -> List[List[DetectionResult]]:
        """Run detection on a list of frames and return results per frame.

        Parameters
        ----------
        frames:
            List of BGR frames.

        Returns
        -------
        List[List[DetectionResult]]
            One inner list of detections per input frame.
        """
        return [self.detect(frame) for frame in frames]