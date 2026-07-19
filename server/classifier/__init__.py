"""
classifier package
==================
Exposes the public API of the classifier + inference layer.

Import order follows the inference pipeline:
    FeatureLoader / RetailSequenceDataset
    → SVMClassifier / XGBoostClassifier / GRUClassifier
    → ClassifierTrainer
    → ClassifierEvaluator
    → ModelComparison
    → EventGenerator
"""

from classifier.feature_loader import FeatureLoader
from classifier.dataset import RetailSequenceDataset
from classifier.svm_model import SVMClassifier
from classifier.xgboost_model import XGBoostClassifier
from classifier.gru_model import GRUClassifier
from classifier.trainer import ClassifierTrainer
from classifier.evaluator import ClassifierEvaluator
from classifier.compare_models import ModelComparison
from classifier.event_generator import EventGenerator

__all__ = [
    "FeatureLoader",
    "RetailSequenceDataset",
    "SVMClassifier",
    "XGBoostClassifier",
    "GRUClassifier",
    "ClassifierTrainer",
    "ClassifierEvaluator",
    "ModelComparison",
    "EventGenerator",
]
