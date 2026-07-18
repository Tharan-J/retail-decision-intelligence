"""
main.py
=======
CLI entry point for the Retail Decision Intelligence System.

Subcommands
-----------
    extract     Run the perception pipeline on one or all dataset splits.
                Writes CSV + NPY feature files to outputs/features/.

    train       Train one classifier (svm | xgboost | gru) from the
                extracted feature dataset.

    evaluate    Evaluate a trained classifier on the test split and save
                metrics / confusion matrix.

    compare     Load all saved metrics, rank classifiers by macro F1,
                print a Rich table, and save the best model name.

    infer       Run the full pipeline on a single video and generate the
                structured JSON event.

Usage examples
--------------
    python main.py extract --split Train
    python main.py extract --split all
    python main.py train --classifier svm
    python main.py train --classifier xgboost
    python main.py train --classifier gru
    python main.py evaluate --classifier svm
    python main.py compare
    python main.py infer --video dataset/Test/Viewing/Viewing_01.mp4
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

import yaml
from rich.console import Console
from rich.logging import RichHandler

# ── Logging setup ─────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[RichHandler(rich_tracebacks=True, show_path=False)],
)
logger = logging.getLogger("main")
console = Console()

# ── Helpers ───────────────────────────────────────────────────────────────────

def _load_classifier_config(path: str = "configs/classifier.yaml") -> dict:
    with open(path, "r") as fh:
        return yaml.safe_load(fh)


# ── Subcommand handlers ───────────────────────────────────────────────────────

def cmd_extract(args: argparse.Namespace) -> None:
    """Run perception pipeline and write feature files."""
    from perception.pipeline import PerceptionPipeline

    cfg = _load_classifier_config(args.classifier_config)
    label_map: dict = cfg["labels"]

    pipeline = PerceptionPipeline(
        model_config=args.model_config,
        camera_config=args.camera_config,
        output_dir=args.output_dir,
    )

    splits_to_run = (
        ["Train", "Validation", "Test"]
        if args.split.lower() == "all"
        else [args.split]
    )

    total_videos = 0
    for split in splits_to_run:
        console.rule(f"[bold blue]Extracting features: {split}")
        count = pipeline.process_split(
            dataset_dir=args.dataset_dir,
            split=split,
            label_map=label_map,
        )
        total_videos += count
        console.print(f"[green]✓ {split}: {count} videos processed")

    console.print(f"\n[bold green]Feature extraction complete — {total_videos} videos total.")


def cmd_train(args: argparse.Namespace) -> None:
    """Train a classifier."""
    from classifier.trainer import ClassifierTrainer

    trainer = ClassifierTrainer(
        classifier_config=args.classifier_config,
        features_dir=str(Path(args.output_dir) / "features"),
        models_dir=str(Path(args.output_dir) / "models"),
        metrics_dir=str(Path(args.output_dir) / "metrics"),
    )
    trainer.train(args.classifier)


def cmd_evaluate(args: argparse.Namespace) -> None:
    """Evaluate a trained classifier."""
    from classifier.evaluator import ClassifierEvaluator

    evaluator = ClassifierEvaluator(
        classifier_config=args.classifier_config,
        features_dir=str(Path(args.output_dir) / "features"),
        models_dir=str(Path(args.output_dir) / "models"),
        metrics_dir=str(Path(args.output_dir) / "metrics"),
        plots_dir=str(Path(args.output_dir) / "plots"),
    )
    metrics = evaluator.evaluate(args.classifier)
    console.print_json(json.dumps(metrics, indent=2))


def cmd_compare(args: argparse.Namespace) -> None:
    """Compare all classifiers and select the best."""
    from classifier.compare_models import ModelComparison

    cmp = ModelComparison(
        metrics_dir=str(Path(args.output_dir) / "metrics"),
        models_dir=str(Path(args.output_dir) / "models"),
        plots_dir=str(Path(args.output_dir) / "plots"),
    )
    winner = cmp.compare()
    logger.info("Best classifier: %s", winner)


def cmd_infer(args: argparse.Namespace) -> None:
    """Run full pipeline on one video and generate a JSON event."""
    from classifier.event_generator import EventGenerator
    from perception.pipeline import PerceptionPipeline

    cfg = _load_classifier_config(args.classifier_config)
    label_map: dict = cfg["labels"]

    video_path = Path(args.video)
    if not video_path.exists():
        console.print(f"[red]Video not found: {video_path}")
        sys.exit(1)

    # Infer label from parent folder name.
    folder_name = video_path.parent.name
    label = label_map.get(folder_name, folder_name)

    console.rule(f"[bold cyan]Inference: {video_path.name}")

    pipeline = PerceptionPipeline(
        model_config=args.model_config,
        camera_config=args.camera_config,
        output_dir=args.output_dir,
    )

    features = pipeline.process_video(
        video_path=video_path,
        label=label,
        write_features=False,   # Inference mode: no feature dump
    )

    if not features:
        console.print("[red]No features extracted. Check the video file.")
        sys.exit(1)

    generator = EventGenerator(
        classifier_config=args.classifier_config,
        models_dir=str(Path(args.output_dir) / "models"),
        events_dir=str(Path(args.output_dir) / "events"),
    )

    event = generator.generate(
        features=features,
        video_name=video_path.name,
        person_id=args.person_id,
        save=True,
    )

    console.print("\n[bold green]Event generated:[/bold green]")
    console.print_json(json.dumps(event, indent=2))


# ── Argument parser ───────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Retail Decision Intelligence System — Perception Layer",
    )

    # Shared arguments.
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument(
        "--model-config",
        default="configs/model.yaml",
        help="Path to model.yaml (default: configs/model.yaml)",
    )
    shared.add_argument(
        "--camera-config",
        default="configs/camera.yaml",
        help="Path to camera.yaml (default: configs/camera.yaml)",
    )
    shared.add_argument(
        "--classifier-config",
        default="configs/classifier.yaml",
        help="Path to classifier.yaml (default: configs/classifier.yaml)",
    )
    shared.add_argument(
        "--output-dir",
        default="outputs",
        help="Root output directory (default: outputs)",
    )
    shared.add_argument(
        "--dataset-dir",
        default="dataset",
        help="Root dataset directory (default: dataset)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # ── extract ───────────────────────────────────────────────────────────────
    p_extract = sub.add_parser(
        "extract",
        parents=[shared],
        help="Extract features from video dataset.",
    )
    p_extract.add_argument(
        "--split",
        default="all",
        choices=["Train", "Validation", "Test", "all"],
        help="Dataset split to process (default: all).",
    )

    # ── train ─────────────────────────────────────────────────────────────────
    p_train = sub.add_parser(
        "train",
        parents=[shared],
        help="Train a classifier.",
    )
    p_train.add_argument(
        "--classifier",
        required=True,
        choices=["svm", "xgboost", "gru"],
        help="Classifier to train.",
    )

    # ── evaluate ──────────────────────────────────────────────────────────────
    p_eval = sub.add_parser(
        "evaluate",
        parents=[shared],
        help="Evaluate a trained classifier on the test split.",
    )
    p_eval.add_argument(
        "--classifier",
        required=True,
        choices=["svm", "xgboost", "gru"],
        help="Classifier to evaluate.",
    )

    # ── compare ───────────────────────────────────────────────────────────────
    sub.add_parser(
        "compare",
        parents=[shared],
        help="Compare all classifiers and select the best.",
    )

    # ── infer ─────────────────────────────────────────────────────────────────
    p_infer = sub.add_parser(
        "infer",
        parents=[shared],
        help="Run inference on a single video and emit a JSON event.",
    )
    p_infer.add_argument(
        "--video",
        required=True,
        help="Path to the input video file.",
    )
    p_infer.add_argument(
        "--person-id",
        type=int,
        default=1,
        help="Person track ID to embed in the event (default: 1).",
    )

    return parser


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Create output directory structure.
    output_dir = Path(args.output_dir)
    for sub_dir in ("features", "models", "metrics", "plots", "events"):
        (output_dir / sub_dir).mkdir(parents=True, exist_ok=True)

    dispatch = {
        "extract":  cmd_extract,
        "train":    cmd_train,
        "evaluate": cmd_evaluate,
        "compare":  cmd_compare,
        "infer":    cmd_infer,
    }

    handler = dispatch.get(args.command)
    if handler is None:
        parser.print_help()
        sys.exit(1)

    handler(args)


if __name__ == "__main__":
    main()
