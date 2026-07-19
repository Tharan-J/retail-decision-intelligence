// Home.jsx
import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Eye, Shield, Cpu, Activity, TrendingUp, ArrowRight, Zap, Target } from 'lucide-react';

export default function Home() {
  const [activeStage, setActiveStage] = useState(0);
  const [pixelStep, setPixelStep] = useState(0);

  const pipelineStages = [
    {
      title: "Perception",
      subtitle: "SEE",
      tech: "YOLOv11 • ByteTrack • MediaPipe Pose • Shelf ROI Geometry",
      desc: "Detects human presence, tracks individual identity persistently, extracts key wrist landmarks, and maps hands to physical shelf zones.",
      output: "Tracked bounding box, pose coordinates, active shelf grid quadrant."
    },
    {
      title: "Behavioral Features",
      subtitle: "EXTRACT",
      tech: "Stateful Frame-level Extractor",
      desc: "Calculates 11 features per frame, tracking wrist coordinates (x, y), body center, active shelf coordinates (id, row, col), hand velocity, and acceleration.",
      output: "Continuous numerical sequence matrix of shape (T, 11)."
    },
    {
      title: "Action Intelligence",
      subtitle: "CLASSIFY",
      tech: "SVM Classifier",
      desc: "Aggregates frame sequences into 2-second overlapping sliding windows. Calculates mean and standard deviation to form a 22D vector evaluated by an SVM model.",
      output: "Raw action classification probabilities per window (Viewing, Touching, etc.)."
    },
    {
      title: "Temporal Intelligence",
      subtitle: "STABILIZE",
      tech: "Rolling Soft-Voting & State Persistence",
      desc: "Stabilizes raw ML predictions over time. Soft-votes class probabilities within rolling windows and enforces strict duration thresholds to prune transient noise.",
      output: "Continuous, stabilized action sequences representing real customer actions."
    },
    {
      title: "Decision Engine",
      subtitle: "REASON",
      tech: "Rule-Based Finite-State Engine",
      desc: "Accumulates stabilized actions into a session profile. Evaluates physical dwell times, return counts, touches, reversals, and pre-purchase ratios deterministically.",
      output: "Explainable decision card (ACCEPTED, REJECTED, or HESITATED) with clear logical explanation."
    }
  ];

  const pixelSteps = [
    {
      label: "Original Frame",
      desc: "Raw video feed from standard in-store 4K CCTV camera.",
      visual: (
        <div className="pixel-visual raw-feed">
          <div className="cctv-label">CCTV FEED - EAST SHELF 04</div>
          <div className="mock-shelf">
            <div className="mock-shelf-row">
              <div className="mock-product">Product A</div>
              <div className="mock-product">Product B</div>
              <div className="mock-product">Product C</div>
            </div>
            <div className="mock-shelf-row">
              <div className="mock-product active-area">Product D</div>
              <div className="mock-product">Product E</div>
              <div className="mock-product">Product F</div>
            </div>
          </div>
          <div className="mock-hand" style={{ top: '60%', left: '42%' }}></div>
        </div>
      )
    },
    {
      label: "Person Detection",
      desc: "YOLOv11 locks onto the customer and creates a bounding box.",
      visual: (
        <div className="pixel-visual">
          <div className="cctv-label">OBJECT DETECTED: PERSON [CONF: 0.96]</div>
          <div className="mock-shelf">
            <div className="mock-shelf-row">
              <div className="mock-product">Product A</div>
              <div className="mock-product">Product B</div>
              <div className="mock-product">Product C</div>
            </div>
            <div className="mock-shelf-row">
              <div className="mock-product">Product D</div>
              <div className="mock-product">Product E</div>
              <div className="mock-product">Product F</div>
            </div>
          </div>
          <div className="bbox-overlay" style={{ top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <span className="bbox-tag">PERSON_01</span>
          </div>
        </div>
      )
    },
    {
      label: "Customer Tracking",
      desc: "ByteTrack creates a persistent ID to preserve state across occlusions.",
      visual: (
        <div className="pixel-visual">
          <div className="cctv-label">TRACK ACTIVE: ID_42 [FPS: 15.0]</div>
          <div className="mock-shelf">
            <div className="mock-shelf-row">
              <div className="mock-product">Product A</div>
              <div className="mock-product">Product B</div>
              <div className="mock-product">Product C</div>
            </div>
            <div className="mock-shelf-row">
              <div className="mock-product">Product D</div>
              <div className="mock-product">Product E</div>
              <div className="mock-product">Product F</div>
            </div>
          </div>
          <div className="bbox-overlay tracked" style={{ top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <span className="bbox-tag">TRACK_ID: 42</span>
            <div className="track-trail"></div>
          </div>
        </div>
      )
    },
    {
      label: "Pose Estimation",
      desc: "MediaPipe tracks 8 body landmarks, focusing on wrists and center mass.",
      visual: (
        <div className="pixel-visual">
          <div className="cctv-label">LANDMARKS DETECTED: 8 KEY POINTS</div>
          <div className="mock-shelf">
            <div className="mock-shelf-row">
              <div className="mock-product">Product A</div>
              <div className="mock-product">Product B</div>
              <div className="mock-product">Product C</div>
            </div>
            <div className="mock-shelf-row">
              <div className="mock-product">Product D</div>
              <div className="mock-product">Product E</div>
              <div className="mock-product">Product F</div>
            </div>
          </div>
          <div className="pose-skeleton" style={{ top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <div className="skeleton-point wrist-l" style={{ top: '55%', left: '38%' }}></div>
            <div className="skeleton-point wrist-r" style={{ top: '65%', left: '60%' }}></div>
            <div className="skeleton-point shoulder-l" style={{ top: '25%', left: '30%' }}></div>
            <div className="skeleton-point shoulder-r" style={{ top: '25%', left: '70%' }}></div>
            <div className="skeleton-point hip-c" style={{ top: '60%', left: '50%' }}></div>
            <svg className="skeleton-line-svg" style={{ width: '100%', height: '100%' }}>
              <line x1="30%" y1="25%" x2="70%" y2="25%" stroke="#C8A96E" strokeWidth="2" />
              <line x1="50%" y1="25%" x2="50%" y2="60%" stroke="#C8A96E" strokeWidth="2" />
            </svg>
          </div>
        </div>
      )
    },
    {
      label: "Shelf Mapping",
      desc: "Geometric intersection checks verify active interaction zones.",
      visual: (
        <div className="pixel-visual">
          <div className="cctv-label">ROI CHECK: SHELF_A • ROW_2 • COL_2</div>
          <div className="mock-shelf grid-overlay">
            <div className="mock-shelf-row">
              <div className="grid-cell">A1</div>
              <div className="grid-cell">A2</div>
              <div className="grid-cell">A3</div>
            </div>
            <div className="mock-shelf-row">
              <div className="grid-cell">B1</div>
              <div className="grid-cell active-cell">B2 (ENTERED)</div>
              <div className="grid-cell">B3</div>
            </div>
          </div>
          <div className="skeleton-point wrist-l active-wrist" style={{ top: '60%', left: '42%' }}></div>
        </div>
      )
    },
    {
      label: "Decision",
      desc: "Explainable logic outputs the final customer journey decision card.",
      visual: (
        <div className="pixel-visual result-visual">
          <div className="cctv-label">INFERENCE MATRIX COMPLETE</div>
          <div className="decision-display-card">
            <span className="label-technical">Outcome Classification</span>
            <h3>HESITATED THEN ACCEPTED</h3>
            <p>Customer touched multiple items, returned one to shelf, then completed purchase of a second item after reconsideration.</p>
            <div className="decision-score-pill">CONFIDENCE: 84.2%</div>
          </div>
        </div>
      )
    }
  ];

  return (
    <div className="page-content animate-fade-in">
      {/* SECTION 1: HERO */}
      <section className="hero-section">
        <div className="hero-bg-overlay"></div>
        <div className="hero-container">
          <span className="label-technical accent-text">The Retail Decision Intelligence</span>
          <h1 className="editorial-display hero-title">Black</h1>
          <p className="editorial-subhead hero-description">
            Turn passive retail CCTV footage into explainable customer decision intelligence.
            Understand what customers view, touch, reconsider, accept, and reject—using the infrastructure already present in your store.
          </p>
          <div className="hero-ctas">
            <Link to="/analyze" className="btn btn-primary">
              Analyze a Customer Journey <ArrowRight size={18} />
            </Link>
            <Link to="/behind" className="btn btn-outline">
              See How Black Thinks
            </Link>
          </div>
        </div>
      </section>

      {/* SECTION 2: THE PROBLEM */}
      <section className="problem-section container">
        <span className="label-technical">Traditional CCTV vs Black</span>
        <h2 className="editorial-headline">The Pre-Purchase Gap</h2>
        <p className="problem-lead-text">
          Standard store analytics tell you what sold at the cash register. Traditional security CCTV tells you what happened in front of the camera. Black builds the bridge between them to capture the customer's decision process before the sale.
        </p>
        
        <div className="comparison-table">
          <div className="comp-row comp-header">
            <div className="comp-col">ANALYSIS MATRIX</div>
            <div className="comp-col">TRADITIONAL CCTV</div>
            <div className="comp-col highlight-col">BLACK RETAIL INTELLIGENCE</div>
          </div>
          <div className="comp-row">
            <div className="comp-col spec-label">Core Metric Captured</div>
            <div className="comp-col">Footage storage for security review.</div>
            <div className="comp-col highlight-col">Physical customer decision path.</div>
          </div>
          <div className="comp-row">
            <div className="comp-col spec-label">Active Questions Answered</div>
            <div className="comp-col">"Did an incident occur on camera?"</div>
            <div className="comp-col highlight-col">"Where did they hesitate? What did they return?"</div>
          </div>
          <div className="comp-row">
            <div className="comp-col spec-label">Retail Actionability</div>
            <div className="comp-col font-muted">Reactive loss prevention.</div>
            <div className="comp-col highlight-col">Proactive shelf configuration & marketing.</div>
          </div>
          <div className="comp-row">
            <div className="comp-col spec-label">Pipeline Visibility</div>
            <div className="comp-col">None. Raw video files.</div>
            <div className="comp-col highlight-col">Fully explainable processing graph.</div>
          </div>
        </div>
      </section>

      {/* SECTION 3: TECHNICAL FLOW PIPELINE */}
      <section className="pipeline-section">
        <div className="container">
          <span className="label-technical">Pipeline Architecture</span>
          <h2 className="editorial-headline">From CCTV Frames to Reasoned Decisions</h2>
          
          <div className="pipeline-layout">
            <div className="pipeline-left">
              {pipelineStages.map((stage, idx) => (
                <div 
                  key={idx}
                  className={`pipeline-stage-card ${activeStage === idx ? 'active' : ''}`}
                  onMouseEnter={() => setActiveStage(idx)}
                >
                  <div className="stage-num">0{idx + 1}</div>
                  <div>
                    <h4>{stage.title}</h4>
                    <span className="label-technical stage-badge">{stage.subtitle}</span>
                  </div>
                </div>
              ))}
            </div>

            <div className="pipeline-right">
              <div className="stage-details-pane">
                <span className="label-technical text-accent">Active Stage Processing</span>
                <h3>{pipelineStages[activeStage].title}</h3>
                <div className="stage-tech-stack">
                  <strong>Stack:</strong> {pipelineStages[activeStage].tech}
                </div>
                <p className="stage-description">
                  {pipelineStages[activeStage].desc}
                </p>
                <div className="stage-output-block">
                  <span className="label-technical">Pipeline Output</span>
                  <div className="output-preview font-mono">
                    {pipelineStages[activeStage].output}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 4: PIXELS TO DECISIONS EXPLORER */}
      <section className="explorer-section container">
        <span className="label-technical">Interactive Walkthrough</span>
        <h2 className="editorial-headline">Pixels to Decisions</h2>
        <p className="explorer-lead">
          Trace how a raw CCTV video frame transforms step-by-step into structured customer decision intelligence. Select a step below to overlay processing outputs.
        </p>

        <div className="explorer-layout">
          <div className="explorer-visuals">
            {pixelSteps[pixelStep].visual}
          </div>
          <div className="explorer-steps-list">
            {pixelSteps.map((step, idx) => (
              <button
                key={idx}
                className={`explorer-step-btn ${pixelStep === idx ? 'active' : ''}`}
                onClick={() => setPixelStep(idx)}
              >
                <div className="step-btn-num">0{idx + 1}</div>
                <div className="step-btn-content">
                  <h5>{step.label}</h5>
                  <p>{step.desc}</p>
                </div>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 5: WHAT RETAILERS RECEIVE */}
      <section className="receive-section">
        <div className="container">
          <span className="label-technical">Intelligence Output</span>
          <h2 className="editorial-headline">What Retailers Receive</h2>
          <p className="receive-lead">
            Every analysis outputs an explainable journey card that separates **observed behavior** from **retail interpretation**. We do not present speculation as fact.
          </p>

          <div className="editorial-grid">
            <div className="premium-card comp-card col-6">
              <span className="label-technical">Observed Customer Behavior</span>
              <div className="behavior-chain">
                <div className="behavior-step">
                  <span className="time">00:00 - 00:18</span>
                  <span className="act">Viewing shelf</span>
                </div>
                <div className="behavior-step">
                  <span className="time">00:18 - 00:31</span>
                  <span className="act">Touching product</span>
                </div>
                <div className="behavior-step">
                  <span className="time">00:31 - 00:46</span>
                  <span className="act">Picking & Returning item</span>
                </div>
                <div className="behavior-step">
                  <span className="time">00:46 - 00:58</span>
                  <span className="act">Touching product</span>
                </div>
                <div className="behavior-step">
                  <span className="time">00:58 - 01:17</span>
                  <span className="act">Picking & Putting item (Purchase)</span>
                </div>
              </div>
            </div>

            <div className="premium-card interpretation-card col-6">
              <span className="label-technical accent-text">Business Interpretation</span>
              <h3 className="interpretation-headline">High Interest • Moderate Hesitation</h3>
              <p className="interpretation-desc">
                The customer demonstrated immediate interest, physically evaluated the product, briefly reconsidered, but finalized the purchase. Dwell times indicate product evaluation, not passivity.
              </p>
              <div className="interpretation-stats">
                <div className="int-stat">
                  <div className="int-val">0.42</div>
                  <div className="int-lbl">Hesitation Score</div>
                </div>
                <div className="int-stat">
                  <div className="int-val">65.7%</div>
                  <div className="int-lbl">Purchase Ratio</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 6: FUTURE SCALING */}
      <section className="future-vision-section container">
        <span className="label-technical">Future Vision</span>
        <h2 className="editorial-headline">Synchronized Decision Intelligence</h2>
        <p className="vision-lead">
          By integrating in-store cameras with pricing models, promotions, and real-time inventory systems, Black builds the ultimate physical retail feedback loop.
        </p>

        <div className="vision-grid">
          <div className="vision-card">
            <TrendingUp className="vision-icon" />
            <h4>Price Elasticity Mapping</h4>
            <p>Correlate changes in shelf price with customer touch and return rates before purchase completion.</p>
          </div>
          <div className="vision-card">
            <Target className="vision-icon" />
            <h4>Promotion Engagement</h4>
            <p>Measure real-time engagement and hesitation times on promotional end-caps compared to standard shelves.</p>
          </div>
          <div className="vision-card">
            <Zap className="vision-icon" />
            <h4>Shelf Placement Auditing</h4>
            <p>Determine which shelf heights and row alignments convert highest attention into purchases.</p>
          </div>
        </div>
      </section>

      {/* SECTION 7: POTENTIAL IMPACT */}
      <section className="impact-section">
        <div className="container">
          <span className="label-technical">Illustrative Metrics</span>
          <h2 className="editorial-headline">Store Performance Funnel</h2>
          <p className="impact-lead">
            Visualize the drop-off points of physical product interactions. Identify where you are losing customers.
          </p>

          <div className="funnel-display">
            <div className="funnel-stage stage-1">
              <span className="funnel-lbl">100 Customer Sessions</span>
              <div className="funnel-bar" style={{ width: '100%' }}></div>
            </div>
            <div className="funnel-stage stage-2">
              <span className="funnel-lbl">72 Viewed active zone</span>
              <div className="funnel-bar" style={{ width: '72%' }}></div>
            </div>
            <div className="funnel-stage stage-3">
              <span className="funnel-lbl">46 Physically Touched products</span>
              <div className="funnel-bar" style={{ width: '46%' }}></div>
            </div>
            <div className="funnel-stage stage-4">
              <span className="funnel-lbl">29 Picked up items</span>
              <div className="funnel-bar" style={{ width: '29%' }}></div>
            </div>
            <div className="funnel-stage stage-5">
              <span className="funnel-lbl">18 Accepted (Purchased)</span>
              <div className="funnel-bar" style={{ width: '18%' }}></div>
            </div>
          </div>
        </div>
      </section>

      {/* HOME PAGE SPECIFIC STYLES */}
      <style>{`
        .hero-section {
          position: relative;
          background: linear-gradient(135deg, var(--bg-muted) 0%, var(--bg) 100%);
          padding: 8rem 4rem;
          min-height: 80vh;
          display: flex;
          align-items: center;
          border-bottom: 1px solid var(--border);
        }
        .hero-container {
          max-width: 900px;
          position: relative;
          z-index: 2;
        }
        .hero-title {
          margin: 1.5rem 0;
          font-size: 6rem;
          color: var(--text-primary);
        }
        .hero-description {
          max-width: 700px;
          margin-bottom: 3rem;
          color: var(--text-secondary);
        }
        .hero-ctas {
          display: flex;
          gap: 1.5rem;
        }
        
        .accent-text {
          color: var(--accent);
        }
        
        /* Problem section */
        .problem-lead-text {
          font-size: 1.25rem;
          color: var(--muted);
          margin-bottom: 3rem;
          max-width: 900px;
        }
        .comparison-table {
          border: 1px solid var(--border);
        }
        .comp-row {
          display: flex;
          border-bottom: 1px solid var(--border);
        }
        .comp-row:last-child {
          border-bottom: none;
        }
        .comp-header {
          background-color: var(--charcoal);
          font-weight: 600;
          letter-spacing: 0.05em;
          font-size: 0.85rem;
        }
        .comp-col {
          flex: 1;
          padding: 1.5rem 2rem;
          line-height: 1.5;
        }
        .comp-col.spec-label {
          font-weight: 500;
          color: var(--warm-white);
          border-right: 1px solid var(--border);
          max-width: 250px;
        }
        .highlight-col {
          color: var(--accent);
          background-color: rgba(200, 169, 110, 0.02);
          border-left: 1px solid var(--border);
        }
        .font-muted {
          color: var(--muted);
        }

        /* Pipeline section */
        .pipeline-section {
          background-color: var(--charcoal);
          border-block: 1px solid var(--border);
          padding: 6rem 0;
        }
        .pipeline-layout {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 4rem;
          margin-top: 4rem;
        }
        .pipeline-stage-card {
          display: flex;
          align-items: center;
          gap: 2rem;
          padding: 1.5rem;
          border: 1px solid var(--border);
          background-color: var(--black);
          margin-bottom: 1rem;
          cursor: pointer;
          transition: var(--transition-smooth);
        }
        .pipeline-stage-card.active, .pipeline-stage-card:hover {
          border-color: var(--accent);
          transform: translateX(10px);
        }
        .stage-num {
          font-family: var(--font-serif);
          font-size: 2rem;
          color: var(--accent);
        }
        .stage-badge {
          margin-top: 0.25rem;
          display: inline-block;
        }
        .stage-details-pane {
          background-color: var(--black);
          border: 1px solid var(--border);
          padding: 3rem;
          height: 100%;
          display: flex;
          flex-direction: column;
          justify-content: center;
        }
        .stage-details-pane h3 {
          font-family: var(--font-serif);
          font-size: 2.5rem;
          margin: 1rem 0;
        }
        .stage-tech-stack {
          color: var(--muted);
          font-size: 0.9rem;
          margin-bottom: 1.5rem;
        }
        .stage-description {
          margin-bottom: 2rem;
          font-size: 1.1rem;
          color: var(--off-white);
        }
        .stage-output-block {
          border-top: 1px solid var(--border);
          padding-top: 1.5rem;
        }
        .output-preview {
          background-color: var(--charcoal);
          padding: 1rem;
          border: 1px solid var(--border);
          font-size: 0.9rem;
          color: var(--accent);
          margin-top: 0.5rem;
        }

        /* Explorer section */
        .explorer-lead {
          font-size: 1.2rem;
          color: var(--muted);
          margin-bottom: 3rem;
          max-width: 800px;
        }
        .explorer-layout {
          display: grid;
          grid-template-columns: 1.2fr 0.8fr;
          gap: 4rem;
        }
        .pixel-visual {
          background-color: #000;
          border: 1px solid var(--border);
          aspect-ratio: 16/9;
          position: relative;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          padding: 1.5rem;
          overflow: hidden;
        }
        .cctv-label {
          font-family: var(--font-mono);
          font-size: 0.75rem;
          color: rgba(255,255,255,0.4);
          letter-spacing: 0.1em;
        }
        .mock-shelf {
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
          width: 80%;
          margin: auto;
        }
        .mock-shelf-row {
          display: flex;
          justify-content: space-around;
          gap: 1rem;
        }
        .mock-product, .grid-cell {
          flex: 1;
          background-color: #1a1a1a;
          border: 1px solid #333;
          height: 60px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 0.85rem;
          color: var(--muted);
        }
        .mock-product.active-area {
          border-color: var(--accent);
        }
        .mock-hand {
          position: absolute;
          width: 15px;
          height: 15px;
          background-color: var(--accent);
          border-radius: 50%;
          box-shadow: 0 0 15px var(--accent);
        }
        .bbox-overlay {
          position: absolute;
          border: 2px solid #ff4a4a;
          box-shadow: 0 0 8px rgba(255, 74, 74, 0.4);
        }
        .bbox-overlay.tracked {
          border-color: var(--accent);
          box-shadow: 0 0 8px rgba(var(--accent-rgb), 0.4);
        }
        .bbox-tag {
          position: absolute;
          top: -20px;
          left: -2px;
          background-color: #ff4a4a;
          color: white;
          font-family: var(--font-mono);
          font-size: 0.65rem;
          padding: 2px 5px;
        }
        .bbox-overlay.tracked .bbox-tag {
          background-color: var(--accent);
          color: black;
        }
        .track-trail {
          position: absolute;
          top: 30%;
          left: -15px;
          width: 30px;
          height: 2px;
          background: linear-gradient(to right, transparent, var(--accent));
        }
        .pose-skeleton {
          position: absolute;
        }
        .skeleton-point {
          position: absolute;
          width: 8px;
          height: 8px;
          background-color: #C8A96E;
          border-radius: 50%;
          transform: translate(-50%, -50%);
          box-shadow: 0 0 6px #C8A96E;
        }
        .skeleton-point.active-wrist {
          width: 12px;
          height: 12px;
          background-color: #ff4a4a;
          box-shadow: 0 0 10px #ff4a4a;
        }
        .skeleton-line-svg {
          position: absolute;
          top: 0;
          left: 0;
        }
        .grid-overlay .grid-cell {
          border-style: dashed;
        }
        .grid-overlay .active-cell {
          background-color: rgba(var(--accent-rgb), 0.05);
          border-color: var(--accent);
          color: var(--accent);
          font-weight: 600;
        }
        .result-visual {
          justify-content: center;
          align-items: center;
          background-color: var(--charcoal);
        }
        .decision-display-card {
          text-align: center;
          max-width: 80%;
        }
        .decision-display-card h3 {
          font-family: var(--font-serif);
          font-size: 2.2rem;
          color: var(--accent);
          margin: 0.5rem 0 1rem;
        }
        .decision-display-card p {
          font-size: 0.95rem;
          color: var(--off-white);
          margin-bottom: 1.5rem;
        }
        .decision-score-pill {
          display: inline-block;
          font-family: var(--font-mono);
          font-size: 0.75rem;
          border: 1px solid var(--accent);
          padding: 4px 12px;
          color: var(--accent);
        }
        
        .explorer-steps-list {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }
        .explorer-step-btn {
          display: flex;
          text-align: left;
          background: transparent;
          border: 1px solid var(--border);
          padding: 1.25rem;
          cursor: pointer;
          align-items: center;
          gap: 1.5rem;
          color: var(--off-white);
          transition: var(--transition-smooth);
        }
        .explorer-step-btn.active, .explorer-step-btn:hover {
          border-color: var(--accent);
          background-color: var(--charcoal);
        }
        .step-btn-num {
          font-family: var(--font-serif);
          font-size: 1.5rem;
          color: var(--accent);
        }
        .explorer-step-btn h5 {
          font-size: 1.05rem;
          margin-bottom: 0.25rem;
        }
        .explorer-step-btn p {
          font-size: 0.85rem;
          color: var(--muted);
        }

        /* Receive Section */
        .receive-section {
          background-color: var(--charcoal);
          border-block: 1px solid var(--border);
          padding: 6rem 0;
        }
        .receive-lead {
          font-size: 1.2rem;
          color: var(--muted);
          margin-bottom: 4rem;
          max-width: 800px;
        }
        .col-6 {
          grid-column: span 6;
        }
        .behavior-chain {
          display: flex;
          flex-direction: column;
          gap: 1.25rem;
          margin-top: 1.5rem;
        }
        .behavior-step {
          display: flex;
          justify-content: space-between;
          border-bottom: 1px solid var(--border);
          padding-bottom: 0.75rem;
        }
        .behavior-step:last-child {
          border-bottom: none;
        }
        .behavior-step .time {
          font-family: var(--font-mono);
          font-size: 0.85rem;
          color: var(--muted);
        }
        .behavior-step .act {
          font-weight: 500;
          color: var(--warm-white);
        }
        .interpretation-headline {
          font-family: var(--font-serif);
          font-size: 2.2rem;
          margin: 1rem 0;
        }
        .interpretation-desc {
          color: var(--muted);
          margin-bottom: 2rem;
        }
        .interpretation-stats {
          display: flex;
          gap: 3rem;
          border-top: 1px solid var(--border);
          padding-top: 1.5rem;
        }
        .int-val {
          font-size: 2.5rem;
          font-family: var(--font-serif);
          color: var(--accent);
        }
        .int-lbl {
          font-size: 0.75rem;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: var(--muted);
        }

        /* Future Vision Section */
        .vision-lead {
          font-size: 1.25rem;
          color: var(--muted);
          margin-bottom: 4rem;
          max-width: 900px;
        }
        .vision-grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 2rem;
        }
        .vision-card {
          border: 1px solid var(--border);
          padding: 2.5rem;
          background-color: var(--charcoal);
          transition: var(--transition-smooth);
        }
        .vision-card:hover {
          border-color: var(--accent);
        }
        .vision-icon {
          width: 32px;
          height: 32px;
          color: var(--accent);
          margin-bottom: 1.5rem;
        }
        .vision-card h4 {
          font-size: 1.25rem;
          margin-bottom: 1rem;
        }
        .vision-card p {
          font-size: 0.95rem;
          color: var(--muted);
          line-height: 1.6;
        }

        /* Impact Funnel Section */
        .impact-section {
          padding: 6rem 0;
          border-top: 1px solid var(--border);
        }
        .impact-lead {
          font-size: 1.2rem;
          color: var(--muted);
          margin-bottom: 4rem;
        }
        .funnel-display {
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
          max-width: 800px;
          margin: 0 auto;
        }
        .funnel-stage {
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }
        .funnel-lbl {
          font-size: 0.9rem;
          font-weight: 500;
          color: var(--warm-white);
        }
        .funnel-bar {
          height: 24px;
          background-color: var(--accent);
          transition: var(--transition-smooth);
          opacity: 0.85;
        }
        .funnel-stage:hover .funnel-bar {
          opacity: 1;
        }
        .stage-1 .funnel-bar { background-color: var(--warm-white); }
        .stage-2 .funnel-bar { background-color: rgba(var(--accent-rgb), 0.7); }
        .stage-3 .funnel-bar { background-color: rgba(var(--accent-rgb), 0.8); }
        .stage-4 .funnel-bar { background-color: rgba(var(--accent-rgb), 0.9); }
        .stage-5 .funnel-bar { background-color: var(--accent); }
      `}</style>
    </div>
  );
}
