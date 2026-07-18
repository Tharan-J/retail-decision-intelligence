"""
classifier/svm_model.py
=======================
SVM classifier for retail action recognition.

Wraps a scikit-learn ``Pipeline(StandardScaler, SVC)`` with ``GridSearchCV``
over the hyperparameter grid defined in ``classifier.yaml``.

The ``StandardScaler`` inside this pipeline is **in addition to** the
scaler already applied by ``FeatureLoader`` for SVM.  The scaler here
acts on the already-normalised inputs for extra robustness; alternatively
set ``scale_in_pipeline=False`` when the loader scaler is sufficient.

Probability outputs are enabled so that ``predict_proba`` can be used
for confidence scores in the event output.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
import yaml
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

logger = logging.getLogger(__name__)


class SVMClassifier:
    """SVM-based action classifier.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    scale_in_pipeline:
        When ``True`` (default), includes a ``StandardScaler`` step inside
        the sklearn ``Pipeline``.  Set to ``False`` if the ``FeatureLoader``
        already applied scaling.

    Examples
    --------
    >>> clf = SVMClassifier()
    >>> clf.fit(X_train, y_train, X_val, y_val)
    >>> preds = clf.predict(X_test)
    >>> proba = clf.predict_proba(X_test)
    """

    NAME = "svm"

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        scale_in_pipeline: bool = False,
    ) -> None:
        config_path = Path(classifier_config)
        if not config_path.exists():
            raise FileNotFoundError(f"Classifier config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        svm_cfg = cfg["svm"]
        self._param_grid: Dict[str, Any] = {
            "svc__C":      svm_cfg["C"],
            "svc__kernel": svm_cfg["kernel"],
            "svc__gamma":  svm_cfg["gamma"],
        }
        self._cv_folds: int = int(svm_cfg.get("cv_folds", 5))

        steps = []
        if scale_in_pipeline:
            steps.append(("scaler", StandardScaler()))
        steps.append(("svc", SVC(probability=True, random_state=42)))
        self._pipeline: Pipeline = Pipeline(steps)

        self._grid_search: Optional[GridSearchCV] = None
        self._best_estimator: Optional[Pipeline] = None
        self._is_fitted: bool = False

        logger.info(
            "SVMClassifier initialised | cv_folds=%d param_combinations=%d",
            self._cv_folds,
            len(svm_cfg["C"]) * len(svm_cfg["kernel"]) * len(svm_cfg["gamma"]),
        )

    # ── Training ──────────────────────────────────────────────────────────────

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> "SVMClassifier":
        """Fit with grid search cross-validation on the training split.

        Parameters
        ----------
        X_train, y_train:
            Training features and labels.
        X_val, y_val:
            Validation arrays (logged after fitting but not used for
            grid search; SVM uses CV internally).

        Returns
        -------
        self
        """
        logger.info(
            "SVM: starting GridSearchCV | train_samples=%d folds=%d",
            len(X_train),
            self._cv_folds,
        )

        self._grid_search = GridSearchCV(
            estimator=self._pipeline,
            param_grid=self._param_grid,
            cv=self._cv_folds,
            scoring="f1_macro",
            n_jobs=-1,
            verbose=1,
            refit=True,
        )
        self._grid_search.fit(X_train, y_train)
        self._best_estimator = self._grid_search.best_estimator_
        self._is_fitted = True

        logger.info(
            "SVM: best params=%s cv_score=%.4f",
            self._grid_search.best_params_,
            self._grid_search.best_score_,
        )

        if X_val is not None and y_val is not None:
            val_score = self._best_estimator.score(X_val, y_val)
            logger.info("SVM: validation accuracy=%.4f", val_score)

        return self

    # ── Inference ─────────────────────────────────────────────────────────────

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Return predicted class indices for ``X``."""
        self._assert_fitted()
        return self._best_estimator.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Return class probability matrix of shape ``(n, n_classes)``."""
        self._assert_fitted()
        return self._best_estimator.predict_proba(X)

    # ── Serialisation ─────────────────────────────────────────────────────────

    def save(self, path: str | Path) -> Path:
        """Serialise the fitted estimator with joblib.

        Parameters
        ----------
        path:
            Output file path (e.g. ``"outputs/models/svm.joblib"``).

        Returns
        -------
        Path
            Resolved path of the saved file.
        """
        self._assert_fitted()
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._best_estimator, path)
        logger.info("SVMClassifier saved → %s", path)
        return path

    @classmethod
    def load(cls, path: str | Path) -> "SVMClassifier":
        """Load a previously saved SVM estimator.

        Parameters
        ----------
        path:
            Path to the ``.joblib`` file.

        Returns
        -------
        SVMClassifier
            Instance with ``_best_estimator`` populated and ready for
            ``predict`` / ``predict_proba``.
        """
        path = Path(path)
        obj = cls.__new__(cls)
        obj._best_estimator = joblib.load(path)
        obj._grid_search = None
        obj._is_fitted = True
        logger.info("SVMClassifier loaded ← %s", path)
        return obj

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _assert_fitted(self) -> None:
        if not self._is_fitted or self._best_estimator is None:
            raise RuntimeError(
                "SVMClassifier is not fitted. Call .fit() or .load() first."
            )

    @property
    def best_params(self) -> Optional[Dict[str, Any]]:
        """Return best hyperparameters found by GridSearchCV."""
        if self._grid_search is None:
            return None
        return self._grid_search.best_params_
