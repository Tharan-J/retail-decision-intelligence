# Retail Decision Intelligence System — Perception Layer

This repository implements the **Perception Layer** of the Retail Decision Intelligence System. It processes CCTV videos of customer shelf interactions and converts them into structured interaction events (JSON format), which can then be consumed by downstream business logic or decision intelligence applications.

---

## System Architecture

The perception layer runs a pipeline that converts raw videos into structured events:

```
Raw Video
  │
  ▼
YOLO11 Person Detection
  │
  ▼
ByteTrack Tracking (persistent IDs)
  │
  ▼
MediaPipe Pose Estimation (8 key landmarks)
  │
  ▼
Shelf Mapping (ROI geometry check; Shelf → Row → Column)
  │
  ▼
Feature Extraction (Exactly 11 features per frame)
  │
  ▼
Sequence Builder (CSV + NPY dataset)
  │
  ├───────────────┬────────────────┐
  ▼               ▼                ▼
SVM Classifier  XGBoost Classifier  GRU Classifier
  │               │                │
  └───────────────┼────────────────┘
                  ▼
         Best Model Selection
                  │
                  ▼
         Structured JSON Event
```

---

## Features Extracted (11 features per frame)

For each processed frame, exactly 11 features are extracted in a fixed order:
1. `left_wrist_x` — Left wrist X, normalized to `[0, 1]`
2. `left_wrist_y` — Left wrist Y, normalized to `[0, 1]`
3. `right_wrist_x` — Right wrist X, normalized to `[0, 1]`
4. `right_wrist_y` — Right wrist Y, normalized to `[0, 1]`
5. `body_center_x` — Hip center X, normalized to `[0, 1]`
6. `body_center_y` — Hip center Y, normalized to `[0, 1]`
7. `shelf_id` — Shelf integer ID from `configs/camera.yaml` (`-1` if outside all ROIs)
8. `shelf_row` — Zero-based shelf row index (`-1` if outside)
9. `shelf_col` — Zero-based shelf column index (`-1` if outside)
10. `hand_velocity` — Maximum of left & right wrist Euclidean velocity (normalized units per frame)
11. `hand_acceleration` — Frame-to-frame difference in `hand_velocity`

---

## Action Classes

The dataset contains videos categorized into four customer interaction classes:
- **Viewing**
- **Touching**
- **Picking & Putting**
- **Picking & Returning**

---

## Installation

Install the required dependencies using pip:
```bash
pip install -r requirements.txt
```

---

## Directory Structure

```
RetailDecision/
├── configs/
│   ├── camera.yaml           # ROI polygons, grid rows and columns
│   ├── model.yaml            # Detector, ByteTrack, MediaPipe settings
│   └── classifier.yaml       # Hyperparameters, label map
├── dataset/
│   ├── Train/
│   ├── Validation/
│   └── Test/
├── perception/
│   ├── __init__.py
│   ├── detector.py           # YOLO11n wrapper
│   ├── tracker.py            # ByteTrack wrapper
│   ├── pose.py               # MediaPipe wrapper
│   ├── shelf_mapper.py       # ROI and Row/Col mapping
│   ├── feature_extractor.py  # 11-feature calculator
│   ├── sequence_builder.py   # Save features to CSV and NPY
│   └── pipeline.py           # Orchestrates perception steps
├── classifier/
│   ├── __init__.py
│   ├── feature_loader.py     # Aggregates & prepares split data
│   ├── dataset.py            # PyTorch windowing dataset
│   ├── svm_model.py          # SVM with Grid Search
│   ├── xgboost_model.py      # XGBoost with Randomized Search
│   ├── gru_model.py          # PyTorch GRU Sequence Classifier
│   ├── trainer.py            # Unified trainer interface
│   ├── evaluator.py          # Metric evaluator (Accuracy, F1, Precision, Recall)
│   ├── compare_models.py     # Compares models & finds winner
│   └── event_generator.py    # Generates event JSON using winner model
├── notebooks/
│   ├── dataset_analysis.ipynb
│   ├── feature_analysis.ipynb
│   └── classifier_benchmark.ipynb
├── outputs/
│   ├── events/
│   ├── features/
│   ├── models/
│   ├── metrics/
│   └── plots/
├── main.py                   # Main CLI entry point
└── requirements.txt
```

---

## CLI Usage

### 1. Extract Features from Videos
Extracts frame-by-frame features and writes `.csv` and `.npy` datasets.
```bash
python main.py extract --split all
```

### 2. Train Classifiers
Train any of the three models from the extracted features:
```bash
python main.py train --classifier svm
python main.py train --classifier xgboost
python main.py train --classifier gru
```

### 3. Evaluate Classifiers
Evaluate on the test set. Produces confusion matrix heatmaps and classification reports in the `outputs/` directory.
```bash
python main.py evaluate --classifier svm
python main.py evaluate --classifier xgboost
python main.py evaluate --classifier gru
```

### 4. Benchmark and Select Best Model
Compares SVM, XGBoost, and GRU based on macro F1 score and outputs the best performer name into `outputs/models/best_model.txt`.
```bash
python main.py compare
```

### 5. Single-Video Inference
Run the end-to-end perception + classification pipeline on a single video file, emitting a structured JSON event:
```bash
python main.py infer --video dataset/Test/Viewing/Viewing_01.mp4
```

Output format:
```json
{
  "video": "Viewing_01.mp4",
  "person_id": 1,
  "action": "Viewing",
  "confidence": 0.95,
  "shelf": "Shelf_A",
  "row": 0,
  "column": 2
}
```
