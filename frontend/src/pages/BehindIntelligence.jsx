// BehindIntelligence.jsx
import React, { useState } from 'react';
import { Cpu, ShieldAlert, Layers, Network, BookOpen, AlertCircle } from 'lucide-react';

export default function BehindIntelligence() {
  const [selectedStage, setSelectedStage] = useState(0);

  const architecture = [
    {
      id: "perception",
      name: "Perception Layer",
      blocks: [
        { name: "Object Detection", algo: "YOLOv11", why: "Identifies presence of persons in CCTV frame coordinates. Runs at low latency.", input: "Raw image frame stream (1920x1080 @ 15fps)", output: "Bounding boxes for persons (xyxy, confidence)" },
        { name: "Multi-Object Tracking", algo: "ByteTrack", why: "Preserves client track identity persistently, tracking body IDs across camera occlusions.", input: "Person bounding boxes per frame", output: "Frame-by-frame persistent Track IDs" },
        { name: "Pose Estimation", algo: "MediaPipe (Lightweight)", why: "Extracts key body joints. Tracks left/right wrists and shoulders for reach mapping.", input: "Segmented customer bounding boxes", output: "8 coordinate keypoint landmarks (x, y)" },
        { name: "Shelf ROI Mapping", algo: "Geometric Plane Math", input: "Wrist coordinates + static bounding boxes defined in cameras.yaml", why: "Calculates spatial intersection to confirm hand boundary entrance into active shelf quadrants.", output: "Shelf zone entry event status (Zone ID, Row, Column)" }
      ]
    },
    {
      id: "feature",
      name: "Behavioral Feature Layer",
      blocks: [
        { name: "Feature Extraction", algo: "Continuous Feature Mapper", why: "Consolidates raw coordinates and spatial events into normalized numerical patterns.", input: "Hand coordinates, velocity, acceleration, active shelf status", output: "11-dimensional feature vector per frame: [is_on_shelf, hand_vel, hand_accel, ...]" }
      ]
    },
    {
      id: "temporal",
      name: "Temporal & Action Layer",
      blocks: [
        { name: "Action Classification", algo: "Sliding-Window SVM", why: "Models continuous physical gestures. Classifies sub-2-second gestures into actions.", input: "30-frame window sequences (stride 15) -> 22D mean + standard dev features", output: "Window class probabilities (Viewing, Touching, Putting, Returning)" },
        { name: "Temporal Smoother", algo: "Rolling Soft-Voting Filter", why: "Filters out high-frequency flickering predictions from ML classifier. Restricts state shifts.", input: "Raw window prediction sequences", output: "Smoothed, stabilized action labels" }
      ]
    },
    {
      id: "decision",
      name: "Decision & Interpretability Layer",
      blocks: [
        { name: "Session Accumulator", algo: "Profile Aggregator", why: "Compiles stabilized segments into overall session KPIs like total touches and returns.", input: "Stabilized action segments list", output: "Session Profile (total dwell, touch count, reversal count, pre-purchase ratio)" },
        { name: "Decision Engine", algo: "Rule-Based Finite-State Machine", why: "Ensures 100% explainability. Avoids blackbox hallucination in commercial outcomes.", input: "Session profile metrics + threshold configuration (classifier.yaml)", output: "Decision Summary (ACCEPTED, REJECTED, HESITATED) + exact logical reason" }
      ]
    }
  ];

  // Flattened stages list for detail pane
  const flattenedStages = [];
  architecture.forEach(layer => {
    layer.blocks.forEach(block => {
      flattenedStages.push({ ...block, layerName: layer.name });
    });
  });

  return (
    <div className="page-content container animate-fade-in">
      <div className="section-header">
        <span className="label-technical">Technical Deep Dive</span>
        <h2 className="editorial-headline">Behind the Intelligence</h2>
        <p>A transparent breakdown of Black's AI, Computer Vision, and Rule-Based reasoning pipelines.</p>
      </div>

      <div className="why-explainability-notice">
        <AlertCircle size={24} className="notice-icon" />
        <div>
          <h4>Why We Enforce Deterministic Explainability</h4>
          <p>
            Commercial retail decisions cannot rely on blackbox Generative AI or fuzzy probabilistic predictions. Black isolates raw machine learning models (YOLO, MediaPipe, SVM) to the task of low-level **perception** and **action classification**. The final **business decision** is calculated by a rule-based finite-state engine, ensuring every single result can be audited, explained, and verified by store managers.
          </p>
        </div>
      </div>

      <div className="behind-layout">
        {/* Left: Architecture block flow diagram */}
        <div className="behind-flow-diagram">
          {architecture.map((layer, layerIdx) => (
            <div key={layer.id} className="layer-group">
              <span className="label-technical layer-title">{layer.name}</span>
              <div className="layer-blocks-grid">
                {layer.blocks.map((block, blockIdx) => {
                  // Find index in flattened stages
                  const flatIdx = flattenedStages.findIndex(s => s.name === block.name);
                  return (
                    <button
                      key={block.name}
                      className={`arch-block-btn ${selectedStage === flatIdx ? 'active' : ''}`}
                      onClick={() => setSelectedStage(flatIdx)}
                    >
                      <span className="block-algo font-mono">{block.algo}</span>
                      <span className="block-name">{block.name}</span>
                    </button>
                  );
                })}
              </div>
              {layerIdx < architecture.length - 1 && <div className="layer-flow-arrow">↓</div>}
            </div>
          ))}
        </div>

        {/* Right: Selected Stage Technical Specs */}
        <div className="behind-spec-pane">
          <div className="premium-card spec-card">
            <span className="label-technical text-accent">{flattenedStages[selectedStage].layerName}</span>
            <h3>{flattenedStages[selectedStage].name}</h3>
            <div className="spec-core-algo font-mono">
              ENGINE: {flattenedStages[selectedStage].algo}
            </div>

            <div className="spec-detail-box">
              <h5>Design Purpose</h5>
              <p>{flattenedStages[selectedStage].why}</p>
            </div>

            <div className="spec-io-row">
              <div className="io-box">
                <span className="label-technical">Input Data Stream</span>
                <p className="font-mono">{flattenedStages[selectedStage].input}</p>
              </div>
              <div className="io-box">
                <span className="label-technical">Output Data Stream</span>
                <p className="font-mono">{flattenedStages[selectedStage].output}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {styleOverrides}
    </div>
  );
}

