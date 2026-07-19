"""
perception/pipeline.py
=======================
End-to-end video processing pipeline for the perception layer.

``PerceptionPipeline`` orchestrates the full frame-level processing
sequence for a single video:

    1. Open video with OpenCV
    2. For each frame:
       a. Resize to working resolution (configurable)
       b. Detect persons with YOLO11n
       c. Track with ByteTrack → assign persistent IDs
       d. For the primary tracked person, crop the bounding box
       e. Estimate pose with MediaPipe
       f. Map the dominant wrist to shelf/row/col via ShelfMapper
       g. Extract one FrameFeatures object
    3. Write feature dataset (CSV + NPY) via SequenceBuilder

The pipeline is stateless across videos: all per-video state lives inside
the ``FeatureExtractor`` and ``ByteTrackTracker``, both of which are reset
between videos.

The pipeline does NOT run classifiers or generate events.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np
import yaml
from rich.console import Console
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)

from perception.detector import PersonDetector
from perception.feature_extractor import FeatureExtractor, FrameFeatures
from perception.pose import PoseEstimator, PoseResult
from perception.sequence_builder import SequenceBuilder
from perception.shelf_mapper import ShelfLocation, ShelfMapper
from perception.tracker import ByteTrackTracker, TrackedPerson

logger = logging.getLogger(__name__)
console = Console()


class PerceptionPipeline:
    """Full CCTV → feature dataset pipeline.

    Parameters
    ----------
    model_config:
        Path to ``configs/model.yaml``.
    camera_config:
        Path to ``configs/camera.yaml``.
    output_dir:
        Root output directory.  Feature files land in ``{output_dir}/features/``.

    Examples
    --------
    >>> pipeline = PerceptionPipeline()
    >>> features = pipeline.process_video(
    ...     video_path="dataset/Train/Viewing/Viewing_01.mp4",
    ...     label="Viewing",
    ... )
    >>> print(len(features), "frames processed")
    """

    def __init__(
        self,
        model_config: str | Path = "configs/model.yaml",
        camera_config: str | Path = "configs/camera.yaml",
        output_dir: str | Path = "outputs",
    ) -> None:
        model_config = Path(model_config)
        camera_config = Path(camera_config)

        with model_config.open("r") as fh:
            cfg = yaml.safe_load(fh)

        pipeline_cfg = cfg.get("pipeline", {})
        self._resize_w: int = int(pipeline_cfg.get("resize_width", 1280))
        self._resize_h: int = int(pipeline_cfg.get("resize_height", 720))
        self._skip_frames: int = int(pipeline_cfg.get("skip_frames", 0))

        self._detector = PersonDetector(model_config)
        self._pose_estimator = PoseEstimator(model_config)
        self._shelf_mapper = ShelfMapper(camera_config)
        self._sequence_builder = SequenceBuilder(output_dir)

        # Tracker and feature extractor are re-created per video (see reset).
        self._model_config = model_config
        self._feature_extractor: Optional[FeatureExtractor] = None
        self._tracker: Optional[ByteTrackTracker] = None

        logger.info(
            "PerceptionPipeline initialised | resize=%dx%d skip=%d",
            self._resize_w,
            self._resize_h,
            self._skip_frames,
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def process_video(
        self,
        video_path: str | Path,
        label: str,
        write_features: bool = True,
    ) -> List[FrameFeatures]:
        """Process one video end-to-end.

        Parameters
        ----------
        video_path:
            Path to the input ``.mp4`` file.
        label:
            Canonical action label for this video (e.g. ``"Viewing"``).
        write_features:
            When ``True``, write CSV and NPY to disk via SequenceBuilder.
            Set to ``False`` for inference-time usage when you only need
            the in-memory features.

        Returns
        -------
        List[FrameFeatures]
            One ``FrameFeatures`` per processed frame, in temporal order.
        """
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        self._reset_per_video_state()

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {video_path}")

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        logger.info(
            "Processing video | path=%s label=%s frames=%d size=%dx%d",
            video_path.name,
            label,
            total_frames,
            orig_w,
            orig_h,
        )

        features: List[FrameFeatures] = []
        frame_idx = 0
        processed_idx = 0

        with Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task(
                f"[cyan]{video_path.name}", total=total_frames
            )

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                progress.advance(task)

                # Optional frame skipping.
                if self._skip_frames > 0 and frame_idx % (self._skip_frames + 1) != 0:
                    frame_idx += 1
                    continue

                # ── Resize for detection / pose speed ─────────────────────
                work_frame = cv2.resize(
                    frame, (self._resize_w, self._resize_h)
                )
                scale_x = orig_w / self._resize_w
                scale_y = orig_h / self._resize_h

                # ── Detect ────────────────────────────────────────────────
                detections = self._detector.detect(work_frame)

                # ── Track ─────────────────────────────────────────────────
                tracked_persons = self._tracker.update(detections, work_frame)

                # Select the primary person (highest-confidence track).
                primary: Optional[TrackedPerson] = self._select_primary(
                    tracked_persons
                )

                # ── Pose ──────────────────────────────────────────────────
                pose: PoseResult
                crop_offset: Tuple[int, int] = (0, 0)

                if primary is not None:
                    # Crop to bounding box for single-person pose accuracy.
                    x1 = max(0, primary.x1)
                    y1 = max(0, primary.y1)
                    x2 = min(self._resize_w, primary.x2)
                    y2 = min(self._resize_h, primary.y2)
                    crop = work_frame[y1:y2, x1:x2]
                    crop_offset = (x1, y1)
                    pose = self._pose_estimator.estimate(
                        crop,
                        crop_offset=crop_offset,
                        frame_width=self._resize_w,
                        frame_height=self._resize_h,
                    )
                else:
                    pose = PoseResult(detected=False)

                # ── Shelf mapping (dominant = right wrist) ─────────────────
                shelf: ShelfLocation = ShelfLocation()  # default: outside
                if pose.detected:
                    rw = pose.get("right_wrist")
                    lw = pose.get("left_wrist")
                    # Prefer right wrist; fall back to left wrist.
                    wrist = rw if rw is not None else lw
                    if wrist is not None:
                        # Convert from resized coords to original frame coords
                        # before shelf mapping (camera.yaml uses original pixels).
                        shelf = self._shelf_mapper.map(
                            wrist.x_px * scale_x,
                            wrist.y_px * scale_y,
                        )

                # ── Feature extraction ─────────────────────────────────────
                ff = self._feature_extractor.extract(
                    frame_idx=processed_idx,
                    pose=pose,
                    shelf=shelf,
                )
                features.append(ff)
                processed_idx += 1
                frame_idx += 1

        cap.release()

        logger.info(
            "Finished processing | video=%s processed_frames=%d",
            video_path.name,
            len(features),
        )

        if write_features and features:
            self._sequence_builder.build(
                features=features,
                label=label,
                video_stem=video_path.stem,
            )

        return features

    def process_split(
        self,
        dataset_dir: str | Path,
        split: str,
        label_map: dict,
    ) -> int:
        """Process all videos in one dataset split.

        Parameters
        ----------
        dataset_dir:
            Root dataset directory (e.g. ``"dataset"``).
        split:
            One of ``"Train"``, ``"Validation"``, ``"Test"``.
        label_map:
            Dict mapping folder name → canonical label string.
            Loaded from ``classifier.yaml`` ``labels`` section.

        Returns
        -------
        int
            Total number of videos processed.
        """
        split_dir = Path(dataset_dir) / split
        if not split_dir.exists():
            raise FileNotFoundError(f"Split directory not found: {split_dir}")

        video_count = 0
        for class_dir in sorted(split_dir.iterdir()):
            if not class_dir.is_dir():
                continue

            folder_name = class_dir.name
            label = label_map.get(folder_name, folder_name)

            videos = sorted(class_dir.glob("*.mp4"))
            if not videos:
                logger.warning("No MP4 files in %s", class_dir)
                continue

            console.rule(
                f"[bold green]{split} / {folder_name} → \"{label}\" "
                f"({len(videos)} videos)"
            )
            for video_path in videos:
                self.process_video(video_path, label=label)
                video_count += 1

        return video_count

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _reset_per_video_state(self) -> None:
        """Create fresh tracker and feature extractor for a new video."""
        self._tracker = ByteTrackTracker(self._model_config)
        self._feature_extractor = FeatureExtractor()
        logger.debug("Per-video state reset (tracker + feature extractor).")

    @staticmethod
    def _select_primary(
        persons: List[TrackedPerson],
    ) -> Optional[TrackedPerson]:
        """Select the primary person from a list of tracked persons.

        Uses the tracked person with the largest bounding-box area as a
        proxy for the customer closest to the camera.

        Returns ``None`` when the list is empty.
        """
        if not persons:
            return None
        return max(persons, key=lambda p: p.width * p.height)
