"""
classifier/evaluator.py
========================
Evaluation module for all three classifiers.

Computes the following metrics on the test split:
    - Accuracy
    - Precision (macro average)
    - Recall (macro average)
    - F1 Score (macro average)
    - Confusion Matrix (saved as PNG)
    - Classification Report (saved as text file)

All outputs are saved to ``outputs/metrics/`` and ``outputs/plots/``.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

import joblib
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import yaml
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from torch.utils.data import DataLoader

from classifier.dataset import RetailSequenceDataset
from classifier.feature_loader import FeatureLoader
from classifier.gru_model import GRUClassifier
from classifier.svm_model import SVMClassifier
from classifier.xgboost_model import XGBoostClassifier

logger = logging.getLogger(__name__)

_SUPPORTED = ("svm", "xgboost", "gru")


class ClassifierEvaluator:
    """Evaluates a trained classifier on the test split.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    features_dir:
        Directory containing CSV / NPY feature files.
    models_dir:
        Directory where trained models are stored.
    metrics_dir:
        Directory where metric JSON and reports are written.
    plots_dir:
        Directory where plots (confusion matrix) are saved.

    Examples
    --------
    >>> evaluator = ClassifierEvaluator()
    >>> metrics = evaluator.evaluate("svm")
    >>> print(metrics["accuracy"], metrics["f1_macro"])
    """

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        features_dir: str | Path = "outputs/features",
        models_dir: str | Path = "outputs/models",
        metrics_dir: str | Path = "outputs/metrics",
        plots_dir: str | Path = "outputs/plots",
    ) -> None:
        self._classifier_config = Path(classifier_config)
        self._models_dir = Path(models_dir)
        self._metrics_dir = Path(metrics_dir)
        self._plots_dir = Path(plots_dir)
        self._metrics_dir.mkdir(parents=True, exist_ok=True)
        self._plots_dir.mkdir(parents=True, exist_ok=True)

        with self._classifier_config.open("r") as fh:
            cfg = yaml.safe_load(fh)

        self._idx_to_label: Dict[int, str] = {
            int(v): k for k, v in cfg["label_to_idx"].items()
        }
        self._class_names: List[str] = [
            self._idx_to_label[i] for i in range(len(self._idx_to_label))
        ]
        self._gru_batch_size: int = int(cfg.get("gru", {}).get("batch_size", 32))

        self._loader = FeatureLoader(
            classifier_config=classifier_config,
            features_dir=features_dir,
            models_dir=models_dir,
        )

        logger.info(
            "ClassifierEvaluator initialised | classes=%s", self._class_names
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def evaluate(self, classifier_name: str) -> Dict[str, float]:
        """Evaluate a trained classifier on the test split.

        Parameters
        ----------
        classifier_name:
            One of ``"svm"``, ``"xgboost"``, ``"gru"``.

        Returns
        -------
        Dict[str, float]
            Dictionary with keys: ``accuracy``, ``precision``, ``recall``,
            ``f1_macro``.
        """
        name = classifier_name.lower()
        if name not in _SUPPORTED:
            raise ValueError(f"Unsupported classifier '{name}'.")

        y_true, y_pred = self._get_predictions(name)
        metrics = self._compute_metrics(y_true, y_pred)

        self._save_metrics(name, metrics)
        self._save_classification_report(name, y_true, y_pred)
        self._save_confusion_matrix(name, y_true, y_pred)

        logger.info(
            "Evaluation complete | classifier=%s accuracy=%.4f f1_macro=%.4f",
            name, metrics["accuracy"], metrics["f1_macro"],
        )
        return metrics

    # ── Prediction loading ────────────────────────────────────────────────────

    def _get_predictions(self, name: str):
        if name == "svm":
            return self._predict_svm()
        elif name == "xgboost":
            return self._predict_xgboost()
        else:
            return self._predict_gru()

    def _predict_svm(self):
        model_path = self._models_dir / "svm.joblib"
        if not model_path.exists():
            raise FileNotFoundError(f"SVM model not found: {model_path}")
        clf = SVMClassifier.load(model_path)
        _, _, _, _, X_te, y_te = self._loader.load("svm")
        return y_te, clf.predict(X_te)

    def _predict_xgboost(self):
        model_path = self._models_dir / "xgboost.joblib"
        if not model_path.exists():
            raise FileNotFoundError(f"XGBoost model not found: {model_path}")
        clf = XGBoostClassifier.load(model_path)
        _, _, _, _, X_te, y_te = self._loader.load("xgboost")
        return y_te, clf.predict(X_te)

    def _predict_gru(self):
        model_path = self._models_dir / "gru.pt"
        if not model_path.exists():
            raise FileNotFoundError(f"GRU model not found: {model_path}")
        clf = GRUClassifier.load(model_path)
        seqs_te, lbls_te = self._loader.load_sequences("Test")
        ds_test = RetailSequenceDataset.from_config(
            seqs_te, lbls_te, self._classifier_config
        )
        loader = DataLoader(
            ds_test, batch_size=self._gru_batch_size, shuffle=False
        )
        preds, _ = clf.predict(loader)
        return np.array(lbls_te, dtype=np.int64), preds

    # ── Metrics ───────────────────────────────────────────────────────────────

    def _compute_metrics(
        self, y_true: np.ndarray, y_pred: np.ndarray
    ) -> Dict[str, float]:
        return {
            "accuracy":  float(accuracy_score(y_true, y_pred)),
            "precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
            "recall":    float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
            "f1_macro":  float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        }

    # ── Saving ────────────────────────────────────────────────────────────────

    def _save_metrics(self, name: str, metrics: Dict[str, float]) -> None:
        path = self._metrics_dir / f"{name}_metrics.json"
        with path.open("w") as fh:
            json.dump(metrics, fh, indent=2)
        logger.info("Metrics saved → %s", path)

    def _save_classification_report(
        self,
        name: str,
        y_true: np.ndarray,
        y_pred: np.ndarray,
    ) -> None:
        report = classification_report(
            y_true, y_pred, target_names=self._class_names, zero_division=0
        )
        path = self._metrics_dir / f"{name}_classification_report.txt"
        path.write_text(report)
        logger.info("Classification report saved → %s", path)

    def _save_confusion_matrix(
        self,
        name: str,
        y_true: np.ndarray,
        y_pred: np.ndarray,
    ) -> None:
        cm = confusion_matrix(y_true, y_pred)
        fig, ax = plt.subplots(figsize=(7, 6))
        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=self._class_names,
            yticklabels=self._class_names,
            ax=ax,
        )
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")
        ax.set_title(f"{name.upper()} — Confusion Matrix")
        plt.tight_layout()
        path = self._plots_dir / f"{name}_confusion_matrix.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        logger.info("Confusion matrix saved → %s", path)
