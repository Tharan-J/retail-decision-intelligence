"""
classifier/gru_model.py
========================
GRU-based sequence classifier for retail action recognition.

Architecture
------------
    Input  : (batch, window_length, 11)
    GRU    : hidden_size, num_layers, dropout  (bidirectional=False)
    Output : Linear(hidden_size, num_classes)
    Loss   : CrossEntropyLoss

Training uses early stopping on validation loss with configurable patience.
Gradient clipping is applied to prevent exploding gradients.
All architecture and training hyperparameters are read from classifier.yaml.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
import numpy as np
import torch
import torch.nn as nn
import yaml
from torch.optim import Adam
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torch.utils.data import DataLoader

logger = logging.getLogger(__name__)


# ── Neural network ────────────────────────────────────────────────────────────

class _GRUNet(nn.Module):
    """Internal GRU network module."""

    def __init__(
        self,
        input_size: int,
        hidden_size: int,
        num_layers: int,
        num_classes: int,
        dropout: float,
    ) -> None:
        super().__init__()
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.dropout = nn.Dropout(p=dropout)
        self.classifier = nn.Linear(hidden_size, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch, seq_len, input_size)
        out, _ = self.gru(x)          # (batch, seq_len, hidden_size)
        last = out[:, -1, :]          # last time step: (batch, hidden_size)
        last = self.dropout(last)
        return self.classifier(last)  # (batch, num_classes)


# ── Classifier wrapper ────────────────────────────────────────────────────────

class GRUClassifier:
    """GRU sequence classifier with early stopping.

    Parameters
    ----------
    classifier_config:
        Path to ``configs/classifier.yaml``.
    device:
        PyTorch device string (``"cpu"``, ``"cuda"``, ``"mps"``).
        Defaults to ``"cuda"`` if available, else ``"cpu"``.

    Examples
    --------
    >>> clf = GRUClassifier()
    >>> clf.fit(train_loader, val_loader)
    >>> preds, probs = clf.predict(test_loader)
    """

    NAME = "gru"

    def __init__(
        self,
        classifier_config: str | Path = "configs/classifier.yaml",
        device: Optional[str] = None,
    ) -> None:
        config_path = Path(classifier_config)
        if not config_path.exists():
            raise FileNotFoundError(f"Classifier config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        gru_cfg = cfg["gru"]
        self._input_size: int   = int(gru_cfg["input_size"])
        self._hidden_size: int  = int(gru_cfg["hidden_size"])
        self._num_layers: int   = int(gru_cfg["num_layers"])
        self._num_classes: int  = int(gru_cfg["num_classes"])
        self._dropout: float    = float(gru_cfg["dropout"])
        self._lr: float         = float(gru_cfg["learning_rate"])
        self._wd: float         = float(gru_cfg["weight_decay"])
        self._max_epochs: int   = int(gru_cfg["max_epochs"])
        self._patience: int     = int(gru_cfg["patience"])
        self._grad_clip: float  = float(gru_cfg["grad_clip"])

        if device is None:
            if torch.cuda.is_available():
                device = "cuda"
            elif torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"
        self._device = torch.device(device)

        self._net: Optional[_GRUNet] = None
        self._is_fitted: bool = False
        self._training_history: Dict[str, List[float]] = {
            "train_loss": [], "val_loss": [], "val_acc": []
        }

        logger.info(
            "GRUClassifier initialised | hidden=%d layers=%d dropout=%.2f "
            "epochs=%d patience=%d device=%s",
            self._hidden_size, self._num_layers, self._dropout,
            self._max_epochs, self._patience, self._device,
        )

    # ── Training ──────────────────────────────────────────────────────────────

    def fit(
        self,
        train_loader: DataLoader,
        val_loader: DataLoader,
        checkpoint_path: Optional[str | Path] = None,
    ) -> "GRUClassifier":
        """Train with early stopping on validation loss.

        Parameters
        ----------
        train_loader:
            DataLoader yielding ``(windows, labels)`` batches.
        val_loader:
            DataLoader for validation.
        checkpoint_path:
            If given, the best model weights are saved here.

        Returns
        -------
        self
        """
        self._net = _GRUNet(
            input_size=self._input_size,
            hidden_size=self._hidden_size,
            num_layers=self._num_layers,
            num_classes=self._num_classes,
            dropout=self._dropout,
        ).to(self._device)

        criterion = nn.CrossEntropyLoss()
        optimiser = Adam(
            self._net.parameters(), lr=self._lr, weight_decay=self._wd
        )
        scheduler = ReduceLROnPlateau(
            optimiser, mode="min", patience=max(1, self._patience // 2), factor=0.5
        )

        best_val_loss = float("inf")
        best_state: Optional[Dict] = None
        epochs_no_improve = 0

        for epoch in range(1, self._max_epochs + 1):
            train_loss = self._train_one_epoch(
                train_loader, criterion, optimiser
            )
            val_loss, val_acc = self._evaluate_epoch(val_loader, criterion)
            scheduler.step(val_loss)

            self._training_history["train_loss"].append(train_loss)
            self._training_history["val_loss"].append(val_loss)
            self._training_history["val_acc"].append(val_acc)

            logger.info(
                "GRU epoch %03d/%03d | train_loss=%.4f val_loss=%.4f val_acc=%.4f",
                epoch, self._max_epochs, train_loss, val_loss, val_acc,
            )

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_state = {
                    k: v.cpu().clone() for k, v in self._net.state_dict().items()
                }
                epochs_no_improve = 0
            else:
                epochs_no_improve += 1
                if epochs_no_improve >= self._patience:
                    logger.info(
                        "GRU: early stopping at epoch %d (no improvement for %d epochs)",
                        epoch, self._patience,
                    )
                    break

        # Restore best weights.
        if best_state is not None:
            self._net.load_state_dict(best_state)

        self._is_fitted = True

        if checkpoint_path is not None:
            self.save(checkpoint_path)

        return self

    # ── Inference ─────────────────────────────────────────────────────────────

    def predict(self, loader):
        self._assert_fitted()
        self._net.eval()

        video_predictions = defaultdict(list)
        video_probabilities = defaultdict(list)

        with torch.no_grad():
            for X_batch, _, video_ids in loader:
                X_batch = X_batch.to(self._device)

                logits = self._net(X_batch)
                probs = torch.softmax(logits, dim=-1).cpu().numpy()
                preds = probs.argmax(axis=1)

                for vid, pred, prob in zip(video_ids.numpy(), preds, probs):
                    video_predictions[int(vid)].append(int(pred))
                    video_probabilities[int(vid)].append(prob)

        final_preds = []
        final_probs = []

        for vid in sorted(video_predictions.keys()):
            preds = np.array(video_predictions[vid])

            # Majority vote
            majority = np.bincount(preds).argmax()
            final_preds.append(majority)

            # Average probability across windows
            final_probs.append(
                np.mean(video_probabilities[vid], axis=0)
            )

        return (
            np.array(final_preds, dtype=np.int64),
            np.vstack(final_probs),
        )

    def predict_sequence(self, sequence: np.ndarray) -> Tuple[int, float]:
        """Classify a single raw sequence.

        Parameters
        ----------
        sequence:
            Array of shape ``(T, 11)`` — raw feature sequence.

        Returns
        -------
        class_idx : int
        confidence : float
        """
        self._assert_fitted()
        self._net.eval()

        # Pad / trim to window_length using the configured value.
        wl = self._input_size  # reuse as window proxy; use hidden if needed
        # Actual windowing handled externally; here we just take last wl frames.
        T = sequence.shape[0]
        if T >= 30:
            seq = sequence[-30:]
        else:
            pad_len = 30 - T
            seq = np.pad(sequence, ((0, pad_len), (0, 0)), mode="constant")

        tensor = torch.from_numpy(seq.astype(np.float32)).unsqueeze(0).to(self._device)
        with torch.no_grad():
            logits = self._net(tensor)
            probs = torch.softmax(logits, dim=-1).cpu().numpy()[0]
        cls_idx = int(probs.argmax())
        return cls_idx, float(probs[cls_idx])

    # ── Serialisation ─────────────────────────────────────────────────────────

    def save(self, path: str | Path) -> Path:
        """Save model weights and config to a ``.pt`` file."""
        self._assert_fitted()
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "state_dict": self._net.state_dict(),
                "input_size": self._input_size,
                "hidden_size": self._hidden_size,
                "num_layers": self._num_layers,
                "num_classes": self._num_classes,
                "dropout": self._dropout,
                "history": self._training_history,
            },
            path,
        )
        logger.info("GRUClassifier saved → %s", path)
        return path

    @classmethod
    def load(cls, path: str | Path, device: Optional[str] = None) -> "GRUClassifier":
        """Load a previously saved GRU model."""
        path = Path(path)
        ckpt = torch.load(path, map_location="cpu", weights_only=False)

        obj = cls.__new__(cls)
        obj._input_size   = ckpt["input_size"]
        obj._hidden_size  = ckpt["hidden_size"]
        obj._num_layers   = ckpt["num_layers"]
        obj._num_classes  = ckpt["num_classes"]
        obj._dropout      = ckpt["dropout"]
        obj._training_history = ckpt.get("history", {})
        obj._is_fitted = True

        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        obj._device = torch.device(device)

        obj._net = _GRUNet(
            input_size=obj._input_size,
            hidden_size=obj._hidden_size,
            num_layers=obj._num_layers,
            num_classes=obj._num_classes,
            dropout=obj._dropout,
        ).to(obj._device)
        obj._net.load_state_dict(ckpt["state_dict"])
        obj._net.eval()

        logger.info("GRUClassifier loaded ← %s", path)
        return obj

    # ── Private helpers ───────────────────────────────────────────────────────

    def _train_one_epoch(
        self,
        loader: DataLoader,
        criterion: nn.Module,
        optimiser: torch.optim.Optimizer,
    ) -> float:
        self._net.train()
        total_loss = 0.0
        for X_batch, y_batch, _ in loader:
            X_batch = X_batch.to(self._device)
            y_batch = y_batch.to(self._device)
            optimiser.zero_grad()
            logits = self._net(X_batch)
            loss = criterion(logits, y_batch)
            loss.backward()
            nn.utils.clip_grad_norm_(self._net.parameters(), self._grad_clip)
            optimiser.step()
            total_loss += loss.item() * len(y_batch)
        return total_loss / max(len(loader.dataset), 1)

    def _evaluate_epoch(
        self,
        loader: DataLoader,
        criterion: nn.Module,
    ) -> Tuple[float, float]:
        self._net.eval()
        total_loss = 0.0
        correct = 0
        total = 0
        with torch.no_grad():
            for X_batch, y_batch, _ in loader:
                X_batch = X_batch.to(self._device)
                y_batch = y_batch.to(self._device)
                logits = self._net(X_batch)
                loss = criterion(logits, y_batch)
                total_loss += loss.item() * len(y_batch)
                preds = logits.argmax(dim=-1)
                correct += (preds == y_batch).sum().item()
                total += len(y_batch)
        avg_loss = total_loss / max(total, 1)
        accuracy = correct / max(total, 1)
        return avg_loss, accuracy

    def _assert_fitted(self) -> None:
        if not self._is_fitted or self._net is None:
            raise RuntimeError(
                "GRUClassifier is not fitted. Call .fit() or .load() first."
            )

    @property
    def training_history(self) -> Dict[str, List[float]]:
        """Return training loss and validation accuracy history."""
        return self._training_history
