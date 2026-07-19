"""
classifier/compare_models.py
=============================
Loads per-classifier metric JSON files, ranks all three models by
macro F1, prints a Rich summary table to the console, saves a CSV
ranking table, and writes the name of the best model to
``outputs/models/best_model.txt``.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
from rich.console import Console
from rich.table import Table

logger = logging.getLogger(__name__)
console = Console()

_CLASSIFIERS = ("svm", "xgboost", "gru")


class ModelComparison:
    """Loads, ranks, and reports on all three classifier evaluations.

    Parameters
    ----------
    metrics_dir:
        Directory containing ``{name}_metrics.json`` files.
    models_dir:
        Directory where ``best_model.txt`` is written.
    plots_dir:
        Directory where the comparison CSV is saved.

    Examples
    --------
    >>> cmp = ModelComparison()
    >>> winner = cmp.compare()
    >>> print("Best model:", winner)
    """

    def __init__(
        self,
        metrics_dir: str | Path = "outputs/metrics",
        models_dir: str | Path = "outputs/models",
        plots_dir: str | Path = "outputs/plots",
    ) -> None:
        self._metrics_dir = Path(metrics_dir)
        self._models_dir = Path(models_dir)
        self._plots_dir = Path(plots_dir)
        self._plots_dir.mkdir(parents=True, exist_ok=True)

    # ── Public API ────────────────────────────────────────────────────────────

    def compare(self) -> str:
        """Load metrics, rank classifiers, print table, return best model name.

        Returns
        -------
        str
            Name of the best classifier (e.g. ``"gru"``).

        Raises
        ------
        FileNotFoundError
            If none of the expected metric files exist.
        """
        rows: List[Dict] = []
        for name in _CLASSIFIERS:
            metrics = self._load_metrics(name)
            if metrics is None:
                logger.warning("Metrics for '%s' not found; skipping.", name)
                continue
            rows.append(
                {
                    "Classifier": name.upper(),
                    "Accuracy":   metrics.get("accuracy",  0.0),
                    "Precision":  metrics.get("precision", 0.0),
                    "Recall":     metrics.get("recall",    0.0),
                    "F1 Macro":   metrics.get("f1_macro",  0.0),
                }
            )

        if not rows:
            raise FileNotFoundError(
                f"No metric files found in {self._metrics_dir}. "
                "Run 'python main.py evaluate' for each classifier first."
            )

        df = pd.DataFrame(rows).sort_values("F1 Macro", ascending=False)
        df["Rank"] = range(1, len(df) + 1)

        self._print_table(df)
        self._save_csv(df)

        winner = df.iloc[0]["Classifier"].lower()
        self._save_best_model(winner)

        console.print(
            f"\n[bold green]🏆 Best model: {winner.upper()}  "
            f"(F1 Macro = {df.iloc[0]['F1 Macro']:.4f})[/bold green]"
        )
        return winner

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _load_metrics(self, name: str) -> Optional[Dict]:
        path = self._metrics_dir / f"{name}_metrics.json"
        if not path.exists():
            return None
        with path.open("r") as fh:
            return json.load(fh)

    def _print_table(self, df: pd.DataFrame) -> None:
        table = Table(
            title="[bold]Classifier Benchmark Summary[/bold]",
            show_header=True,
            header_style="bold magenta",
        )
        table.add_column("Rank",        style="cyan",  justify="center")
        table.add_column("Classifier",  style="white", justify="center")
        table.add_column("Accuracy",    style="green", justify="right")
        table.add_column("Precision",   style="green", justify="right")
        table.add_column("Recall",      style="green", justify="right")
        table.add_column("F1 Macro",    style="bold yellow", justify="right")

        for _, row in df.iterrows():
            table.add_row(
                str(int(row["Rank"])),
                str(row["Classifier"]),
                f"{row['Accuracy']:.4f}",
                f"{row['Precision']:.4f}",
                f"{row['Recall']:.4f}",
                f"{row['F1 Macro']:.4f}",
            )

        console.print(table)

    def _save_csv(self, df: pd.DataFrame) -> None:
        path = self._plots_dir / "classifier_comparison.csv"
        df.to_csv(path, index=False, float_format="%.4f")
        logger.info("Comparison CSV saved → %s", path)

    def _save_best_model(self, winner: str) -> None:
        path = self._models_dir / "best_model.txt"
        path.write_text(winner)
        logger.info("Best model written → %s  (%s)", path, winner)
