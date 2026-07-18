// CustomerIntelligence.jsx  — Light professional theme, clean metrics dashboard
import React, { useState, useEffect } from 'react';
import { intelligenceService } from '../services/intelligenceService';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, CheckCircle, HelpCircle, ArrowRight, Sparkles } from 'lucide-react';

export default function CustomerIntelligence() {
  const [analyticsData, setAnalyticsData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedShelf, setSelectedShelf] = useState(null);
  const [selectedSessionNode, setSelectedSessionNode] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    async function loadData() {
      try {
        const data = await intelligenceService.getRetailIntelligence();
        setAnalyticsData(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="container" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '60vh', gap: '1rem' }}>
        <div className="spinner" />
        <p style={{ color: 'var(--text-secondary)', fontWeight: 500, fontSize: '0.9rem' }}>Loading Retail Intelligence Briefing...</p>
      </div>
    );
  }

  const { analytics, shelf_intelligence } = analyticsData;

  const landscapeNodes = [
    { id: 'demo_accepted',  decision: 'ACCEPTED',  score: 0.18, x: 20, y: 35, text: 'Purchased items with zero hesitation (Zone A)' },
    { id: 'sess_02',        decision: 'ACCEPTED',  score: 0.12, x: 15, y: 60, text: 'Direct select, quick checkout (Zone A)' },
    { id: 'sess_03',        decision: 'ACCEPTED',  score: 0.22, x: 28, y: 70, text: 'Examined multi-items, bought one (Zone A)' },
    { id: 'demo_hesitated', decision: 'HESITATED', score: 0.42, x: 52, y: 30, text: 'Hesitated on price before accepting (Zone B)' },
    { id: 'sess_06',        decision: 'HESITATED', score: 0.38, x: 48, y: 55, text: 'Replaced item thrice, final buy (Zone B)' },
    { id: 'demo_rejected',  decision: 'REJECTED',  score: 0.13, x: 80, y: 40, text: 'Touched and returned item to shelf (Zone C)' },
    { id: 'sess_09',        decision: 'REJECTED',  score: 0.08, x: 85, y: 65, text: 'Looked at packaging, did not touch (Zone C)' },
  ];

  const decisionColor = (d) => d === 'ACCEPTED' ? 'var(--accepted)' : d === 'REJECTED' ? 'var(--rejected)' : 'var(--hesitated)';

  return (
    <div className="page container fade-up" style={{ paddingBottom: '4rem' }}>

      {/* ── HEADER ── */}
      <div style={{ marginBottom: '2.5rem', borderBottom: '1px solid var(--border)', paddingBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <Sparkles size={14} style={{ color: 'var(--accent)' }} />
          <span className="mono label-sm">Intelligence Briefing</span>
        </div>
        <h2 style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.5rem', letterSpacing: '-0.025em' }}>
          Customer intent on <span style={{ color: 'var(--accent)' }}>Shelf Row 2</span> indicates significant hesitation prior to purchase.
        </h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
          Real-time spatial decision analysis from passive in-store CCTV streams.
        </p>
      </div>

      {/* ── METRICS ROW ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '1rem', marginBottom: '2.5rem' }}>
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.375rem' }}>
          <span className="mono label-sm">Sessions Analyzed</span>
          <div style={{ fontSize: '2.5rem', fontWeight: 800, color: 'var(--text-primary)', letterSpacing: '-0.04em', lineHeight: 1 }}>{analytics.total_sessions}</div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Live active CCTV tracking</span>
        </div>
        {[
          { label: 'Accepted', val: analytics.total_accepted, color: 'var(--accepted)', sub: 'High intent conversion' },
          { label: 'Rejected', val: analytics.total_rejected, color: 'var(--rejected)', sub: 'Returned back to shelf' },
          { label: 'Hesitated', val: analytics.total_hesitated, color: 'var(--hesitated)', sub: 'Deliberated and purchased' },
        ].map(({ label, val, color, sub }) => (
          <div key={label} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.375rem', borderLeft: `4px solid ${color}` }}>
            <span className="mono label-sm">{label} Interactions</span>
            <div style={{ fontSize: '2.5rem', fontWeight: 800, color, letterSpacing: '-0.04em', lineHeight: 1 }}>{val}</div>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{sub}</span>
          </div>
        ))}
      </div>

      {/* ── DECISION SPACE MAP ── */}
      <div style={{ display: 'grid', gridTemplateColumns: '1.25fr 0.75fr', gap: '1.5rem', marginBottom: '2.5rem' }} className="grid-stack">
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '360px' }}>
          <div>
            <span className="mono label-sm">Spatial Analysis</span>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem' }}>Decision Space Map</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Click a node to audit session decision factors.</p>
          </div>

          <div style={{ flex: 1, position: 'relative', background: 'var(--bg-muted)', border: '1px solid var(--border)', borderRadius: '8px', overflow: 'hidden' }}>
            {/* dot grid */}
            <div style={{ position: 'absolute', inset: 0, opacity: 0.07, backgroundImage: 'radial-gradient(var(--text-primary) 1px, transparent 0)', backgroundSize: '22px 22px' }} />

            {/* zone labels */}
            {[
              { label: 'ZONE A: ACCEPT', style: { bottom: 10, left: 12 } },
              { label: 'ZONE B: HESITATE', style: { bottom: 10, left: '50%', transform: 'translateX(-50%)' } },
              { label: 'ZONE C: REJECT', style: { bottom: 10, right: 12 } },
            ].map(({ label, style }) => (
              <div key={label} style={{ position: 'absolute', fontSize: '0.6rem', fontWeight: 700, color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', ...style }}>{label}</div>
            ))}

            {/* zone dividers */}
            <div style={{ position: 'absolute', top: 0, bottom: 28, left: '33.3%', width: '1px', background: 'var(--border)', opacity: 0.5 }} />
            <div style={{ position: 'absolute', top: 0, bottom: 28, left: '66.6%', width: '1px', background: 'var(--border)', opacity: 0.5 }} />

            {landscapeNodes.map((node) => (
              <button
                key={node.id}
                style={{
                  position: 'absolute',
                  left: `${node.x}%`, top: `${node.y}%`,
                  transform: 'translate(-50%, -50%)',
                  width: 28, height: 28,
                  borderRadius: '50%',
                  border: 'none',
                  background: 'transparent',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  cursor: 'pointer', zIndex: 5, padding: 0,
                }}
                onClick={() => setSelectedSessionNode(node)}
                title={node.text}
              >
                <div style={{
                  width: selectedSessionNode?.id === node.id ? 14 : 10,
                  height: selectedSessionNode?.id === node.id ? 14 : 10,
                  borderRadius: '50%',
                  backgroundColor: decisionColor(node.decision),
                  border: `2px solid ${selectedSessionNode?.id === node.id ? 'var(--bg-card)' : 'rgba(255,255,255,0.6)'}`,
                  boxShadow: selectedSessionNode?.id === node.id ? `0 0 0 3px ${decisionColor(node.decision)}40` : 'var(--shadow-sm)',
                  transition: 'all 0.2s ease',
                }} />
              </button>
            ))}
          </div>
        </div>

        {/* Session detail pane */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', minHeight: '360px' }}>
          {selectedSessionNode ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <span className="mono label-sm">Session Details</span>
                <h3 style={{ fontSize: '1.15rem', fontWeight: 700, marginTop: '0.25rem' }}>{selectedSessionNode.id.toUpperCase()}</h3>
              </div>
              <span className={`badge badge-${selectedSessionNode.decision.toLowerCase()}`} style={{ alignSelf: 'flex-start' }}>
                {selectedSessionNode.decision === 'HESITATED' ? 'HESITATED THEN ACCEPTED' : selectedSessionNode.decision}
              </span>
              <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>{selectedSessionNode.text}</p>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', borderTop: '1px solid var(--border)', paddingTop: '1rem' }}>
                <div>
                  <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="mono">Hesitation Score</span>
                  <div style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--accent)', marginTop: '0.25rem' }}>{selectedSessionNode.score}</div>
                </div>
              </div>
              <button className="btn btn-primary" style={{ width: '100%' }} onClick={() => navigate(`/sessions?id=${selectedSessionNode.id}`)}>
                Inspect Full Journey <ArrowRight size={14} />
              </button>
            </div>
          ) : (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-muted)' }}>
              <HelpCircle size={28} style={{ marginBottom: '0.75rem', color: 'var(--border-strong)' }} />
              <p style={{ fontSize: '0.825rem' }}>Select a node from the Decision Space Map to view the session's purchase journey.</p>
            </div>
          )}
        </div>
      </div>

      {/* ── BEHAVIORAL FUNNEL + SHELF ZONES ── */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '2.5rem' }} className="grid-stack">
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div>
            <span className="mono label-sm">Transition Analysis</span>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem' }}>Behavioral Stage Conversion</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Aggregated counts of physical transitions between shelf actions.</p>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.875rem' }}>
            {analytics.behavioral_flow.map((flow, i) => (
              <div key={i}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.725rem', marginBottom: '0.3rem' }} className="mono">
                  <span style={{ color: 'var(--text-secondary)' }}>{flow.from} → {flow.to}</span>
                  <strong style={{ color: 'var(--text-primary)' }}>{flow.count}</strong>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${Math.min((flow.count / 20) * 100, 100)}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div>
            <span className="mono label-sm">Zone Intelligence</span>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem' }}>Physical Shelf Zones</h3>
            <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Click to view view-to-touch analytics per zone.</p>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.625rem' }}>
            {shelf_intelligence.map((shelf) => (
              <button
                key={shelf.shelf_id}
                className="btn btn-outline"
                style={{
                  width: '100%', display: 'flex', flexDirection: 'column',
                  alignItems: 'stretch', padding: '0.875rem', textAlign: 'left',
                  height: 'auto', gap: '0.5rem',
                  borderColor: selectedShelf?.shelf_id === shelf.shelf_id ? 'var(--accent)' : 'var(--border)',
                  background: selectedShelf?.shelf_id === shelf.shelf_id ? 'var(--accent-light)' : 'transparent',
                  borderRadius: '8px',
                }}
                onClick={() => setSelectedShelf(selectedShelf?.shelf_id === shelf.shelf_id ? null : shelf)}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.825rem' }}>{shelf.shelf_label}</span>
                  {shelf.friction_flag && <span className="badge badge-rejected" style={{ fontSize: '0.55rem' }}>Friction Row</span>}
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.375rem', fontSize: '0.7rem', width: '100%' }} className="mono">
                  <div style={{ color: 'var(--text-secondary)' }}>Views: <strong>{shelf.total_views}</strong></div>
                  <div style={{ color: 'var(--text-secondary)' }}>Touches: <strong>{shelf.total_touches}</strong></div>
                  <div style={{ color: 'var(--text-secondary)' }}>Accepts: <strong>{shelf.total_accepted}</strong></div>
                </div>
              </button>
            ))}
          </div>

          {selectedShelf && (
            <div style={{ padding: '0.875rem', background: 'var(--bg-muted)', borderRadius: '8px', border: '1px solid var(--border)' }}>
              <span className="mono label-sm" style={{ display: 'block', marginBottom: '0.375rem' }}>Zone Audit</span>
              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                View → Touch: <strong>{Math.round((selectedShelf.total_touches / selectedShelf.total_views) * 100)}%</strong>.
                {' '}Touch → Purchase: <strong>{Math.round((selectedShelf.total_accepted / selectedShelf.total_touches) * 100)}%</strong>.
              </p>
              {selectedShelf.friction_flag && (
                <div style={{ display: 'flex', gap: '0.375rem', color: 'var(--rejected)', marginTop: '0.5rem', fontSize: '0.75rem', alignItems: 'center' }}>
                  <AlertTriangle size={13} />
                  <span>High hesitation row. Audit product layout density or visual guides.</span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* ── ACTION AUDIT CALLOUTS ── */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }} className="grid-stack">
        <div className="card" style={{ borderLeft: '4px solid var(--rejected)', background: 'rgba(220,38,38,0.02)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
            <AlertTriangle size={15} style={{ color: 'var(--rejected)' }} />
            <span className="mono label-sm" style={{ color: 'var(--rejected)' }}>Attention Needed</span>
          </div>
          <h4 style={{ fontWeight: 600, marginBottom: '0.375rem', fontSize: '0.925rem' }}>Row 2 Attention Trigger</h4>
          <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>
            Customers display repeated touches without completion. High return rates suggest pricing or visual description mismatch at shelf level.
          </p>
        </div>
        <div className="card" style={{ borderLeft: '4px solid var(--accepted)', background: 'rgba(22,163,74,0.02)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
            <CheckCircle size={15} style={{ color: 'var(--accepted)' }} />
            <span className="mono label-sm" style={{ color: 'var(--accepted)' }}>Optimized Row</span>
          </div>
          <h4 style={{ fontWeight: 600, marginBottom: '0.375rem', fontSize: '0.925rem' }}>Row 1 Performance Summary</h4>
          <p style={{ fontSize: '0.825rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>
            Optimal dwell-to-purchase ratios. Minimal hesitation and immediate decision cycles validate current planogram spacing structure.
          </p>
        </div>
      </div>
    </div>
  );
}
