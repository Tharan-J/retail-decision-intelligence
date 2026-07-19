// BusinessImpact.jsx
import React from 'react';
import { ArrowRight, BarChart2, ShieldCheck, Target, Layers } from 'lucide-react';

export default function BusinessImpact() {
  return (
    <div className="page-content container animate-fade-in">
      <div className="section-header">
        <span className="label-technical">Strategy</span>
        <h2 className="editorial-headline">Business Impact</h2>
        <p>Connecting physical retail gestures to store conversion rates, product visibility, and automated merchandising audit operations.</p>
      </div>

      {/* Integration points section */}
      <section className="integration-strategy">
        <div className="editorial-grid">
          <div className="premium-card col-6">
            <span className="label-technical">POS Integration</span>
            <h4>Validating Intent Against Sales</h4>
            <p>
              By aligning Black's shelf decision matrices directly with point-of-sale receipt times, retailers can isolate high-interest products that are frequently touched and carried, but abandoned elsewhere in store aisles.
            </p>
          </div>

          <div className="premium-card col-6">
            <span className="label-technical">Dynamic Merchandising</span>
            <h4>Automating Layout Auditing</h4>
            <p>
              Rather than waiting for monthly sales reconciliations to notice a shelf placement issue, store operators receive automated notifications when views to touch conversion drop below localized row benchmarks.
            </p>
          </div>
        </div>
      </section>

      {/* ROI Case study numbers */}
      <section className="roi-metrics-section">
        <span className="label-technical text-accent">Commercial Proof Points</span>
        <h3 className="section-title">Measurable Store Optimization</h3>
        <p className="section-subtitle">Illustrative outcomes demonstrating the leverage of pre-purchase behavior tracking.</p>

        <div className="roi-grid">
          <div className="roi-card">
            <div className="roi-stat">+14%</div>
            <h5>Conversion Lift</h5>
            <p>Achieved by rearranging shelf spacing patterns on friction rows identified by Black.</p>
          </div>
          <div className="roi-card">
            <div className="roi-stat">-22%</div>
            <h5>Friction Reduction</h5>
            <p>Decrease in checkout cart abandonment by adjusting product sizing placement heights.</p>
          </div>
          <div className="roi-card">
            <div className="roi-stat">100%</div>
            <h5>Audit Coverage</h5>
            <p>Automated real-time reporting compared to slow and expensive manual audit observers.</p>
          </div>
        </div>
      </section>

      {/* The Vision Block */}
      <section className="future-architecture-card premium-card">
        <div className="vision-header-row">
          <div>
            <span className="label-technical accent-text">The Roadmap</span>
            <h3>Synthesizing Offline & Online Retail Loops</h3>
          </div>
          <Layers size={36} className="text-accent" />
        </div>
        <p>
          Physical retail has operated in the dark for decades—knowing only what customers buy, never what they consider. Black changes this dynamic by bringing the web-like search-to-cart funnel into physical brick-and-mortar stores. The future of retail relies on real-time optimization of layout geometries, packaging parameters, and price elasticity calculated from observed customer hesitation profiles.
        </p>
      </section>

      {styleOverrides}
    </div>
  );
}

const styleOverrides = (
  <style>{`
    .col-6 {
      grid-column: span 6;
    }
    .integration-strategy {
      margin-bottom: 5rem;
    }
    .integration-strategy h4 {
      font-size: 1.35rem;
      margin: 0.5rem 0 1rem;
    }
    .integration-strategy p {
      font-size: 0.95rem;
      color: var(--muted);
      line-height: 1.6;
    }

    /* ROI Grid section */
    .roi-metrics-section {
      margin: 6rem 0;
    }
    .section-title {
      font-family: var(--font-serif);
      font-size: 2.5rem;
      margin: 0.5rem 0;
    }
    .section-subtitle {
      color: var(--muted);
      margin-bottom: 4rem;
    }
    .roi-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 2rem;
    }
    .roi-card {
      border: 1px solid var(--border);
      background-color: var(--charcoal);
      padding: 3rem 2rem;
      text-align: center;
      transition: var(--transition-smooth);
    }
    .roi-card:hover {
      border-color: var(--accent);
    }
    .roi-stat {
      font-family: var(--font-serif);
      font-size: 4rem;
      color: var(--accent);
      line-height: 1;
      margin-bottom: 1rem;
    }
    .roi-card h5 {
      font-size: 1.1rem;
      margin-bottom: 0.75rem;
    }
    .roi-card p {
      font-size: 0.85rem;
      color: var(--muted);
      line-height: 1.5;
    }

    /* Future Architecture block */
    .future-architecture-card {
      background: linear-gradient(135deg, var(--accent-light) 0%, var(--bg-card) 100%);
      padding: 4rem;
      border-left: 4px solid var(--accent);
    }
    .vision-header-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 2rem;
    }
    .vision-header-row h3 {
      font-family: var(--font-serif);
      font-size: 2rem;
      margin-top: 0.5rem;
    }
    .future-architecture-card p {
      font-size: 1.1rem;
      color: var(--text-secondary);
      line-height: 1.7;
      max-width: 950px;
    }
  `}</style>
);
