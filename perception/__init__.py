"""
perception package
==================
Exposes the public API of the perception layer.

Import order follows the processing pipeline:
    PersonDetector → ByteTrackTracker → PoseEstimator
    → ShelfMapper → FeatureExtractor → SequenceBuilder
    → PerceptionPipeline
"""

from perception.detector import PersonDetector, DetectionResult
from perception.tracker import ByteTrackTracker, TrackedPerson
from perception.pose import PoseEstimator, PoseResult
from perception.shelf_mapper import ShelfMapper, ShelfLocation
from perception.feature_extractor import FeatureExtractor, FrameFeatures
from perception.sequence_builder import SequenceBuilder
from perception.pipeline import PerceptionPipeline

__all__ = [
    "PersonDetector",
    "DetectionResult",
    "ByteTrackTracker",
    "TrackedPerson",
    "PoseEstimator",
    "PoseResult",
    "ShelfMapper",
    "ShelfLocation",
    "FeatureExtractor",
    "FrameFeatures",
    "SequenceBuilder",
    "PerceptionPipeline",
]
