"""
classifier/feature_loader.py
=============================
Loads the shared feature dataset produced by ``SequenceBuilder`` and
prepares split-aware arrays for each classifier type.

The same on-disk files are used for all three classifiers — no data is
ever re-extracted.  Classifier-specific preprocessing (scaling) happens
here, at load time, not during feature extraction.

Loading strategy
----------------
CSV → SVM
    Reads all per-frame CSVs for the requested split.  Groups rows by
    video (stem).  Computes per-video statistical aggregates (mean + std
    of each of the 11 features → 22-dimensional vector per video).
    Applies ``StandardScaler`` fitted **only** on the train split and
    serialised to disk so the same scaler is used at inference time.

CSV → XGBoost
    Identical aggregation to SVM but returns raw (unscaled) vectors.

NPY → GRU
    Reads per-video ``.npy`` files (shape ``(T, 11)``).  Returns them as
    a list of NumPy arrays along with integer labels.  The GRU dataset
    class handles windowing and padding.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import yaml
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _aggregate_video_features(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """Aggregate per-frame CSV rows into one vector per video.

    For each video (grouped by the CSV filename / stem stored in
    ``_video_stem`` column), computes the mean and standard deviation
    of each of the 11 feature columns, yielding a 22-dimensional vector.

    Parameters
    ----------
    df:
        DataFrame with columns ``[feature_cols..., label, video_stem]``.

    Returns
    -------
    X : np.ndarray, shape (n_videos, 22)
    y : np.ndarray, shape (n_videos,) — integer class labels
    """
    from perception.feature_extractor import FEATURE_NAMES

    records: List[np.ndarray] = []
    labels: List[int] = []

    for _, group in df.groupby("video_stem", sort=True):
        feat_matrix = group[FEATURE_NAMES].values.astype(np.float32)
        mean_vec = feat_matrix.mean(axis=0)
        std_vec = feat_matrix.std(axis=0, ddof=0)
        records.append(np.concatenate([mean_vec, std_vec]))
        labels.append(int(group["label_idx"].iloc[0]))

    X = np.stack(records, axis=0)
    y = np.array(labels, dtype=np.int64)
    return X, y


# ── Feature Loader ────────────────────────────────────────────────────────────

class FeatureLoader:
    """Loads the shared feature dataset for a given classifier type.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    features_dir:
        Directory containing the CSV and NPY files produced by
        ``SequenceBuilder`` (default: ``"outputs/features"``).
    models_dir:
        Directory where the fitted ``StandardScaler`` is cached
        (default: ``"outputs/models"``).

    Examples
    --------
    >>> loader = FeatureLoader()
    >>> X_tr, y_tr, X_va, y_va, X_te, y_te = loader.load("svm")
    >>> sequences_tr, labels_tr = loader.load_sequences("train")
    """

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        features_dir: str | Path = "outputs/features",
        models_dir: str | Path = "outputs/models",
    ) -> None:
        classifier_config = Path(classifier_config)
        if not classifier_config.exists():
            raise FileNotFoundError(f"Classifier config not found: {classifier_config}")

        with classifier_config.open("r") as fh:
            cfg = yaml.safe_load(fh)

        self._label_to_idx: Dict[str, int] = {
            k: int(v) for k, v in cfg["label_to_idx"].items()
        }
        self._features_dir = Path(features_dir)
        self._models_dir = Path(models_dir)
        self._models_dir.mkdir(parents=True, exist_ok=True)

        logger.info(
            "FeatureLoader initialised | features_dir=%s classes=%d",
            self._features_dir,
            len(self._label_to_idx),
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def load(
        self, classifier: str
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Load train / validation / test splits for SVM or XGBoost.

        Parameters
        ----------
        classifier:
            One of ``"svm"`` or ``"xgboost"``.

        Returns
        -------
        X_train, y_train, X_val, y_val, X_test, y_test : np.ndarray
            Feature matrices (n_samples, 22) and integer label vectors.
        """
        if classifier not in ("svm", "xgboost"):
            raise ValueError(
                f"load() only supports 'svm' and 'xgboost'. "
                f"For GRU use load_sequences(). Got: '{classifier}'"
            )

        scale = classifier == "svm"

        X_train, y_train = self._load_csv_split("Train", scale=False)
        X_val, y_val = self._load_csv_split("Validation", scale=False)
        X_test, y_test = self._load_csv_split("Test", scale=False)

        if scale:
            X_train, X_val, X_test = self._apply_scaler(
                X_train, X_val, X_test
            )

        logger.info(
            "Loaded %s splits → train=%s val=%s test=%s",
            classifier.upper(),
            X_train.shape,
            X_val.shape,
            X_test.shape,
        )
        return X_train, y_train, X_val, y_val, X_test, y_test

    def load_sequences(
        self, split: str
    ) -> Tuple[List[np.ndarray], List[int]]:
        """Load raw NPY sequences for GRU (one array per video).

        Parameters
        ----------
        split:
            One of ``"Train"``, ``"Validation"``, ``"Test"``.

        Returns
        -------
        sequences : List[np.ndarray]
            Each element has shape ``(T_i, 11)`` — variable length.
        labels : List[int]
            Integer class label per sequence.
        """
        split_dir = self._features_dir / split
        if not split_dir.exists():
            raise FileNotFoundError(
                f"Feature split directory not found: {split_dir}. "
                "Run 'python main.py extract' first."
            )

        sequences: List[np.ndarray] = []
        labels: List[int] = []

        for npy_path in sorted(split_dir.glob("*.npy")):
            label_str = self._label_from_stem(npy_path.stem)
            if label_str is None:
                logger.warning("Cannot infer label from stem '%s'; skipping.", npy_path.stem)
                continue
            seq = np.load(npy_path).astype(np.float32)  # (T, 11)
            sequences.append(seq)
            labels.append(self._label_to_idx[label_str])

        logger.info(
            "Loaded %s NPY sequences | split=%s count=%d",
            "GRU",
            split,
            len(sequences),
        )
        return sequences, labels

    # ── Private helpers ───────────────────────────────────────────────────────

    def _load_csv_split(
        self, split: str, scale: bool
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Load and aggregate all CSVs for one split into (X, y)."""
        split_dir = self._features_dir / split
        if not split_dir.exists():
            raise FileNotFoundError(
                f"Feature split directory not found: {split_dir}. "
                "Run 'python main.py extract' first."
            )

        dfs: List[pd.DataFrame] = []
        for csv_path in sorted(split_dir.glob("*.csv")):
            df = pd.read_csv(csv_path)
            df["video_stem"] = csv_path.stem
            dfs.append(df)

        if not dfs:
            raise RuntimeError(
                f"No CSV feature files found in {split_dir}."
            )

        combined = pd.concat(dfs, ignore_index=True)
        combined["label_idx"] = combined["label"].map(self._label_to_idx)

        missing = combined["label_idx"].isna().sum()
        if missing > 0:
            unknown = combined.loc[combined["label_idx"].isna(), "label"].unique()
            raise ValueError(
                f"{missing} rows have unknown labels: {unknown}. "
                "Check classifier.yaml label_to_idx mapping."
            )

        X, y = _aggregate_video_features(combined)
        return X, y

    def _apply_scaler(
        self,
        X_train: np.ndarray,
        X_val: np.ndarray,
        X_test: np.ndarray,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Fit StandardScaler on train, transform val and test.

        The fitted scaler is saved to disk for inference reuse.
        """
        scaler_path = self._models_dir / "standard_scaler.joblib"

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_val_s = scaler.transform(X_val)
        X_test_s = scaler.transform(X_test)

        joblib.dump(scaler, scaler_path)
        logger.info("StandardScaler fitted and saved → %s", scaler_path)

        return (
            X_train_s.astype(np.float32),
            X_val_s.astype(np.float32),
            X_test_s.astype(np.float32),
        )

    def _label_from_stem(self, stem: str) -> Optional[str]:
        stem = stem.lower()

        if "viewing" in stem:
            return "Viewing"

        if "touching" in stem:
            return "Touching"

        if "picking" in stem and "putting" in stem:
            return "Picking & Putting"

        if "picking" in stem and "returning" in stem:
            return "Picking & Returning"

        return None
