"""
classifier/dataset.py
=====================
PyTorch Dataset for GRU sequence classification.

``RetailSequenceDataset`` reads the per-video NPY files produced by
``SequenceBuilder`` (shape ``(T, 11)``) and exposes fixed-length windowed
samples suitable for batched GRU training.

Windowing strategy
------------------
*   Sequences **longer** than ``window_length`` are split into overlapping
    windows using the configured ``stride``.  Each window is an independent
    sample labelled with the video's class.

*   Sequences **shorter** than ``window_length`` are zero-padded at the end
    to reach ``window_length``.  The padded sequence is returned as a single
    sample.

Both ``window_length`` and ``stride`` are read from ``configs/classifier.yaml``.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import yaml
from torch.utils.data import Dataset

logger = logging.getLogger(__name__)


class RetailSequenceDataset(Dataset):
    """Windowed GRU dataset built from per-video NPY feature files.

    Parameters
    ----------
    sequences:
        List of raw per-video arrays, each of shape ``(T_i, 11)``.
        Typically obtained from ``FeatureLoader.load_sequences(split)``.
    labels:
        Integer class label per sequence.  Same length as ``sequences``.
    window_length:
        Fixed sequence length exposed to the GRU.
    stride:
        Step between overlapping windows for sequences longer than
        ``window_length``.
    pad_value:
        Scalar used to zero-pad short sequences.

    Examples
    --------
    >>> loader = FeatureLoader()
    >>> seqs, lbls = loader.load_sequences("Train")
    >>> dataset = RetailSequenceDataset(seqs, lbls, window_length=30, stride=15)
    >>> sample, label = dataset[0]
    >>> sample.shape
    torch.Size([30, 11])
    """

    def __init__(
        self,
        sequences: List[np.ndarray],
        labels: List[int],
        window_length: int = 30,
        stride: int = 15,
        pad_value: float = 0.0,
    ) -> None:
        if len(sequences) != len(labels):
            raise ValueError(
                f"sequences and labels must have the same length. "
                f"Got {len(sequences)} vs {len(labels)}."
            )

        self._window_length = window_length
        self._stride = stride
        self._pad_value = pad_value

        # Expand all sequences into (window, label) pairs.
        self._samples: List[Tuple[np.ndarray, int, int]] = []
        for video_id, (seq, lbl) in enumerate(zip(sequences, labels)):
            windows = self._make_windows(seq)
            for w in windows:
                self._samples.append((w, lbl, video_id))

        logger.info(
            "RetailSequenceDataset | raw_seqs=%d window_length=%d "
            "stride=%d total_windows=%d",
            len(sequences),
            window_length,
            stride,
            len(self._samples),
        )

    # ── Dataset interface ─────────────────────────────────────────────────────

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        """Return ``(window_tensor, label_tensor)`` for one sample.

        Returns
        -------
        window : torch.Tensor, shape (window_length, 11), float32
        label  : torch.Tensor, shape (), int64
        """
        window, label, video_id = self._samples[idx]

        return (
            torch.from_numpy(window.astype(np.float32)),
            torch.tensor(label, dtype=torch.long),
            torch.tensor(video_id, dtype=torch.long),
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _make_windows(self, seq: np.ndarray) -> List[np.ndarray]:
        """Produce fixed-length windows from one variable-length sequence.

        Parameters
        ----------
        seq:
            Array of shape ``(T, 11)``.

        Returns
        -------
        List[np.ndarray]
            One or more arrays, each of shape ``(window_length, 11)``.
        """
        T = seq.shape[0]
        wl = self._window_length

        if T == 0:
            # Edge case: return a single zero-padded window.
            return [np.full((wl, seq.shape[1]), self._pad_value, dtype=np.float32)]

        if T <= wl:
            # Zero-pad to window_length.
            pad_len = wl - T
            padded = np.pad(
                seq,
                pad_width=((0, pad_len), (0, 0)),
                mode="constant",
                constant_values=self._pad_value,
            )
            return [padded.astype(np.float32)]

        # Sliding window for long sequences.
        windows: List[np.ndarray] = []
        start = 0
        while start + wl <= T:
            windows.append(seq[start : start + wl].astype(np.float32))
            start += self._stride

        # Include any trailing partial window by padding.
        if start < T:
            tail = seq[start:]
            pad_len = wl - tail.shape[0]
            padded_tail = np.pad(
                tail,
                pad_width=((0, pad_len), (0, 0)),
                mode="constant",
                constant_values=self._pad_value,
            )
            windows.append(padded_tail.astype(np.float32))

        return windows

    @classmethod
    def from_config(
        cls,
        sequences: List[np.ndarray],
        labels: List[int],
        classifier_config: str | Path = "configs/classifier.yaml",
    ) -> "RetailSequenceDataset":
        """Construct a dataset with window settings from ``classifier.yaml``.

        Parameters
        ----------
        sequences, labels:
            As passed to ``__init__``.
        classifier_config:
            Path to ``configs/classifier.yaml``.
        """
        with open(classifier_config, "r") as fh:
            cfg = yaml.safe_load(fh)
        seq_cfg = cfg.get("sequence", {})
        return cls(
            sequences=sequences,
            labels=labels,
            window_length=int(seq_cfg.get("window_length", 30)),
            stride=int(seq_cfg.get("stride", 15)),
            pad_value=float(seq_cfg.get("pad_value", 0.0)),
        )
