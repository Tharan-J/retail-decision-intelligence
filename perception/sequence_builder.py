"""
perception/sequence_builder.py
===============================
Converts a list of ``FrameFeatures`` objects into the shared on-disk
feature dataset consumed by all three classifiers.

Output files per video
-----------------------
``{video_stem}.csv``
    One row per processed frame.  Column order:
    ``frame_idx | left_wrist_x | left_wrist_y | right_wrist_x |
    right_wrist_y | body_center_x | body_center_y | shelf_id |
    shelf_row | shelf_col | hand_velocity | hand_acceleration | label``

``{video_stem}.npy``
    NumPy float32 array of shape ``(T, 11)`` — the raw feature matrix
    for GRU consumption.  Does NOT include ``frame_idx`` or ``label``.

No metadata JSON is written.
"""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import List

import numpy as np

from perception.feature_extractor import FEATURE_NAMES, FrameFeatures

logger = logging.getLogger(__name__)

# Fixed CSV column order.
_CSV_COLUMNS: List[str] = ["frame_idx"] + FEATURE_NAMES + ["label"]


class SequenceBuilder:
    """Serialises a per-video feature sequence to CSV and NPY files.

    Parameters
    ----------
    output_dir:
        Root directory under which feature files are written.
        Actual files land in ``{output_dir}/features/``.

    Examples
    --------
    >>> builder = SequenceBuilder(output_dir="outputs")
    >>> builder.build(features, label="Viewing", video_stem="Viewing_01")
    outputs/features/Viewing_01.csv
    outputs/features/Viewing_01.npy
    """

    def __init__(self, output_dir: str | Path = "outputs") -> None:
        self._features_dir = Path(output_dir) / "features"
        self._features_dir.mkdir(parents=True, exist_ok=True)
        logger.info(
            "SequenceBuilder initialised | output_dir=%s", self._features_dir
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def build(
        self,
        features: List[FrameFeatures],
        label: str,
        video_stem: str,
    ) -> tuple[Path, Path]:
        """Write CSV and NPY files for one video.

        Parameters
        ----------
        features:
            List of ``FrameFeatures`` — one object per processed frame,
            in temporal order.
        label:
            Canonical action label string (e.g. ``"Viewing"``).
        video_stem:
            Filename stem used for output files (e.g. ``"Viewing_01"``).

        Returns
        -------
        tuple[Path, Path]
            ``(csv_path, npy_path)`` of the written files.

        Raises
        ------
        ValueError
            If ``features`` is empty.
        """
        if not features:
            raise ValueError(
                f"Cannot build sequence for '{video_stem}': feature list is empty."
            )

        csv_path = self._write_csv(features, label, video_stem)
        npy_path = self._write_npy(features, video_stem)

        logger.info(
            "SequenceBuilder | wrote %d frames | video=%s | label=%s",
            len(features),
            video_stem,
            label,
        )
        return csv_path, npy_path

    # ── Private helpers ───────────────────────────────────────────────────────

    def _write_csv(
        self,
        features: List[FrameFeatures],
        label: str,
        stem: str,
    ) -> Path:
        """Write the per-frame CSV file.

        One row per processed frame.  Column order:
        ``frame_idx, <11 feature names>, label``.
        """
        csv_path = self._features_dir / f"{stem}.csv"
        with csv_path.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=_CSV_COLUMNS)
            writer.writeheader()
            for ff in features:
                row = ff.to_dict()
                row["label"] = label
                writer.writerow(row)

        logger.debug("CSV written → %s (%d rows)", csv_path, len(features))
        return csv_path

    def _write_npy(
        self,
        features: List[FrameFeatures],
        stem: str,
    ) -> Path:
        """Write the raw feature matrix as a NumPy file.

        Shape: ``(T, 11)`` float32 where T = number of frames.
        ``frame_idx`` and ``label`` are NOT included.
        """
        matrix = np.stack(
            [ff.to_array() for ff in features], axis=0
        ).astype(np.float32)  # (T, 11)

        npy_path = self._features_dir / f"{stem}.npy"
        np.save(npy_path, matrix)

        logger.debug(
            "NPY written → %s shape=%s", npy_path, matrix.shape
        )
        return npy_path
