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


def cmd_decide(args: argparse.Namespace) -> None:
    """Run temporal decision pipeline on one video or feature file."""
    import cv2
    import numpy as np
    from perception.pipeline import PerceptionPipeline
    from decision import (
        TemporalSVMInference,
        TemporalSmoother,
        SegmentBuilder,
        JourneyGraphBuilder,
        SessionAccumulator,
        DecisionEngine,
    )

    # Resolve session ID
    if args.video:
        video_path = Path(args.video)
        if not video_path.exists():
            console.print(f"[red]Video not found: {video_path}")
            sys.exit(1)
        session_id = args.session_id or video_path.stem
    elif args.features:
        features_path = Path(args.features)
        if not features_path.exists():
            console.print(f"[red]Features file not found: {features_path}")
            sys.exit(1)
        session_id = args.session_id or features_path.stem
    else:
        console.print("[red]Either --video or --features must be specified.")
        sys.exit(1)

    # 1. Obtain features and actual FPS
    if args.video:
        console.rule(f"[bold cyan]Processing video: {video_path.name}")
        
        # Read actual FPS
        cap = cv2.VideoCapture(str(video_path))
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        cap.release()
        if not actual_fps or actual_fps <= 0:
            actual_fps = 15.0
            
        cfg = _load_classifier_config(args.classifier_config)
        label_map: dict = cfg["labels"]
        label = label_map.get(video_path.parent.name, video_path.parent.name)

        pipeline = PerceptionPipeline(
            model_config=args.model_config,
            camera_config=args.camera_config,
            output_dir=args.output_dir,
        )
        features = pipeline.process_video(
            video_path=video_path,
            label=label,
            write_features=False,
        )
        if not features:
            console.print("[red]No features extracted. Check the video file.")
            sys.exit(1)
            
        features_arr = np.stack([ff.to_array() for ff in features], axis=0)
    else:
        console.rule(f"[bold cyan]Loading features: {features_path.name}")
        features_arr = np.load(features_path)
        actual_fps = args.fps

    # Create session output directory
    intel_dir = Path(args.output_dir) / "intelligence" / session_id
    intel_dir.mkdir(parents=True, exist_ok=True)

    # 2. Run Sliding-Window Inference
    inferer = TemporalSVMInference(
        classifier_config=args.classifier_config,
        models_dir=str(Path(args.output_dir) / "models"),
    )
    raw_preds = inferer.infer(features_arr, fps=actual_fps)

    # Save raw predictions
    raw_path = intel_dir / "raw_window_predictions.json"
    with raw_path.open("w") as fh:
        json.dump(raw_preds, fh, indent=2)
    console.print(f"[green]✓ Raw window predictions saved to {raw_path}[/green]")

    # 3. Apply Temporal Smoothing
    smoother = TemporalSmoother(smoothing_window=5, minimum_stable_windows=5)
    smoothed_preds = smoother.smooth(raw_preds)

    # Save smoothed predictions
    smooth_path = intel_dir / "smoothed_window_predictions.json"
    with smooth_path.open("w") as fh:
        json.dump(smoothed_preds, fh, indent=2)
    console.print(f"[green]✓ Smoothed window predictions saved to {smooth_path}[/green]")

    # Print a table of raw vs smoothed predictions
    from rich.table import Table
    table = Table(title=f"Temporal Smoothing (Session: {session_id}, FPS: {actual_fps:.2f})")
    table.add_column("Window", justify="right", style="cyan")
    table.add_column("Frames", justify="center")
    table.add_column("Time Range", justify="center")
    table.add_column("Raw Action", style="red")
    table.add_column("Smoothed Action", style="bold green")
    table.add_column("Confidence", justify="right")

    for pred in smoothed_preds:
        w_idx = pred["window_index"]
        frames = f"{pred['start_frame']:04d}-{pred['end_frame']:04d}"
        time_range = f"{pred['start_time']:.1f}s-{pred['end_time']:.1f}s"
        raw_act = pred["predicted_action"]
        smooth_act = pred["smoothed_action"]
        conf = f"{pred['confidence']:.4f}"
        
        # Color match if changed
        smooth_style = "bold green" if raw_act == smooth_act else "bold yellow"
        table.add_row(
            f"{w_idx:02d}", 
            frames, 
            time_range, 
            raw_act, 
            f"[{smooth_style}]{smooth_act}[/{smooth_style}]", 
            conf
        )

    console.print(table)

    # 4. Build Segments
    builder = SegmentBuilder()
    segments = builder.build(smoothed_preds)

    # Save segments
    seg_path = intel_dir / "segments.json"
    with seg_path.open("w") as fh:
        json.dump(segments, fh, indent=2)
    console.print(f"[green]✓ Segments saved to {seg_path}[/green]")

    # Print segments table
    seg_table = Table(title=f"Continuous Action Segments")
    seg_table.add_column("Segment ID", justify="right", style="cyan")
    seg_table.add_column("Action", style="bold green")
    seg_table.add_column("Frames", justify="center")
    seg_table.add_column("Time Range", justify="center")
    seg_table.add_column("Duration (s)", justify="right")
    seg_table.add_column("Windows", justify="right")

    for s_idx, seg in enumerate(segments):
        frames = f"{seg['start_frame']:04d}-{seg['end_frame']:04d}"
        time_range = f"{seg['start_time']:.1f}s-{seg['end_time']:.1f}s"
        seg_table.add_row(
            f"{s_idx:02d}",
            seg["action"],
            frames,
            time_range,
            f"{seg['duration']:.3f}",
            str(seg["window_count"])
        )
    console.print(seg_table)

    # 5. Build Journey Graph
    graph_builder = JourneyGraphBuilder()
    journey_graph = graph_builder.build(segments)

    # Save journey graph
    graph_path = intel_dir / "journey_graph.json"
    with graph_path.open("w") as fh:
        json.dump(journey_graph, fh, indent=2)
    console.print(f"[green]✓ Journey graph saved to {graph_path}[/green]")

    # Print Journey Graph Summary
    console.print("\n[bold cyan]=== Journey Graph Summary ===[/bold cyan]")
    console.print(f"Ordered sequence: {' -> '.join(journey_graph['ordered_sequence'])}")
    console.print("Graph Nodes (State Durations):")
    for n in journey_graph["nodes"]:
        console.print(f"  * [bold]{n['action']}[/bold]: total_duration={n['total_duration']}s, occurrences={n['occurrences']}")
    console.print("Graph Edges (Transitions):")
    for e in journey_graph["edges"]:
        console.print(f"  * {e['from']} ──({e['count']}x)──> {e['to']}")

    # 6. Accumulate Session Profile
    accumulator = SessionAccumulator()
    session_profile = accumulator.build_profile(session_id, journey_graph, segments)

    # Save session profile
    profile_path = intel_dir / "session_profile.json"
    with profile_path.open("w") as fh:
        json.dump(session_profile, fh, indent=2)
    console.print(f"[green]✓ Session profile saved to {profile_path}[/green]")

    # 7. Decision Engine
    engine = DecisionEngine(hesitation_threshold=0.30)
    decision = engine.evaluate(session_profile)

    # Save decision summary
    decision_path = intel_dir / "decision_summary.json"
    with decision_path.open("w") as fh:
        json.dump(decision, fh, indent=2)
    console.print(f"[green]✓ Decision summary saved to {decision_path}[/green]")

    # Print Final Decision summary card
    console.print("\n[bold cyan]==================================================[/bold cyan]")
    console.print("[bold cyan]               DECISION ENGINE REPORT             [/bold cyan]")
    console.print("[bold cyan]==================================================[/bold cyan]")
    dec_color = "green" if decision["decision"] == "ACCEPTED" else "red" if decision["decision"] == "REJECTED" else "yellow"
    console.print(f"Session ID:   [bold]{decision['session_id']}[/bold]")
    console.print(f"Final Decision:   [bold {dec_color}]{decision['decision']}[/bold {dec_color}]")
    console.print(f"Decision Conf:    [bold]{decision['confidence']:.4f}[/bold]")
    console.print(f"Hesitation Score: [bold]{session_profile['hesitation_score']:.4f}[/bold]")
    console.print(f"Reasoning:        [italic]{decision['reason']}[/italic]")
    console.print("[bold cyan]==================================================[/bold cyan]\n")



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

    # ── decide ────────────────────────────────────────────────────────────────
    p_decide = sub.add_parser(
        "decide",
        parents=[shared],
        help="Run decision pipeline on a single continuous video or pre-extracted features.",
    )
    group = p_decide.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--video",
        help="Path to the input continuous video file.",
    )
    group.add_argument(
        "--features",
        help="Path to pre-extracted features .npy file.",
    )
    p_decide.add_argument(
        "--session-id",
        help="Custom session identifier (defaults to video/features file stem).",
    )
    p_decide.add_argument(
        "--fps",
        type=float,
        default=15.0,
        help="Frame rate of features (only used with --features, default: 15.0).",
    )

    return parser


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Create output directory structure.
    output_dir = Path(args.output_dir)
    for sub_dir in ("features", "models", "metrics", "plots", "events", "intelligence"):
        (output_dir / sub_dir).mkdir(parents=True, exist_ok=True)

    dispatch = {
        "extract":  cmd_extract,
        "train":    cmd_train,
        "evaluate": cmd_evaluate,
        "compare":  cmd_compare,
        "infer":    cmd_infer,
        "decide":   cmd_decide,
    }

    handler = dispatch.get(args.command)
    if handler is None:
        parser.print_help()
        sys.exit(1)

    handler(args)


if __name__ == "__main__":
    main()
