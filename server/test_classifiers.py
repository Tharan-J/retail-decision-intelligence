"""
test_classifiers.py
===================

Test a single extracted retail-behaviour feature sequence against
SVM, XGBoost, and GRU classifiers.

Expected input:
    .npy feature file with shape (T, 11)

The script:
    1. Loads the raw (T, 11) feature sequence.
    2. Aggregates mean + std -> (1, 22) for SVM / XGBoost.
    3. Loads the saved StandardScaler for SVM.
    4. Runs SVM prediction.
    5. Runs XGBoost prediction.
    6. Runs GRU sequence prediction.
    7. Displays predicted class and confidence for all models.

Usage:
    python test_classifiers.py \
        --feature outputs/features/Test/Viewing_01.npy

Optional:
    python test_classifiers.py \
        --feature outputs/features/Test/Viewing_01.npy \
        --models-dir outputs/models \
        --config configs/classifier.yaml
"""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import yaml

from classifier.svm_model import SVMClassifier
from classifier.xgboost_model import XGBoostClassifier
from classifier.gru_model import GRUClassifier


def load_labels(config_path: Path):
    """Load class index -> label mapping."""

    with config_path.open("r") as fh:
        cfg = yaml.safe_load(fh)

    label_to_idx = cfg["label_to_idx"]

    idx_to_label = {
        int(idx): label
        for label, idx in label_to_idx.items()
    }

    return idx_to_label


def load_sequence(feature_path: Path) -> np.ndarray:
    """Load raw feature sequence from NPY."""

    if not feature_path.exists():
        raise FileNotFoundError(
            f"Feature file not found: {feature_path}"
        )

    if feature_path.suffix.lower() != ".npy":
        raise ValueError(
            "Input must be an .npy feature file with shape (T, 11)."
        )

    sequence = np.load(feature_path).astype(np.float32)

    if sequence.ndim != 2:
        raise ValueError(
            f"Expected 2-D array (T, 11), got shape {sequence.shape}"
        )

    if sequence.shape[1] != 11:
        raise ValueError(
            f"Expected 11 features per frame, "
            f"got {sequence.shape[1]}"
        )

    return sequence


def aggregate_sequence(sequence: np.ndarray) -> np.ndarray:
    """
    Convert (T, 11) temporal sequence into the same
    22-dimensional representation used during
    SVM / XGBoost training.

    Output:
        (1, 22)
    """

    mean_vec = sequence.mean(axis=0)
    std_vec = sequence.std(axis=0, ddof=0)

    aggregated = np.concatenate(
        [mean_vec, std_vec]
    )

    return aggregated.reshape(1, -1)


def test_svm(
    X: np.ndarray,
    models_dir: Path,
    idx_to_label: dict,
):
    """Test feature vector using saved SVM."""

    model_path = models_dir / "svm.joblib"
    scaler_path = models_dir / "standard_scaler.joblib"

    if not model_path.exists():
        raise FileNotFoundError(
            f"SVM model not found: {model_path}"
        )

    if not scaler_path.exists():
        raise FileNotFoundError(
            f"StandardScaler not found: {scaler_path}"
        )

    # IMPORTANT:
    # Load the scaler fitted during training.
    # Do NOT fit a new scaler here.
    scaler = joblib.load(scaler_path)

    X_scaled = scaler.transform(X)

    clf = SVMClassifier.load(model_path)

    prediction = clf.predict(X_scaled)[0]

    probabilities = clf.predict_proba(X_scaled)[0]

    confidence = float(
        probabilities[int(prediction)]
    )

    return {
        "model": "SVM",
        "class_idx": int(prediction),
        "label": idx_to_label[int(prediction)],
        "confidence": confidence,
    }


