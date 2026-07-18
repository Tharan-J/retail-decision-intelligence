"""
classifier/event_generator.py
==============================
Generates structured JSON events from the output of the perception
pipeline + classifier.

This module sits at the boundary between the classifier layer and the
downstream Decision Intelligence system.  It:
    1. Receives a per-video feature sequence (from ``PerceptionPipeline``).
    2. Loads the best trained classifier (from ``outputs/models/``).
    3. Runs classification on the sequence.
    4. Reads the dominant shelf location from the feature sequence.
    5. Returns a lightweight JSON event matching the specified schema.

Layer boundary
--------------
    Perception Layer
      Detection → Tracking → Pose → ShelfMapping
      → FeatureExtraction → SequenceBuilding
           ↓ (feature files on disk)
    Classifier + Inference Layer
      FeatureLoader → Classifier → EventGenerator
           ↓
      Structured JSON Event

The ``EventGenerator`` lives here (not in ``perception/``) because it
requires a trained model — a perception-only dependency would be incorrect.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import yaml

from perception.feature_extractor import FrameFeatures

logger = logging.getLogger(__name__)


class EventGenerator:
    """Generates a structured JSON event for one video sequence.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    models_dir:
        Directory containing trained model files and ``best_model.txt``.
    events_dir:
        Directory where JSON event files are written.

    Examples
    --------
    >>> gen = EventGenerator()
    >>> event = gen.generate(features, video_name="Viewing_01.mp4", person_id=1)
    >>> print(json.dumps(event, indent=2))
    """

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        models_dir: str | Path = "outputs/models",
        events_dir: str | Path = "outputs/events",
    ) -> None:
        self._classifier_config = Path(classifier_config)
        self._models_dir = Path(models_dir)
        self._events_dir = Path(events_dir)
        self._events_dir.mkdir(parents=True, exist_ok=True)

        with self._classifier_config.open("r") as fh:
            cfg = yaml.safe_load(fh)

        self._idx_to_label: Dict[int, str] = {
            int(v): k for k, v in cfg["label_to_idx"].items()
        }

        self._classifier_name: Optional[str] = self._load_best_model_name()
        self._classifier = None  # lazy-loaded on first call to generate()

        logger.info(
            "EventGenerator initialised | best_model=%s",
            self._classifier_name,
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def generate(
        self,
        features: List[FrameFeatures],
        video_name: str,
        person_id: int = 1,
        save: bool = True,
    ) -> Dict:
        """Generate one structured event for a video.

        Parameters
        ----------
        features:
            List of ``FrameFeatures`` from ``PerceptionPipeline.process_video()``.
        video_name:
            Original video filename (e.g. ``"Viewing_01.mp4"``).
        person_id:
            Track ID of the primary person (from ``ByteTrackTracker``).
        save:
            When ``True``, write the event to ``outputs/events/``.

        Returns
        -------
        Dict
            Lightweight JSON-serialisable event dict.
        """
        if not features:
            raise ValueError("Cannot generate event: feature list is empty.")

        self._ensure_classifier_loaded()

        # Build feature sequence array.
        sequence = np.stack([ff.to_array() for ff in features], axis=0)

        # Classify.
        class_idx, confidence = self._classify_sequence(sequence)
        action_label = self._idx_to_label.get(class_idx, "Unknown")

        # Derive dominant shelf location from last frame on any shelf.
        shelf_name, row, col = self._dominant_shelf(features)

        event = {
            "video":      video_name,
            "person_id":  person_id,
            "action":     action_label,
            "confidence": round(confidence, 4),
            "shelf":      shelf_name,
            "row":        row,
            "column":     col,
        }

        logger.info(
            "Event generated | video=%s action=%s conf=%.4f shelf=%s row=%d col=%d",
            video_name, action_label, confidence, shelf_name, row, col,
        )

        if save:
            stem = Path(video_name).stem
            event_path = self._events_dir / f"{stem}_event.json"
            with event_path.open("w") as fh:
                json.dump(event, fh, indent=2)
            logger.info("Event saved → %s", event_path)

        return event

    # ── Private helpers ───────────────────────────────────────────────────────

    def _ensure_classifier_loaded(self) -> None:
        """Lazy-load the best classifier on first call."""
        if self._classifier is not None:
            return

        if self._classifier_name is None:
            raise RuntimeError(
                "No best model recorded. Run 'python main.py compare' first."
            )

        name = self._classifier_name
        if name == "svm":
            from classifier.svm_model import SVMClassifier
            self._classifier = SVMClassifier.load(self._models_dir / "svm.joblib")
        elif name == "xgboost":
            from classifier.xgboost_model import XGBoostClassifier
            self._classifier = XGBoostClassifier.load(self._models_dir / "xgboost.joblib")
        elif name == "gru":
            from classifier.gru_model import GRUClassifier
            self._classifier = GRUClassifier.load(self._models_dir / "gru.pt")
        else:
            raise ValueError(f"Unknown classifier name: '{name}'")

        logger.info("Loaded best classifier: %s", name)

    def _classify_sequence(
        self, sequence: np.ndarray
    ):
        """Run the best classifier on one feature sequence.

        Parameters
        ----------
        sequence:
            Array of shape ``(T, 11)``.

        Returns
        -------
        class_idx : int
        confidence : float
        """
        name = self._classifier_name

        if name == "gru":
            cls_idx, confidence = self._classifier.predict_sequence(sequence)
            return cls_idx, confidence

        # SVM / XGBoost: aggregate sequence to 22-dim vector.
        mean_vec = sequence.mean(axis=0)  # (11,)
        std_vec = sequence.std(axis=0)    # (11,)
        x = np.concatenate([mean_vec, std_vec]).reshape(1, -1)

        if name == "svm":
            # Load the fitted scaler for SVM inference.
            scaler_path = self._models_dir / "standard_scaler.joblib"
            if scaler_path.exists():
                import joblib
                scaler = joblib.load(scaler_path)
                x = scaler.transform(x)

        proba = self._classifier.predict_proba(x)[0]
        cls_idx = int(proba.argmax())
        confidence = float(proba[cls_idx])
        return cls_idx, confidence

    @staticmethod
    def _dominant_shelf(
        features: List[FrameFeatures],
    ):
        """Return the shelf location seen for the most frames.

        When no shelf is detected in any frame, returns ``("", -1, -1)``.
        """
        from collections import Counter
        on_shelf = [
            (int(ff.shelf_id), int(ff.shelf_row), int(ff.shelf_col))
            for ff in features
            if ff.shelf_id >= 0
        ]
        if not on_shelf:
            return "", -1, -1

        # Most common (shelf_id, row, col) triple.
        (shelf_id, row, col), _ = Counter(on_shelf).most_common(1)[0]

        # Recover shelf name from first matching frame.
        shelf_name = ""
        for ff in features:
            if int(ff.shelf_id) == shelf_id:
                # shelf_name is not stored in FrameFeatures; use a placeholder.
                shelf_name = f"Shelf_{chr(65 + shelf_id)}"
                break

        return shelf_name, row, col

    def _load_best_model_name(self) -> Optional[str]:
        best_path = self._models_dir / "best_model.txt"
        if not best_path.exists():
            logger.warning(
                "best_model.txt not found. Run 'python main.py compare' first."
            )
            return None
        return best_path.read_text().strip()
