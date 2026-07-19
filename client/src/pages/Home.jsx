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
        <div style={{ backgroundColor: '#000', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em' }}>CCTV FEED - EAST SHELF 04</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '80%', margin: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product A</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product B</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product C</div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid var(--accent)', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product D</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product E</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product F</div>
            </div>
          </div>
          <div style={{ position: 'absolute', width: '15px', height: '15px', backgroundColor: 'var(--accent)', borderRadius: '50%', boxShadow: '0 0 15px var(--accent)', top: '60%', left: '42%' }}></div>
        </div>
      )
    },
    {
      label: "Person Detection",
      desc: "YOLOv11 locks onto the customer and creates a bounding box.",
      visual: (
        <div style={{ backgroundColor: '#000', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em' }}>OBJECT DETECTED: PERSON [CONF: 0.96]</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '80%', margin: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product A</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product B</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product C</div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product D</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product E</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product F</div>
            </div>
          </div>
          <div style={{ position: 'absolute', border: '2px solid #ff4a4a', boxShadow: '0 0 8px rgba(255, 74, 74, 0.4)', top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <span style={{ position: 'absolute', top: '-20px', left: '-2px', backgroundColor: '#ff4a4a', color: 'white', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', padding: '2px 5px' }}>PERSON_01</span>
          </div>
        </div>
      )
    },
    {
      label: "Customer Tracking",
      desc: "ByteTrack creates a persistent ID to preserve state across occlusions.",
      visual: (
        <div style={{ backgroundColor: '#000', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em' }}>TRACK ACTIVE: ID_42 [FPS: 15.0]</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '80%', margin: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product A</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product B</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product C</div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product D</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product E</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product F</div>
            </div>
          </div>
          <div style={{ position: 'absolute', border: '2px solid var(--accent)', boxShadow: '0 0 8px rgba(var(--accent-rgb), 0.4)', top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <span style={{ position: 'absolute', top: '-20px', left: '-2px', backgroundColor: 'var(--accent)', color: 'black', fontFamily: 'var(--font-mono)', fontSize: '0.65rem', padding: '2px 5px' }}>TRACK_ID: 42</span>
            <div style={{ position: 'absolute', top: '30%', left: '-15px', width: '30px', height: '2px', background: 'linear-gradient(to right, transparent, var(--accent))' }}></div>
          </div>
        </div>
      )
    },
    {
      label: "Pose Estimation",
      desc: "MediaPipe tracks 8 body landmarks, focusing on wrists and center mass.",
      visual: (
        <div style={{ backgroundColor: '#000', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em' }}>LANDMARKS DETECTED: 8 KEY POINTS</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '80%', margin: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product A</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product B</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product C</div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product D</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product E</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px solid #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>Product F</div>
            </div>
          </div>
          <div style={{ position: 'absolute', top: '15%', left: '25%', width: '45%', height: '80%' }}>
            <div style={{ position: 'absolute', width: '8px', height: '8px', backgroundColor: '#C8A96E', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 6px #C8A96E', top: '55%', left: '38%' }}></div>
            <div style={{ position: 'absolute', width: '8px', height: '8px', backgroundColor: '#C8A96E', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 6px #C8A96E', top: '65%', left: '60%' }}></div>
            <div style={{ position: 'absolute', width: '8px', height: '8px', backgroundColor: '#C8A96E', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 6px #C8A96E', top: '25%', left: '30%' }}></div>
            <div style={{ position: 'absolute', width: '8px', height: '8px', backgroundColor: '#C8A96E', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 6px #C8A96E', top: '25%', left: '70%' }}></div>
            <div style={{ position: 'absolute', width: '8px', height: '8px', backgroundColor: '#C8A96E', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 6px #C8A96E', top: '60%', left: '50%' }}></div>
            <svg style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%' }}>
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
        <div style={{ backgroundColor: '#000', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em' }}>ROI CHECK: SHELF_A • ROW_2 • COL_2</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem', width: '80%', margin: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px dashed #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>A1</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px dashed #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>A2</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px dashed #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>A3</div>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-around', gap: '1rem' }}>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px dashed #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>B1</div>
              <div style={{ flex: 1, backgroundColor: 'rgba(var(--accent-rgb), 0.05)', border: '1px dashed var(--accent)', color: 'var(--accent)', fontWeight: 600, height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem' }}>B2 (ENTERED)</div>
              <div style={{ flex: 1, backgroundColor: '#1a1a1a', border: '1px dashed #333', height: '60px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem', color: 'var(--muted)' }}>B3</div>
            </div>
          </div>
          <div style={{ position: 'absolute', width: '12px', height: '12px', backgroundColor: '#ff4a4a', borderRadius: '50%', transform: 'translate(-50%, -50%)', boxShadow: '0 0 10px #ff4a4a', top: '60%', left: '42%' }}></div>
        </div>
      )
    },
    {
      label: "Decision",
      desc: "Explainable logic outputs the final customer journey decision card.",
      visual: (
        <div style={{ backgroundColor: 'var(--charcoal)', border: '1px solid var(--border)', aspectRatio: '16/9', position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', padding: '1.5rem', overflow: 'hidden' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'rgba(255,255,255,0.4)', letterSpacing: '0.1em', position: 'absolute', top: '1.5rem', left: '1.5rem' }}>INFERENCE MATRIX COMPLETE</div>
          <div style={{ textAlign: 'center', maxWidth: '80%' }}>
            <span className="label-technical" style={{ color: 'var(--accent)' }}>Outcome Classification</span>
            <h3 style={{ fontFamily: 'var(--font-serif)', fontSize: '2.2rem', color: 'var(--accent)', margin: '0.5rem 0 1rem' }}>HESITATED THEN ACCEPTED</h3>
            <p style={{ fontSize: '0.95rem', color: 'var(--off-white)', marginBottom: '1.5rem' }}>Customer touched multiple items, returned one to shelf, then completed purchase of a second item after reconsideration.</p>
            <div style={{ display: 'inline-block', fontFamily: 'var(--font-mono)', fontSize: '0.75rem', border: '1px solid var(--accent)', padding: '4px 12px', color: 'var(--accent)' }}>CONFIDENCE: 84.2%</div>
          </div>
        </div>
      )
    }
  ];

  return (
    <div className="page-content animate-fade-in">
      {/* SECTION 1: HERO */}
      <section
        style={{
          position: 'relative',
          backgroundColor: '#f9fafb', // Clean, crisp light theme base
          backgroundImage: 'radial-gradient(at 0% 0%, #ffffff 0px, transparent 50%), radial-gradient(at 100% 100%, #f3f4f6 0px, transparent 50%)',
          padding: '10rem 5vw 4rem 5vw', // Scalable padding
          minHeight: '60vh',
          display: 'flex',
          alignItems: 'center',
          borderBottom: '1px solid #e5e7eb',
          overflow: 'hidden'
        }}
      >
        {/* Decorative subtle grid background for that "AI/Data" feel */}
        <div
          className="hero-bg-overlay"
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage: 'linear-gradient(#e5e7eb 1px, transparent 1px), linear-gradient(90deg, #e5e7eb 1px, transparent 1px)',
            backgroundSize: '40px 40px',
            opacity: 0.5,
            maskImage: 'linear-gradient(to bottom, black 20%, transparent 100%)',
            WebkitMaskImage: 'linear-gradient(to bottom, black 20%, transparent 100%)' // For Safari support
          }}
        />

        <div style={{ maxWidth: '960px', position: 'relative', zIndex: 2 }}>

          {/* Modern Pill Badge */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.35rem 1rem',
              borderRadius: '9999px',
              backgroundColor: '#eff6ff', // Light blue background
              border: '1px solid #bfdbfe',
              color: '#2563eb', // Accent blue
              fontSize: '0.875rem',
              fontWeight: 600,
              marginBottom: '2rem',
              letterSpacing: '0.05em',
              textTransform: 'uppercase',
              boxShadow: '0 2px 4px rgba(37, 99, 235, 0.05)'
            }}
          >
            <span
              style={{
                width: '8px',
                height: '8px',
                borderRadius: '50%',
                backgroundColor: '#3b82f6',
                display: 'inline-block'
              }}
            />
            The Retail Decision Intelligence
          </div>

          {/* High-Impact Editorial Display */}
          <h1
            className="editorial-display"
            style={{
              margin: '0 0 1.5rem 0',
              fontSize: 'clamp(2rem, 8vw, 7rem)', // Scales smoothly
              fontWeight: 700,
              color: '#111827', // Almost black for stark contrast
              letterSpacing: '-0.03em',
              lineHeight: 1
            }}
          >
            Black
            {/* <span style={{ color: '#2563eb' }}>.</span> */}
          </h1>

          {/* Highly Readable Subhead */}
          <p
            className="editorial-subhead"
            style={{
              maxWidth: '680px',
              marginBottom: '3.5rem',
              color: '#4b5563', // Soft, readable slate gray
              fontSize: '1.1rem',
              lineHeight: 1.7,
              fontWeight: 400
            }}
          >
            Turn passive retail CCTV footage into explainable customer decision intelligence.
            Understand what customers view, touch, reconsider, accept, and reject - using the infrastructure already present in your store.
          </p>

          {/* Elevated Buttons */}
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <Link
              to="/analyze"
              className="btn btn-primary"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.5rem',
                backgroundColor: '#111827',
                color: '#ffffff',
                padding: '1rem 2rem',
                borderRadius: '0.75rem', // Smooth rounded corners
                textDecoration: 'none',
                fontWeight: 500,
                fontSize: '1.125rem',
                transition: 'all 0.2s ease',
                boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)'
              }}
            >
              Analyze a Customer Journey <ArrowRight size={20} />
            </Link>

            <Link
              to="/behind"
              className="btn btn-outline"
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: '#ffffff',
                color: '#111827',
                border: '1px solid #d1d5db',
                padding: '1rem 2rem',
                borderRadius: '0.75rem',
                textDecoration: 'none',
                fontWeight: 500,
                fontSize: '1.125rem',
                transition: 'all 0.2s ease',
                boxShadow: '0 1px 2px 0 rgba(0, 0, 0, 0.05)'
              }}
            >
              See How Black Thinks
            </Link>
          </div>

        </div>
      </section>

      {/* SECTION 2: THE PROBLEM */}
      <section
        style={{
          padding: '4rem 5vw',
          backgroundColor: '#ffffff', // Crisp white background
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center'
        }}
      >
        <div style={{ maxWidth: '1000px', width: '100%' }}>

          {/* Section Kicker Pill */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              padding: '0.35rem 1rem',
              borderRadius: '9999px',
              backgroundColor: '#f3f4f6',
              border: '1px solid #e5e7eb',
              color: '#4b5563',
              fontSize: '0.875rem',
              fontWeight: 600,
              marginBottom: '1rem',
              // letterSpacing: '0.05em',
              // textTransform: 'uppercase'
            }}
          >
            Traditional CCTV vs Black
          </div>

          {/* Headlines */}
          <h2
            className="editorial-headline"
            style={{
              fontWeight: 700,
              color: '#111827',
              marginBottom: '1.5rem',
              letterSpacing: '-0.02em',
              lineHeight: 1.1
            }}
          >
            The Pre-Purchase Gap
          </h2>

          <p
            style={{
              fontSize: '1.1rem',
              color: '#4b5563',
              marginBottom: '2rem',
              maxWidth: '800px',
              lineHeight: 1.7
            }}
          >
            Standard store analytics tell you what sold at the cash register. Traditional security CCTV tells you what happened in front of the camera. <strong>Black builds the bridge between them</strong> to capture the customer's decision process before the sale.
          </p>

          {/* Elevated Comparison Matrix */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '1rem',
              border: '1px solid #e5e7eb',
              boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)',
              overflow: 'hidden'
            }}
          >
            {/* Header Row */}
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'minmax(200px, 1fr) 1.5fr 1.5fr',
                backgroundColor: '#f9fafb',
                borderBottom: '1px solid #e5e7eb',
                fontWeight: 600,
                fontSize: '1.05rem',
                // letterSpacing: '0.1em',
                // textTransform: 'uppercase'
              }}
            >
              <div style={{ padding: '1.5rem', color: '#6b7280', borderRight: '1px solid #e5e7eb' }}>Analysis Matrix</div>
              <div style={{ padding: '1.5rem', color: '#6b7280' }}>Traditional CCTV</div>
              <div style={{
                padding: '1.5rem',
                color: '#2563eb', // Accent blue
                backgroundColor: '#eff6ff',
                borderLeft: '1px solid #bfdbfe',
                borderBottom: '2px solid #3b82f6' // Highlight line
              }}>
                Black Retail Intelligence
              </div>
            </div>

            {/* Row 1 */}
            <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 1.5fr 1.5fr', borderBottom: '1px solid #e5e7eb' }}>
              <div style={{ padding: '1.5rem', fontWeight: 600, color: '#111827', borderRight: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Core Metric Captured
              </div>
              <div style={{ padding: '1.5rem', color: '#6b7280', display: 'flex', alignItems: 'center' }}>
                Footage storage for security review.
              </div>
              <div style={{ padding: '1.5rem', color: '#111827', fontWeight: 500, backgroundColor: '#f8fafc', borderLeft: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Physical customer decision path.
              </div>
            </div>

            {/* Row 2 */}
            <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 1.5fr 1.5fr', borderBottom: '1px solid #e5e7eb' }}>
              <div style={{ padding: '1.5rem', fontWeight: 600, color: '#111827', borderRight: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Active Questions Answered
              </div>
              <div style={{ padding: '1.5rem', color: '#6b7280', display: 'flex', alignItems: 'center' }}>
                "Did an incident occur on camera?"
              </div>
              <div style={{ padding: '1.5rem', color: '#111827', fontWeight: 500, backgroundColor: '#f8fafc', borderLeft: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                "Where did they hesitate? What did they return?"
              </div>
            </div>

            {/* Row 3 */}
            <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 1.5fr 1.5fr', borderBottom: '1px solid #e5e7eb' }}>
              <div style={{ padding: '1.5rem', fontWeight: 600, color: '#111827', borderRight: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Retail Actionability
              </div>
              <div style={{ padding: '1.5rem', color: '#6b7280', display: 'flex', alignItems: 'center' }}>
                Reactive loss prevention.
              </div>
              <div style={{ padding: '1.5rem', color: '#111827', fontWeight: 500, backgroundColor: '#f8fafc', borderLeft: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Proactive shelf configuration & marketing.
              </div>
            </div>

            {/* Row 4 */}
            <div style={{ display: 'grid', gridTemplateColumns: 'minmax(200px, 1fr) 1.5fr 1.5fr' }}>
              <div style={{ padding: '1.5rem', fontWeight: 600, color: '#111827', borderRight: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Pipeline Visibility
              </div>
              <div style={{ padding: '1.5rem', color: '#6b7280', display: 'flex', alignItems: 'center' }}>
                None. Raw video files.
              </div>
              <div style={{ padding: '1.5rem', color: '#111827', fontWeight: 500, backgroundColor: '#f8fafc', borderLeft: '1px solid #e5e7eb', display: 'flex', alignItems: 'center' }}>
                Fully explainable processing graph.
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* SECTION 3: TECHNICAL FLOW PIPELINE */}
      <section
        style={{
          backgroundColor: '#f9fafb', // Soft off-white to separate from Section 2
          borderTop: '1px solid #e5e7eb',
          borderBottom: '1px solid #e5e7eb',
          padding: '4rem 5vw',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center'
        }}
      >
        <div style={{ maxWidth: '1000px', margin: '0 auto' }}>

          {/* Section Kicker Pill */}
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              padding: '0.35rem 1rem',
              borderRadius: '9999px',
              backgroundColor: '#f3f4f6',
              border: '1px solid #e5e7eb',
              color: '#4b5563',
              fontSize: '0.875rem',
              fontWeight: 600,
              marginBottom: '1rem',
              // letterSpacing: '0.05em',
              // textTransform: 'uppercase'
            }}
          >
            Pipeline Architecture
          </div>

          <h2
            className="editorial-headline"
            style={{
              // fontSize: 'clamp(2.5rem, 5vw, 3.5rem)',
              fontWeight: 700,
              color: '#111827',
              letterSpacing: '-0.02em',
              marginBottom: '2rem'
            }}
          >
            From CCTV Frames to Reasoned Decisions
          </h2>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '4rem', position: 'relative' }}>

            {/* Left Column: Interactive Stage List */}
            <div>
              {pipelineStages.map((stage, idx) => {
                const isActive = activeStage === idx;
                return (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'flex-start',
                      gap: '1rem',
                      padding: '1.2rem',
                      borderRadius: '1rem',
                      marginBottom: '1rem',
                      cursor: 'pointer',
                      transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                      backgroundColor: isActive ? '#ffffff' : 'transparent',
                      border: isActive ? '2px solid #3b82f6' : '1px solid transparent',
                      boxShadow: isActive ? '0 10px 15px -3px rgba(37, 99, 235, 0.1), 0 4px 6px -2px rgba(37, 99, 235, 0.05)' : 'none',
                      transform: isActive ? 'translateX(10px)' : 'none'
                    }}
                    onMouseEnter={() => setActiveStage(idx)}
                  >
                    {/* Number Badge */}
                    <div
                      style={{
                        fontSize: '1.25rem',
                        fontWeight: 700,
                        color: isActive ? '#2563eb' : '#9ca3af',
                        // backgroundColor: isActive ? '#eff6ff' : '#f3f4f6',
                        minWidth: '48px',
                        height: '48px',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        borderRadius: '0.75rem',
                        transition: 'all 0.3s ease'
                      }}
                    >
                      0{idx + 1}
                    </div>

                    <div>
                      <h4 style={{ margin: '0 0 0 0', fontSize: '1.2rem', fontWeight: 600, color: isActive ? '#111827' : '#4b5563' }}>
                        {stage.title}
                      </h4>
                      <span
                        style={{
                          fontSize: '0.75rem',
                          fontWeight: 600,
                          letterSpacing: '0.1em',
                          color: isActive ? '#3b82f6' : '#9ca3af'
                        }}
                      >
                        {stage.subtitle}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Right Column: Active Stage Details (Sticky) */}
            <div style={{ position: 'relative' }}>
              <div
                style={{
                  position: 'sticky',
                  top: '2rem', // Keeps the panel in view when scrolling past
                  backgroundColor: '#ffffff',
                  borderRadius: '1.5rem',
                  border: '1px solid #e5e7eb',
                  padding: '2rem',
                  boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.5rem' }}>
                  <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: '#3b82f6' }} />
                  <span style={{ fontSize: '0.865rem', fontWeight: 600, color: '#3b82f6', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                    Active Stage Processing
                  </span>
                </div>

                <h3 style={{ fontSize: '1.85rem', fontWeight: 800, color: '#111827', margin: '0 0 1rem 0', lineHeight: 1.2 }}>
                  {pipelineStages[activeStage].title}
                </h3>

                <div
                  style={{
                    backgroundColor: '#f3f4f6',
                    padding: '0.75rem 1rem',
                    borderRadius: '0.5rem',
                    fontSize: '0.875rem',
                    color: '#4b5563',
                    marginBottom: '1rem',
                    border: '1px solid #e5e7eb'
                  }}
                >
                  <strong style={{ color: '#111827', fontSize: "1rem" }}>Technical Stack:</strong> {pipelineStages[activeStage].tech}
                </div>

                <p style={{ marginBottom: '1rem', fontSize: '1rem', color: '#4b5563', lineHeight: 1.7 }}>
                  {pipelineStages[activeStage].desc}
                </p>

                <div style={{ borderTop: '1px solid #e5e7eb', paddingTop: '1rem' }}>
                  <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.1em', color: '#6b7280' }}>
                    Pipeline Output
                  </span>

                  {/* Light Theme "Code/Data" Block */}
                  <div
                    style={{
                      fontFamily: 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace',
                      backgroundColor: '#f8fafc',
                      padding: '1.25rem',
                      borderRadius: '0.5rem',
                      border: '1px solid #e2e8f0',
                      borderLeft: '4px solid #3b82f6',
                      fontSize: '0.875rem',
                      color: '#0f172a', // Deep slate for readability
                      marginTop: '0.75rem',
                      lineHeight: 1.5
                    }}
                  >
                    {pipelineStages[activeStage].output}
                  </div>
                </div>
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* SECTION 4: PIXELS TO DECISIONS EXPLORER */}
      <section className="container" style={{ padding: '4rem 5vw' }}>
        <h2
          className="editorial-headline"
        >Pixels to Decisions</h2>
        <p style={{ fontSize: '1.1rem', color: 'var(--muted)', marginBottom: '2rem', maxWidth: '800px' }}>
          Trace how a raw CCTV video frame transforms step-by-step into structured customer decision intelligence. Select a step below to overlay processing outputs.
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 0.8fr', gap: '4rem' }}>
          <div>
            {pixelSteps[pixelStep].visual}
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {pixelSteps.map((step, idx) => (
              <button
                key={idx}
                style={{
                  display: 'flex',
                  textAlign: 'left',
                  background: pixelStep === idx ? 'var(--charcoal)' : 'transparent',
                  border: pixelStep === idx ? '1px solid var(--accent)' : '1px solid var(--border)',
                  padding: '1.25rem',
                  cursor: 'pointer',
                  alignItems: 'center',
                  gap: '1.5rem',
                  color: 'var(--off-white)',
                  transition: 'var(--transition-smooth)',
                }}
                onClick={() => setPixelStep(idx)}
              >
                <div style={{ fontSize: '1.5rem', color: 'var(--accent)' }}>0{idx + 1}</div>
                <div>
                  <h5 style={{ fontSize: '1.05rem', marginBottom: '0.25rem' }}>{step.label}</h5>
                  <p style={{ fontSize: '0.85rem', color: 'var(--muted)' }}>{step.desc}</p>
                </div>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* SECTION 5: WHAT RETAILERS RECEIVE */}
      <section style={{ backgroundColor: 'var(--charcoal)', borderBlock: '1px solid var(--border)', padding: '4rem 5vw' }}>
        <div className="container">
          <h2 className="editorial-headline">What Retailers Receive</h2>
          <p style={{ fontSize: '1.1rem', color: 'var(--muted)', marginBottom: '2rem', maxWidth: '800px' }}>
            Every analysis outputs an explainable journey card that separates <strong>observed behavior</strong> from <strong>retail interpretation</strong>. We do not present speculation as fact.
          </p>

          <div className="editorial-grid">
            <div className="premium-card" style={{ gridColumn: 'span 6' }}>
              <span className="label-technical">Observed Customer Behavior</span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', marginTop: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border)', paddingBottom: '0.75rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--muted)' }}>00:00 - 00:18</span>
                  <span style={{ fontWeight: 500, color: 'var(--warm-white)' }}>Viewing shelf</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border)', paddingBottom: '0.75rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--muted)' }}>00:18 - 00:31</span>
                  <span style={{ fontWeight: 500, color: 'var(--warm-white)' }}>Touching product</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border)', paddingBottom: '0.75rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--muted)' }}>00:31 - 00:46</span>
                  <span style={{ fontWeight: 500, color: 'var(--warm-white)' }}>Picking & Returning item</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border)', paddingBottom: '0.75rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--muted)' }}>00:46 - 00:58</span>
                  <span style={{ fontWeight: 500, color: 'var(--warm-white)' }}>Touching product</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '0.75rem' }}>
                  <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--muted)' }}>00:58 - 01:17</span>
                  <span style={{ fontWeight: 500, color: 'var(--warm-white)' }}>Picking & Putting item (Purchase)</span>
                </div>
              </div>
            </div>

            <div className="premium-card" style={{ gridColumn: 'span 6' }}>
              <span className="label-technical" style={{ color: 'var(--accent)' }}>Business Interpretation</span>
              <h3 style={{ fontFamily: 'var(--font-serif)', fontSize: '2.2rem', margin: '1rem 0' }}>High Interest • Moderate Hesitation</h3>
              <p style={{ color: 'var(--muted)', marginBottom: '2rem' }}>
                The customer demonstrated immediate interest, physically evaluated the product, briefly reconsidered, but finalized the purchase. Dwell times indicate product evaluation, not passivity.
              </p>
              <div style={{ display: 'flex', gap: '2rem', borderTop: '1px solid var(--border)', paddingTop: '1rem' }}>
                <div>
                  <div style={{ fontSize: '2.5rem', fontFamily: 'var(--font-serif)', color: 'var(--accent)' }}>0.42</div>
                  <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--muted)' }}>Hesitation Score</div>
                </div>
                <div>
                  <div style={{ fontSize: '2.5rem', fontFamily: 'var(--font-serif)', color: 'var(--accent)' }}>65.7%</div>
                  <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--muted)' }}>Purchase Ratio</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 6: FUTURE SCALING */}
      <section
        className="container"
        style={{
          padding: '4rem 5vw',
        }}
      >
        <span className="label-technical">Future Vision</span>
        <h2 className="editorial-headline">Synchronized Decision Intelligence</h2>
        <p style={{ fontSize: '1.1rem', color: 'var(--muted)', marginBottom: '2rem', maxWidth: '900px' }}>
          By integrating in-store cameras with pricing models, promotions, and real-time inventory systems, Black builds the ultimate physical retail feedback loop.
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '2rem' }}>
          <div style={{ border: '1px solid var(--border)', padding: '2.5rem', backgroundColor: 'var(--charcoal)', transition: 'var(--transition-smooth)' }}>
            <TrendingUp style={{ width: '32px', height: '32px', color: 'var(--accent)', marginBottom: '1.5rem' }} />
            <h4 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>Price Elasticity Mapping</h4>
            <p style={{ fontSize: '0.95rem', color: 'var(--muted)', lineHeight: 1.6 }}>Correlate changes in shelf price with customer touch and return rates before purchase completion.</p>
          </div>
          <div style={{ border: '1px solid var(--border)', padding: '2.5rem', backgroundColor: 'var(--charcoal)', transition: 'var(--transition-smooth)' }}>
            <Target style={{ width: '32px', height: '32px', color: 'var(--accent)', marginBottom: '1.5rem' }} />
            <h4 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>Promotion Engagement</h4>
            <p style={{ fontSize: '0.95rem', color: 'var(--muted)', lineHeight: 1.6 }}>Measure real-time engagement and hesitation times on promotional end-caps compared to standard shelves.</p>
          </div>
          <div style={{ border: '1px solid var(--border)', padding: '2.5rem', backgroundColor: 'var(--charcoal)', transition: 'var(--transition-smooth)' }}>
            <Zap style={{ width: '32px', height: '32px', color: 'var(--accent)', marginBottom: '1.5rem' }} />
            <h4 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>Shelf Placement Auditing</h4>
            <p style={{ fontSize: '0.95rem', color: 'var(--muted)', lineHeight: 1.6 }}>Determine which shelf heights and row alignments convert highest attention into purchases.</p>
          </div>
        </div>
      </section>
      <style>{`
        .btn-primary:hover {
          transform: translateY(-2px);
          background-color: #1f2937;
        }
        .btn-outline:hover {
          transform: translateY(-2px);
          background-color: #f9fafb;
        }
      `}</style>
    </div>
  );
}