def test_xgboost(
    X: np.ndarray,
    models_dir: Path,
    idx_to_label: dict,
):
    """Test feature vector using saved XGBoost."""

    model_path = models_dir / "xgboost.joblib"

    if not model_path.exists():
        raise FileNotFoundError(
            f"XGBoost model not found: {model_path}"
        )

    clf = XGBoostClassifier.load(model_path)

    prediction = clf.predict(X)[0]

    probabilities = clf.predict_proba(X)[0]

    confidence = float(
        probabilities[int(prediction)]
    )

    return {
        "model": "XGBoost",
        "class_idx": int(prediction),
        "label": idx_to_label[int(prediction)],
        "confidence": confidence,
    }


def test_gru(
    sequence: np.ndarray,
    models_dir: Path,
    idx_to_label: dict,
):
    """Test raw temporal sequence using saved GRU."""

    model_path = models_dir / "gru.pt"

    if not model_path.exists():
        raise FileNotFoundError(
            f"GRU model not found: {model_path}"
        )

    clf = GRUClassifier.load(model_path)

    prediction, confidence = clf.predict_sequence(
        sequence
    )

    return {
        "model": "GRU",
        "class_idx": int(prediction),
        "label": idx_to_label[int(prediction)],
        "confidence": float(confidence),
    }


def print_result(result: dict):
    """Pretty-print one model prediction."""

    print(
        f"{result['model']:<10} | "
        f"{result['label']:<25} | "
        f"Confidence: {result['confidence']:.4f} "
        f"({result['confidence'] * 100:.2f}%)"
    )


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Test a single retail behaviour feature "
            "sequence against SVM, XGBoost and GRU."
        )
    )

    parser.add_argument(
        "--feature",
        required=True,
        type=Path,
        help="Path to .npy feature sequence.",
    )

    parser.add_argument(
        "--models-dir",
        default="outputs/models",
        type=Path,
        help="Directory containing trained models.",
    )

    parser.add_argument(
        "--config",
        default="configs/classifier.yaml",
        type=Path,
        help="Path to classifier.yaml.",
    )

    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("Retail Behaviour Classifier Test")
    print("=" * 70)

    # -----------------------------------
    # Load feature sequence
    # -----------------------------------

    sequence = load_sequence(args.feature)

    print(f"\nFeature file : {args.feature}")
    print(f"Sequence shape: {sequence.shape}")

    # -----------------------------------
    # Load labels
    # -----------------------------------

    idx_to_label = load_labels(args.config)

    print(f"Classes       : {list(idx_to_label.values())}")

    # -----------------------------------
    # Aggregate for classical ML
    # -----------------------------------

    X = aggregate_sequence(sequence)

    print(f"SVM/XGB input : {X.shape}")
    print(f"GRU input     : {sequence.shape}")

    # -----------------------------------
    # Run classifiers
    # -----------------------------------

    results = []

    try:
        results.append(
            test_svm(
                X,
                args.models_dir,
                idx_to_label,
            )
        )
    except Exception as exc:
        print(f"\nSVM ERROR: {exc}")

    try:
        results.append(
            test_xgboost(
                X,
                args.models_dir,
                idx_to_label,
            )
        )
    except Exception as exc:
        print(f"\nXGBOOST ERROR: {exc}")

    try:
        results.append(
            test_gru(
                sequence,
                args.models_dir,
                idx_to_label,
            )
        )
    except Exception as exc:
        print(f"\nGRU ERROR: {exc}")

    # -----------------------------------
    # Display results
    # -----------------------------------

    print("\n" + "-" * 70)
    print("PREDICTIONS")
    print("-" * 70)

    for result in results:
        print_result(result)

    # -----------------------------------
    # Best confidence
    # -----------------------------------

    if results:

        best = max(
            results,
            key=lambda x: x["confidence"]
        )

        print("\n" + "-" * 70)

        print(
            f"Highest-confidence prediction: "
            f"{best['model']} -> "
            f"{best['label']} "
            f"({best['confidence'] * 100:.2f}%)"
        )

    print("=" * 70)


if __name__ == "__main__":
    main()