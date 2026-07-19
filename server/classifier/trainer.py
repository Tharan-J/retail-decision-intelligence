"""
classifier/trainer.py
=====================
Unified training interface for all three classifiers.

``ClassifierTrainer`` provides a single ``train(classifier_name)`` method
that:
1. Loads the correct feature split via ``FeatureLoader``.
2. Instantiates the correct classifier class.
3. Calls the classifier-specific ``fit()`` method.
4. Saves the trained model to ``outputs/models/``.
5. Writes a structured training log to ``outputs/metrics/``.

This is the single entry point for training — ``main.py`` delegates to it
rather than constructing classifiers directly.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from rich.console import Console
from torch.utils.data import DataLoader

from classifier.dataset import RetailSequenceDataset
from classifier.feature_loader import FeatureLoader
from classifier.gru_model import GRUClassifier
from classifier.svm_model import SVMClassifier
from classifier.xgboost_model import XGBoostClassifier

logger = logging.getLogger(__name__)
console = Console()

_SUPPORTED = ("svm", "xgboost", "gru")


class ClassifierTrainer:
    """Trains any of the three supported classifiers from the shared feature dataset.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    features_dir:
        Directory containing CSV / NPY feature files.
    models_dir:
        Directory where trained models are saved.
    metrics_dir:
        Directory where training logs are written.

    Examples
    --------
    >>> trainer = ClassifierTrainer()
    >>> trainer.train("svm")
    >>> trainer.train("xgboost")
    >>> trainer.train("gru")
    """

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        features_dir: str | Path = "outputs/features",
        models_dir: str | Path = "outputs/models",
        metrics_dir: str | Path = "outputs/metrics",
    ) -> None:
        self._classifier_config = Path(classifier_config)
        self._models_dir = Path(models_dir)
        self._metrics_dir = Path(metrics_dir)
        self._models_dir.mkdir(parents=True, exist_ok=True)
        self._metrics_dir.mkdir(parents=True, exist_ok=True)

        with self._classifier_config.open("r") as fh:
            cfg = yaml.safe_load(fh)
        gru_cfg = cfg.get("gru", {})
        self._gru_batch_size: int = int(gru_cfg.get("batch_size", 32))

        self._loader = FeatureLoader(
            classifier_config=classifier_config,
            features_dir=features_dir,
            models_dir=models_dir,
        )

        logger.info("ClassifierTrainer initialised.")

    # ── Public API ────────────────────────────────────────────────────────────

    def train(self, classifier_name: str) -> Path:
        """Train a classifier and save it to disk.

        Parameters
        ----------
        classifier_name:
            One of ``"svm"``, ``"xgboost"``, ``"gru"``.

        Returns
        -------
        Path
            Path to the saved model file.
        """
        name = classifier_name.lower()
        if name not in _SUPPORTED:
            raise ValueError(
                f"Unsupported classifier '{name}'. "
                f"Choose from: {_SUPPORTED}"
            )

        console.rule(f"[bold cyan]Training {name.upper()}")
        t_start = time.perf_counter()

        if name == "svm":
            model_path = self._train_svm()
        elif name == "xgboost":
            model_path = self._train_xgboost()
        else:
            model_path = self._train_gru()

        elapsed = time.perf_counter() - t_start
        console.print(
            f"[bold green]✓ {name.upper()} training complete "
            f"in {elapsed:.1f}s → {model_path}"
        )
        self._write_training_log(name, elapsed)
        return model_path

    # ── Classifier-specific training ──────────────────────────────────────────

    def _train_svm(self) -> Path:
        X_tr, y_tr, X_va, y_va, _, _ = self._loader.load("svm")
        clf = SVMClassifier(self._classifier_config)
        clf.fit(X_tr, y_tr, X_va, y_va)
        path = self._models_dir / "svm.joblib"
        return clf.save(path)

    def _train_xgboost(self) -> Path:
        X_tr, y_tr, X_va, y_va, _, _ = self._loader.load("xgboost")

        import numpy as np
        print("Train labels:", np.unique(y_tr))
        print("Counts:", np.bincount(y_tr))

        clf = XGBoostClassifier(self._classifier_config)
        clf.fit(X_tr, y_tr, X_va, y_va)

        path = self._models_dir / "xgboost.joblib"
        return clf.save(path)

    def _train_gru(self) -> Path:
        seqs_tr, lbls_tr = self._loader.load_sequences("Train")
        seqs_va, lbls_va = self._loader.load_sequences("Validation")

        ds_train = RetailSequenceDataset.from_config(
            seqs_tr, lbls_tr, self._classifier_config
        )
        ds_val = RetailSequenceDataset.from_config(
            seqs_va, lbls_va, self._classifier_config
        )

        train_loader = DataLoader(
            ds_train,
            batch_size=self._gru_batch_size,
            shuffle=True,
            num_workers=0,
            pin_memory=False,
        )
        val_loader = DataLoader(
            ds_val,
            batch_size=self._gru_batch_size,
            shuffle=False,
            num_workers=0,
        )

        checkpoint_path = self._models_dir / "gru.pt"
        clf = GRUClassifier(self._classifier_config)
        clf.fit(train_loader, val_loader, checkpoint_path=checkpoint_path)
        return checkpoint_path

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _write_training_log(self, name: str, elapsed_s: float) -> None:
        """Write a minimal JSON training log."""
        log = {"classifier": name, "training_time_s": round(elapsed_s, 2)}
        log_path = self._metrics_dir / f"{name}_training_log.json"
        with log_path.open("w") as fh:
            json.dump(log, fh, indent=2)
        logger.info("Training log written → %s", log_path)
