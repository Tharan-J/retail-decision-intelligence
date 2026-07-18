"""
decision/temporal_inference.py
==============================
Sliding-window SVM inference for continuous retail action sequences.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Dict, Any

import joblib
import numpy as np
import yaml

from classifier.svm_model import SVMClassifier

logger = logging.getLogger(__name__)


class TemporalSVMInference:
    """Performs sliding-window inference using a trained SVM and scaler.

    Parameters
    ----------
    classifier_config : str | Path
        Path toconfigs/classifier.yaml.
    models_dir : str | Path
        Directory where standard_scaler.joblib and svm.joblib are stored.
    """

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        models_dir: str | Path = "outputs/models",
    ) -> None:
        self.config_path = Path(classifier_config)
        self.models_dir = Path(models_dir)

        if not self.config_path.exists():
            raise FileNotFoundError(f"Classifier config not found: {self.config_path}")

        with self.config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        # Parse configurations
        seq_cfg = cfg.get("sequence", {})
        self.window_length = int(seq_cfg.get("window_length", 30))
        self.stride = int(seq_cfg.get("stride", 15))

        self.label_to_idx = {k: int(v) for k, v in cfg["label_to_idx"].items()}
        self.idx_to_label = {v: k for k, v in self.label_to_idx.items()}

        # Load models
        svm_path = self.models_dir / "svm.joblib"
        scaler_path = self.models_dir / "standard_scaler.joblib"

        if not svm_path.exists():
            raise FileNotFoundError(f"SVM model not found at {svm_path}")
        if not scaler_path.exists():
            raise FileNotFoundError(f"StandardScaler not found at {scaler_path}")

        self.svm = SVMClassifier.load(svm_path)
        self.scaler = joblib.load(scaler_path)

        logger.info(
            "TemporalSVMInference initialised | window_length=%d stride=%d labels=%s",
            self.window_length,
            self.stride,
            list(self.label_to_idx.keys()),
        )

    def infer(self, features: np.ndarray, fps: float) -> List[Dict[str, Any]]:
        """Run sliding-window SVM inference on a feature sequence.

        Parameters
        ----------
        features : np.ndarray
            Shape (T, 11) feature matrix where T is the number of frames.
        fps : float
            Frame rate of the video. Used to calculate timestamps.

        Returns
        -------
        List[Dict[str, Any]]
            List of window-level predictions.
        """
        T, num_feats = features.shape
        if num_feats != 11:
            raise ValueError(f"Features must have exactly 11 columns, got shape {features.shape}")

        predictions: List[Dict[str, Any]] = []

        # Find starting indices for each window
        start_indices: list[int] = []
        i = 0
        while i + self.window_length <= T:
            start_indices.append(i)
            i += self.stride

        # If there are remaining trailing frames, add a final window
        # only if there are enough frames to make it meaningful (e.g. at least half a window length)
        remaining = T - i
        if remaining >= self.window_length // 2:
            start_indices.append(T - self.window_length)

        for w_idx, start_idx in enumerate(start_indices):
            end_idx = start_idx + self.window_length
            window_feats = features[start_idx:end_idx]

            # Aggregate window to 22-dimensional feature vector
            mean_vec = window_feats.mean(axis=0)          # (11,)
            std_vec = window_feats.std(axis=0, ddof=0)    # (11,) - population std matching training
            x = np.concatenate([mean_vec, std_vec]).reshape(1, -1)  # (1, 22)

            # Scale and classify
            x_scaled = self.scaler.transform(x)
            proba = self.svm.predict_proba(x_scaled)[0]
            max_idx = int(proba.argmax())
            max_conf = float(proba[max_idx])

            # Use confidence threshold (e.g. 0.45). If too low, fallback to Viewing
            confidence_threshold = 0.45
            viewing_idx = self.label_to_idx.get("Viewing", 0)
            
            # Check physical constraint: if hand is completely outside all shelf ROIs (shelf_id == -1) for the entire window,
            # override prediction to Viewing.
            shelf_ids = window_feats[:, 6]
            is_outside = np.all(shelf_ids == -1.0)

            if is_outside or (max_conf < confidence_threshold):
                cls_idx = viewing_idx
                confidence = 1.0
                pred_action = "Viewing"
                prob_dict = {k: 0.0 for k in self.label_to_idx}
                prob_dict["Viewing"] = 1.0
            else:
                cls_idx = max_idx
                confidence = max_conf
                pred_action = self.idx_to_label.get(cls_idx, "Unknown")
                prob_dict = {self.idx_to_label[i]: float(proba[i]) for i in range(len(proba)) if i in self.idx_to_label}

            predictions.append(
                {
                    "window_index": w_idx,
                    "start_frame": start_idx,
                    "end_frame": end_idx - 1,
                    "start_time": round(start_idx / fps, 3),
                    "end_time": round((end_idx - 1) / fps, 3),
                    "predicted_action": pred_action,
                    "predicted_class_idx": cls_idx,
                    "confidence": round(confidence, 4),
                    "probabilities": {k: round(v, 4) for k, v in prob_dict.items()},
                }
            )

        return predictions
