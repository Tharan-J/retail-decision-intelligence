"""
classifier/xgboost_model.py
============================
XGBoost classifier for retail action recognition.

Uses ``xgb.XGBClassifier`` with ``RandomizedSearchCV`` over the
hyperparameter grid in ``classifier.yaml``.  Raw (unscaled) features
are passed directly — no ``StandardScaler`` is applied.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
import yaml
from sklearn.model_selection import RandomizedSearchCV
from xgboost import XGBClassifier

logger = logging.getLogger(__name__)


class XGBoostClassifier:
    """XGBoost action classifier with randomised hyperparameter search."""

    NAME = "xgboost"

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
    ) -> None:
        config_path = Path(classifier_config)
        if not config_path.exists():
            raise FileNotFoundError(f"Classifier config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        xgb_cfg = cfg["xgboost"]
        n_classes = len(cfg["label_to_idx"])

        self._param_dist: Dict[str, Any] = {
            "n_estimators":     xgb_cfg["n_estimators"],
            "max_depth":        xgb_cfg["max_depth"],
            "learning_rate":    xgb_cfg["learning_rate"],
            "subsample":        xgb_cfg["subsample"],
            "colsample_bytree": xgb_cfg["colsample_bytree"],
        }
        self._n_iter: int = int(xgb_cfg.get("n_iter", 20))
        self._cv_folds: int = int(xgb_cfg.get("cv_folds", 5))

        self._base_model = XGBClassifier(
            objective="multi:softprob",
            num_class=n_classes,
            eval_metric="mlogloss",
            random_state=42,
            n_jobs=-1,
        )

        self._search: Optional[RandomizedSearchCV] = None
        self._best_estimator: Optional[XGBClassifier] = None
        self._is_fitted: bool = False

        logger.info(
            "XGBoostClassifier initialised | n_iter=%d cv_folds=%d n_classes=%d",
            self._n_iter, self._cv_folds, n_classes,
        )

    # ── Training ──────────────────────────────────────────────────────────────

    def fit(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> "XGBoostClassifier":
        """Fit with randomised hyperparameter search on raw features."""
        logger.info(
            "XGBoost: starting RandomizedSearchCV | train_samples=%d n_iter=%d",
            len(X_train), self._n_iter,
        )

        self._search = RandomizedSearchCV(
            estimator=self._base_model,
            param_distributions=self._param_dist,
            n_iter=self._n_iter,
            scoring="f1_macro",
            cv=self._cv_folds,
            random_state=42,
            n_jobs=-1,
            verbose=1,
            refit=True,
        )
        self._search.fit(X_train, y_train)
        self._best_estimator = self._search.best_estimator_
        self._is_fitted = True

        logger.info(
            "XGBoost: best params=%s cv_score=%.4f",
            self._search.best_params_,
            self._search.best_score_,
        )

        # Log top-5 feature importances.
        importances = self._best_estimator.feature_importances_
        top5 = np.argsort(importances)[::-1][:5]
        logger.info(
            "XGBoost: top-5 importance indices=%s scores=%s",
            top5.tolist(),
            importances[top5].round(4).tolist(),
        )

        if X_val is not None and y_val is not None:
            val_score = self._best_estimator.score(X_val, y_val)
            logger.info("XGBoost: validation accuracy=%.4f", val_score)

        return self

    # ── Inference ─────────────────────────────────────────────────────────────

    def predict(self, X: np.ndarray) -> np.ndarray:
        self._assert_fitted()
        return self._best_estimator.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        self._assert_fitted()
        return self._best_estimator.predict_proba(X)

    @property
    def feature_importances_(self) -> Optional[np.ndarray]:
        if self._best_estimator is None:
            return None
        return self._best_estimator.feature_importances_

    # ── Serialisation ─────────────────────────────────────────────────────────

    def save(self, path: str | Path) -> Path:
        self._assert_fitted()
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self._best_estimator, path)
        logger.info("XGBoostClassifier saved → %s", path)
        return path

    @classmethod
    def load(cls, path: str | Path) -> "XGBoostClassifier":
        obj = cls.__new__(cls)
        obj._best_estimator = joblib.load(path)
        obj._search = None
        obj._is_fitted = True
        logger.info("XGBoostClassifier loaded ← %s", path)
        return obj

    def _assert_fitted(self) -> None:
        if not self._is_fitted or self._best_estimator is None:
            raise RuntimeError(
                "XGBoostClassifier is not fitted. Call .fit() or .load() first."
            )

    @property
    def best_params(self) -> Optional[Dict[str, Any]]:
        if self._search is None:
            return None
        return self._search.best_params_
