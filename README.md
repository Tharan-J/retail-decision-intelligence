# Retail Decision Intelligence System

This repository implements a complete **Retail Decision Intelligence System**. It consists of two primary layers:
1. **Perception Layer**: Processes raw CCTV video streams using object detection, tracking, pose estimation, and geometric shelf mapping to extract frame-level interaction features.
2. **Decision / Intelligence Layer**: Performs sliding-window SVM inference, temporal smoothing, state transition filtering, customer journey graph construction, and evaluates session profiles against a rule-based finite state engine to classify overall customer decisions (**ACCEPTED**, **REJECTED**, or **HESITATED**).

---

## System Architecture

The end-to-end system runs a pipeline that converts raw continuous video streams into structured business decisions:

```
Raw CCTV Video
  │
  ▼
[ Perception Layer ]
  │
  ├── YOLO11 Person Detection
  ├── ByteTrack Multi-Object Tracking (persistent IDs)
  ├── MediaPipe Pose Estimation (8 body key landmarks)
  ├── Shelf Mapping (ROI geometry check: Shelf → Row → Column)
  └── Feature Extraction (Exactly 11 features per frame)
  │
  ▼
Continuous Feature Sequence (T, 11)
  │
  ▼
[ Decision / Intelligence Layer ]
  │
  ├── Sliding-Window SVM (Aggregates 2-second windows: 22D mean + std)
  ├── Confidence & ROI Fallback Gating (forces Viewing = 1.0 for low-conf or off-shelf regions)
  ├── Temporal Smoothing (Rolling probability-sum soft voting + transition stability enforcement)
  ├── Segment Building (Aggregates smoothed windows into continuous action segments)
  ├── Journey Graph Construction (Builds directed temporal customer journey graphs)
  ├── Session Accumulation (Computes purchase ratios, touch/return metrics, and hesitation scores)
  └── Decision Engine (Executes rule-based engine to output business decision cards)
  │
  ▼
Business Decision Card & Report (ACCEPTED | REJECTED | HESITATED)
```

---

## Directory Structure

```
RetailDecision/
├── configs/
│   ├── camera.yaml           # ROI polygons, grid rows and columns
│   ├── model.yaml            # Detector, ByteTrack, MediaPipe settings
│   └── classifier.yaml       # Hyperparameters, label maps
├── dataset/
│   ├── Train/                # perception model training sequences
│   ├── Validation/
│   ├── Test/
│   └── demo/                 # continuous validation videos (accepted/rejected/hesitated)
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
│   └── trainer.py            # Unified trainer interface
├── decision/
│   ├── __init__.py
│   ├── temporal_inference.py # Sliding-window SVM inference & ROI gating
│   ├── temporal_smoother.py  # Centered soft-voting & stability filters
│   ├── segment_builder.py    # Grouping window predictions into events
│   ├── journey_graph.py      # Directed graph of transition states
│   ├── session_accumulator.py# Session profiles & hesitation scoring
│   └── decision_engine.py    # Rule-based finite-state decision classifier
├── scripts/
│   ├── tune_smoother.py      # Grid search parameter sweep for smoothing parameters
│   └── replay_compare.py     # Controlled offline test verifying decision logic
├── outputs/
│   ├── intelligence/         # Generated decision outputs (JSON/Graphs)
│   ├── features/             # Extracted NumPy features
│   ├── models/               # Saved standard scaler & svm.joblib
│   └── metrics/              # Model performance reports
├── main.py                   # Main CLI entry point
└── requirements.txt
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

## Decision / Intelligence Rules

Customer journeys are classified using three core outcomes:
* **ACCEPTED**: Customer interacts with the shelf, retrieves an item (high `put_ratio`), and leaves the shelf area with minimal hesitation.
* **REJECTED**: Customer interacts with the shelf but leaves empty-handed. This is triggered if:
  - No `Picking & Putting` action is observed, or
  - The ratio of putting time to total shelf interaction time (`put_ratio = put_duration / (put_duration + return_duration)`) is lower than `0.20` (customer returned the item to the shelf before leaving).
* **HESITATED**: Customer purchases the item (`put_ratio >= 0.20`) but exhibits a high hesitation score (`hesitation_score >= 0.30`). 

The **Hesitation Score** is calculated as a weighted sum of interaction metrics:
$$\text{Hesitation Score} = 0.4 \times \text{norm\_returns} + 0.3 \times \text{norm\_touches} + 0.2 \times \text{norm\_reversals} + 0.1 \times \text{pre\_purchase\_ratio}$$
where:
* `norm_returns` = $\min(\text{returns} / 3.0, 1.0)$
* `norm_touches` = $\min(\max(\text{touches} - 1, 0) / 3.0, 1.0)$
* `norm_reversals` = $\min(\text{reversals} / 2.0, 1.0)$ (transitions from Picking back to Touching)
* `pre_purchase_ratio` = Ratio of elapsed session time before the final purchase action occurs.

---

## CLI Usage

### 1. Extract Features from Videos
Extracts frame-by-frame features and writes `.csv` and `.npy` datasets:
```bash
python main.py extract --split all
```

### 2. Train SVM Classifier
Train the primary SVM model from the extracted features:
```bash
python main.py train --classifier svm
```

### 3. Evaluate Classifier
Evaluate SVM performance on the test set:
```bash
python main.py evaluate --classifier svm
```

### 4. Run Decision Intelligence Pipeline
Run the end-to-end perception, sliding-window classification, smoothing, journey graph, and decision engine pipeline on a single continuous video:
```bash
python main.py decide --video dataset/demo/demo_accepted.mp4
```

Alternatively, you can run the decision pipeline directly on pre-extracted feature files:
```bash
python main.py decide --features outputs/features/Test/Viewing_01.npy --fps 15.0
```

#### Output Artifacts
For each session, the decision pipeline writes detailed execution records to `outputs/intelligence/<session_id>/`:
1. `raw_window_predictions.json` — Window-level raw class outputs and probability matrices.
2. `smoothed_window_predictions.json` — Window-level outputs after soft-voting and stability filters.
3. `segments.json` — Continuous consolidated interaction segments with frame ranges and duration.
4. `journey_graph.json` — Customer transition nodes and edge counts.
5. `session_profile.json` — Detailed behavioral metrics and hesitation scores.
6. `decision_summary.json` — Final business card rating, decision confidence, and reasoning.
