# Retail Decision Intelligence

Retail Decision Intelligence is an end-to-end AI system that analyzes retail CCTV footage to understand customer behavior, infer shopping intent, and classify each session as Accepted, Rejected, or Hesitated. The project combines a React-based frontend with a Python-based perception and decision pipeline to turn raw video into actionable business insights.

## Overview

The system processes video input through multiple stages:

1. Perception Layer
   - Person detection
   - Multi-object tracking
   - Pose estimation
   - Shelf and ROI mapping
   - Frame-level feature extraction

2. Intelligence Layer
   - Sliding-window classification
   - Temporal smoothing
   - Segment and journey construction
   - Session-level decision reasoning

3. User Interface
   - Interactive dashboard for exploration
   - Video analysis experience
   - Session history and business impact visualization

---

## Key Features

- Upload and analyze CCTV videos through a web interface
- Extract structured behavioral features from raw video
- Classify customer behavior using ML-based temporal inference
- Generate decision summaries such as:
  - Accepted
  - Rejected
  - Hesitated
- Provide explainable session-level outputs including:
  - Window predictions
  - Smoothed predictions
  - Interaction segments
  - Journey graphs
  - Session profiles

---

## Project Structure

```text
retail-decision-intelligence/
├── client/                 # React + Vite frontend
│   ├── src/                # Pages, components, styles
│   ├── public/             # Static assets
│   └── package.json        # Frontend dependencies and scripts
├── server/                 # Python backend and AI pipeline
│   ├── api.py              # FastAPI endpoints for video analysis
│   ├── main.py             # CLI entry point for training and inference
│   ├── perception/         # Detection, tracking, pose, features
│   ├── classifier/         # ML training and evaluation modules
│   ├── decision/           # Temporal inference and decision logic
│   ├── configs/            # Camera, model, and classifier config files
│   ├── outputs/            # Models, metrics, and generated results
│   └── requirements.txt    # Python dependencies
└── README.md               # Project overview and setup guide
```

---

## Technology Stack

### Frontend
- React
- Vite
- React Router
- Lucide React

### Backend
- Python
- FastAPI
- Uvicorn
- OpenCV
- MediaPipe
- Ultralytics YOLO
- PyTorch
- scikit-learn
- XGBoost
- NumPy / Pandas / SciPy
- Matplotlib / Seaborn

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd retail-decision-intelligence
```

### 2. Backend Setup

```bash
cd server
python -m venv .venv
source .venv/bin/activate   # On Windows use .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start the API Server

```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API exposes endpoints for uploading videos and tracking analysis progress.

### 4. Frontend Setup

```bash
cd ../client
npm install
npm run dev
```

Then open the local Vite URL in your browser.

---

## Backend CLI Usage

The Python backend provides several commands for feature extraction, training, evaluation, and decision generation.

### Extract Features

```bash
cd server
python main.py extract --split all
```

### Train a Classifier

```bash
python main.py train --classifier svm
```

### Evaluate a Classifier

```bash
python main.py evaluate --classifier svm
```

### Run the Decision Pipeline on a Video

```bash
python main.py decide --video dataset/demo/demo_accepted.mp4
```

You can also run inference using pre-extracted features:

```bash
python main.py decide --features outputs/features/Test/Viewing_01.npy --fps 15.0
```

---

## Output Artifacts

The decision pipeline writes structured outputs for each session under the server outputs directory, including:

- raw_window_predictions.json
- smoothed_window_predictions.json
- segments.json
- journey_graph.json
- session_profile.json
- decision_summary.json

These outputs provide the full reasoning behind the final classification decision.

---

## Use Cases

This project is suitable for:

- Retail customer behavior analysis
- Shelf interaction studies
- Store layout and merchandising insights
- Purchase intent detection
- Video-based decision intelligence workflows

---

## Notes

This repository is structured as a full-stack demo of how computer vision and decision intelligence can be combined to support retail analytics. The server side contains the main AI pipeline, while the client provides an interactive presentation layer for visualizing the outcomes.