const styleOverrides = (
  <style>{`
    .why-explainability-notice {
      display: flex;
      gap: 1.5rem;
      background-color: var(--charcoal);
      border: 1px solid var(--border);
      padding: 2.5rem;
      margin-bottom: 4rem;
      border-left: 4px solid var(--accent);
    }
    .notice-icon {
      color: var(--accent);
      flex-shrink: 0;
      margin-top: 0.25rem;
    }
    .why-explainability-notice h4 {
      font-size: 1.25rem;
      margin-bottom: 0.5rem;
    }
    .why-explainability-notice p {
      font-size: 0.95rem;
      color: var(--muted);
      line-height: 1.6;
    }

    /* Behind layout */
    .behind-layout {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 4rem;
    }
    .behind-flow-diagram {
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
    }
    .layer-group {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }
    .layer-title {
      font-size: 0.7rem;
      color: var(--muted);
    }
    .layer-blocks-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 1rem;
    }
    .arch-block-btn {
      background-color: var(--charcoal);
      border: 1px solid var(--border);
      padding: 1.25rem;
      text-align: left;
      cursor: pointer;
      color: var(--off-white);
      transition: var(--transition-smooth);
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }
    .arch-block-btn:hover,
    .arch-block-btn.active {
      border-color: var(--accent);
      background-color: var(--black);
    }
    .arch-block-btn.active {
      box-shadow: 0 0 10px rgba(200, 169, 110, 0.1);
    }
    .block-algo {
      font-size: 0.65rem;
      color: var(--accent);
      font-weight: 500;
    }
    .block-name {
      font-size: 0.95rem;
      font-weight: 600;
    }
    .layer-flow-arrow {
      text-align: center;
      color: var(--border-light);
      font-size: 1.5rem;
      margin: 0.25rem 0;
    }

    /* Spec pane card */
    .behind-spec-pane {
      height: 100%;
    }
    .spec-card {
      height: 100%;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }
    .spec-card h3 {
      font-family: var(--font-serif);
      font-size: 2.2rem;
      margin: 0.5rem 0 1rem;
    }
    .spec-core-algo {
      font-size: 0.75rem;
      color: var(--accent);
      margin-bottom: 2rem;
    }
    .spec-detail-box {
      margin-bottom: 2rem;
    }
    .spec-detail-box h5, .spec-io-row h5 {
      font-size: 0.8rem;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 0.5rem;
    }
    .spec-detail-box p {
      font-size: 0.95rem;
      line-height: 1.5;
      color: var(--off-white);
    }
    .spec-io-row {
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      border-top: 1px solid var(--border);
      padding-top: 1.5rem;
    }
    .io-box span {
      display: block;
      margin-bottom: 0.25rem;
    }
    .io-box p {
      font-size: 0.8rem;
      color: var(--accent);
      background-color: var(--black);
      padding: 0.75rem;
      border: 1px solid var(--border);
    }
  `}</style>
);
