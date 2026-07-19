// VideoIntelligence.jsx
import React, { useState, useEffect, useRef, useCallback } from 'react';
import { intelligenceService } from '../services/intelligenceService';
import { Upload, CheckCircle, AlertTriangle, Play, FileText, ChevronDown, ChevronUp, Download, Clock } from 'lucide-react';

export default function VideoIntelligence() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [analysisId, setAnalysisId] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [explainDrawerOpen, setExplainDrawerOpen] = useState(false);
  const [isDragging, setIsDragging] = useState(false);

  const terminalEndRef = useRef(null);
  const terminalRef = useRef(null);
  const logCountRef = useRef(0);

  // Auto-scroll logs — use instant (no smooth) to avoid jank during rapid updates
  useEffect(() => {
    const logCount = status?.logs?.length || 0;
    if (logCount !== logCountRef.current && terminalRef.current) {
      logCountRef.current = logCount;
      // Use instant scroll to prevent lag during rapid log updates
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [status?.logs?.length]);

  // Backend status polling loop
  useEffect(() => {
    let interval = null;
    if (uploading && analysisId) {
      const pollStatus = async () => {
        try {
          const statusRes = await intelligenceService.getAnalysisStatus(analysisId);
          setStatus(statusRes);

          if (statusRes.status === 'COMPLETE') {
            setUploading(false);
            clearInterval(interval);
            const resultRes = await intelligenceService.getAnalysisResult(analysisId, sessionId);
            setResult(resultRes);
          } else if (statusRes.status === 'ERROR') {
            setError(statusRes.error_message || 'Analysis pipeline encountered an error.');
            setUploading(false);
            clearInterval(interval);
          }
        } catch (err) {
          setError('Polling error: ' + err.message);
          setUploading(false);
          clearInterval(interval);
        }
      };

      pollStatus();
      interval = setInterval(pollStatus, 2500);
    }
    return () => { if (interval) clearInterval(interval); };
  }, [uploading, analysisId, sessionId]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) setSelectedFile(e.target.files[0]);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('video/')) setSelectedFile(file);
  };

  const handleUploadSubmit = async (e) => {
    e.preventDefault();
    if (!selectedFile) return;
    setUploading(true);
    setError(null);
    setResult(null);
    setStatus(null);
    logCountRef.current = 0;
    try {
      const response = await intelligenceService.analyzeVideo(selectedFile);
      setAnalysisId(response.analysis_id);
      setSessionId(response.session_id);
    } catch (err) {
      setError('Upload failed: ' + err.message);
      setUploading(false);
    }
  };

  const resetFlow = () => {
    setResult(null);
    setSelectedFile(null);
    setStatus(null);
    setError(null);
    setAnalysisId(null);
    setSessionId(null);
    logCountRef.current = 0;
  };

  const getActionColor = (action) => {
    switch (action) {
      case 'Viewing': return 'var(--action-viewing)';
      case 'Touching': return 'var(--action-touching)';
      case 'Picking & Putting': return 'var(--action-putting)';
      case 'Picking & Returning': return 'var(--action-returning)';
      default: return 'var(--text-muted)';
    }
  };

  const getLogClass = (msg) => {
    if (!msg) return '';
    const m = msg.toLowerCase();
    if (m.includes('error') || m.includes('failed') || m.includes('exception')) return 'log-err';
    if (m.includes('warning') || m.includes('warn')) return 'log-warn';
    if (m.includes('✓') || m.includes('complete') || m.includes('success') || m.includes('saved')) return 'log-ok';
    return '';
  };

  return (
    <div className="page container fade-up" style={{ paddingBottom: '4rem' }}>
      {/* Header */}
      <div style={{ marginBottom: '2.5rem', borderBottom: '1px solid var(--border)', paddingBottom: '1.5rem' }}>
        <span className="mono label-sm">Video Processing Pipeline</span>
        <h2 style={{ fontSize: '1.75rem', fontWeight: 700, marginTop: '0.375rem' }}>Video Intelligence Workspace</h2>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginTop: '0.375rem' }}>
          Upload CCTV video footage to reconstruct customer behaviors and shelf interactions.
        </p>
      </div>

      {/* ── UPLOAD STATE ── */}
      {!uploading && !result && (
        <div style={{ maxWidth: '640px', margin: '0 auto' }}>
          <form onSubmit={handleUploadSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div
              onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={handleDrop}
              style={{
                border: `2px dashed ${isDragging ? 'var(--accent)' : selectedFile ? 'var(--accepted)' : 'var(--border-strong)'}`,
                borderRadius: '12px',
                padding: '3rem 1.5rem',
                background: isDragging ? 'var(--accent-light)' : selectedFile ? 'var(--accepted-bg)' : 'var(--bg-muted)',
                display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem',
                transition: 'all var(--duration) var(--ease)',
                cursor: 'pointer',
              }}
              onClick={() => document.getElementById('file-input').click()}
            >
              <div style={{
                width: '52px', height: '52px', borderRadius: '12px',
                background: selectedFile ? 'var(--accepted-bg)' : 'var(--bg-card)',
                border: '1px solid var(--border)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                boxShadow: 'var(--shadow-sm)',
              }}>
                <Upload size={22} style={{ color: selectedFile ? 'var(--accepted)' : 'var(--text-muted)' }} />
              </div>
              <div style={{ textAlign: 'center' }}>
                <p style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.9rem' }}>
                  {selectedFile ? selectedFile.name : 'Drop video file here or click to browse'}
                </p>
                {selectedFile
                  ? <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                      {(selectedFile.size / 1024 / 1024).toFixed(1)} MB — ready to analyze
                    </p>
                  : <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>MP4, MOV, AVI — CCTV footage</p>
                }
              </div>
              <input type="file" id="file-input" accept="video/*" onChange={handleFileChange} style={{ display: 'none' }} />
            </div>

            {selectedFile && (
              <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>
                <Play size={15} /> Start Analysis Pipeline
              </button>
            )}
          </form>

          {error && (
            <div style={{
              display: 'flex', gap: '0.75rem', padding: '1rem 1.25rem',
              background: 'var(--rejected-bg)', border: '1px solid var(--rejected-border)',
              borderRadius: '8px', color: 'var(--rejected)', marginTop: '1.5rem',
              fontSize: '0.85rem', alignItems: 'flex-start',
            }}>
              <AlertTriangle size={16} style={{ flexShrink: 0, marginTop: '1px' }} />
              <span>{error}</span>
            </div>
          )}
        </div>
      )}

      {/* ── PIPELINE LIVE STATUS ── */}
      {uploading && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.1fr', gap: '1.5rem' }} className="grid-stack">
          {/* Stage tracker */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            <div>
              <span className="mono label-sm">Active Execution</span>
              <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: '0.25rem' }}>Pipeline Stages</h3>
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
                <span className="mono" style={{ fontWeight: 600, color: 'var(--accent)' }}>
                  {status?.current_stage_label || 'Initialising...'}
                </span>
                <span className="mono" style={{ color: 'var(--text-muted)' }}>{status?.progress_percent || 0}%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: `${status?.progress_percent || 0}%` }} />
              </div>
            </div>

            <div className="stage-list">
              {(status?.stages || []).map((stage) => (
                <div key={stage.stage_id} className={`stage-item ${stage.status.toLowerCase()}`}>
                  <div style={{ width: 18, height: 18, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                    {stage.status === 'COMPLETE' && <CheckCircle size={15} style={{ color: 'var(--accepted)' }} />}
                    {stage.status === 'RUNNING' && <div className="spinner spinner-sm" />}
                    {stage.status === 'WAITING' && <div style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--border-strong)' }} />}
                  </div>
                  <span style={{ fontSize: '0.825rem', fontWeight: stage.status === 'RUNNING' ? 600 : 400, color: stage.status === 'RUNNING' ? 'var(--accent)' : 'var(--text-secondary)' }}>
                    {stage.label}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Log terminal */}
          <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <span className="mono label-sm">Stdout</span>
                <h3 style={{ fontSize: '1.1rem', fontWeight: 700, marginTop: '0.25rem' }}>Live Pipeline Logs</h3>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.375rem', fontSize: '0.7rem', color: 'var(--accepted)', fontFamily: 'var(--font-mono)' }}>
                <div style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--accepted)', animation: 'pulse-dot 1.5s ease infinite' }} />
                LIVE
              </div>
            </div>

            <div
              ref={terminalRef}
              className="log-terminal"
              style={{ flex: 1, minHeight: '380px', maxHeight: '420px' }}
            >
              {(status?.logs || []).length === 0 && (
                <div style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.75rem' }}>
                  Waiting for pipeline output...
                </div>
              )}
              {(status?.logs || []).map((log, idx) => (
                <div key={idx} className="log-entry">
                  <span className="log-ts">[{log.timestamp || '00:00:00'}]</span>
                  <span className={`log-msg ${getLogClass(log.message)}`}>{log.message || ''}</span>
                </div>
              ))}
              <div ref={terminalEndRef} />
            </div>
          </div>
        </div>
      )}

      {/* ── LOADING RESULT STATE ── */}
      {!uploading && !result && status?.status === 'COMPLETE' && !error && (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem', padding: '3rem' }}>
          <div className="spinner" />
          <p style={{ color: 'var(--text-secondary)', fontWeight: 500 }}>Loading analysis results...</p>
        </div>
      )}

      {/* ── RESULTS STATE ── */}
      {result && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Decision header */}
          <div className="card" style={{ borderLeft: '4px solid var(--accent)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
              <div>
                <span className="mono label-sm">Completed Results</span>
                <h3 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '0.25rem 0' }}>
                  Session: {(result.session_id || '').toUpperCase()}
                </h3>
                <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)', maxWidth: '600px' }}>
                  {result.decision?.reason || 'No outcome reason narrative returned.'}
                </p>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', alignItems: 'flex-end' }}>
                <span className={`badge ${
                  result.decision?.decision === 'ACCEPTED' ? 'badge-accepted' :
                  result.decision?.decision === 'REJECTED' ? 'badge-rejected' : 'badge-hesitated'
                }`}>
                  {result.decision?.decision === 'HESITATED' ? 'HESITATED THEN ACCEPTED' : (result.decision?.decision || 'UNKNOWN')}
                </span>
                <a href={`/api/report/${result.session_id}`} download className="btn btn-outline"
                  style={{ padding: '0.375rem 0.875rem', fontSize: '0.8rem', gap: '0.375rem' }}>
                  <Download size={13} /> Download Report
                </a>
              </div>
            </div>

            <div style={{
              display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
              gap: '1rem', borderTop: '1px solid var(--border)', paddingTop: '1rem', marginTop: '1.25rem',
              fontSize: '0.72rem',
            }} className="mono">
              <div>FILE: <strong style={{ color: 'var(--text-primary)' }}>{result.video?.filename || 'N/A'}</strong></div>
              <div>DURATION: <strong style={{ color: 'var(--text-primary)' }}>{result.video?.duration_seconds || 0}s</strong></div>
              <div>FPS: <strong style={{ color: 'var(--text-primary)' }}>{result.video?.fps || 15}</strong></div>
              <div>CONFIDENCE: <strong style={{ color: 'var(--text-primary)' }}>{Math.round((result.decision?.confidence || 0) * 100)}%</strong></div>
            </div>
          </div>

          {/* Timeline */}
          <div className="card">
            <span className="mono label-sm">Behavioral Sequence Track</span>
            <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem', marginBottom: '1rem' }}>Segment Timeline</h3>
            <div style={{ height: '32px', background: 'var(--bg-muted)', border: '1px solid var(--border)', borderRadius: '6px', width: '100%', display: 'flex', overflow: 'hidden' }}>
              {(result.segments || []).length > 0 ? (
                (result.segments || []).map((seg, idx) => {
                  const w = (seg.duration / (result.video?.duration_seconds || 1)) * 100;
                  return <div key={idx} style={{ width: `${w}%`, backgroundColor: getActionColor(seg.action), opacity: 0.85, borderRight: '1px solid rgba(255,255,255,0.3)', height: '100%', cursor: 'help' }} title={`${seg.action}: ${seg.duration}s`} />;
                })
              ) : (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '100%', fontSize: '0.8rem', color: 'var(--text-muted)' }}>No segments recorded.</div>
              )}
            </div>
            <div style={{ display: 'flex', gap: '1.25rem', flexWrap: 'wrap', marginTop: '0.75rem' }}>
              {[['Viewing','--action-viewing'],['Touching','--action-touching'],['Putting','--action-putting'],['Returning','--action-returning']].map(([l,c]) => (
                <div key={l} style={{ display: 'flex', alignItems: 'center', gap: '0.375rem', fontSize: '0.72rem', color: 'var(--text-secondary)' }}>
                  <div style={{ width: 8, height: 8, borderRadius: 2, backgroundColor: `var(${c})` }} /> {l}
                </div>
              ))}
            </div>
          </div>

          {/* Metrics grid */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', gap: '1.5rem' }} className="grid-stack">
            {/* Journey graph SVG */}
            <div className="card" style={{ minHeight: '340px', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <span className="mono label-sm">State Transitions</span>
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem' }}>Directed Journey Map</h3>
              </div>
              <div style={{ flex: 1, border: '1px solid var(--border)', background: 'var(--bg-muted)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1rem' }}>
                <svg viewBox="0 0 500 300" style={{ width: '100%', height: '100%', maxHeight: '260px' }}>
                  <defs>
                    <marker id="arr" viewBox="0 0 10 10" refX="24" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                      <path d="M 0 2 L 10 5 L 0 8 z" fill="var(--text-muted)" />
                    </marker>
                  </defs>
                  {(result.journey_graph?.edges || []).map((edge, idx) => {
                    const pos = { 'Viewing': {x:90,y:150}, 'Touching': {x:250,y:70}, 'Picking & Putting': {x:410,y:150}, 'Picking & Returning': {x:250,y:230} };
                    const f = pos[edge.from] || {x:250,y:150}; const t = pos[edge.to] || {x:250,y:150};
                    return (
                      <g key={idx}>
                        <line x1={f.x} y1={f.y} x2={t.x} y2={t.y} stroke="var(--border-strong)" strokeWidth="1.5" markerEnd="url(#arr)" strokeDasharray="4 2" />
                        <text x={(f.x+t.x)/2} y={(f.y+t.y)/2-6} fill="var(--accent)" fontSize="9" fontFamily="var(--font-mono)" textAnchor="middle" fontWeight="700">{edge.count}x</text>
                      </g>
                    );
                  })}
                  {['Viewing','Touching','Picking & Putting','Picking & Returning'].map((n, idx) => {
                    const pos = { 'Viewing': {x:90,y:150}, 'Touching': {x:250,y:70}, 'Picking & Putting': {x:410,y:150}, 'Picking & Returning': {x:250,y:230} };
                    const p = pos[n];
                    const nd = (result.journey_graph?.nodes || []).find(x => x.action === n) || {occurrences:0,total_duration:0};
                    if (nd.occurrences === 0 && n === 'Touching') return null;
                    return (
                      <g key={idx} transform={`translate(${p.x},${p.y})`}>
                        <circle r="22" fill="var(--bg-card)" stroke={getActionColor(n)} strokeWidth="2.5" />
                        <text dy="4" textAnchor="middle" fill="var(--text-primary)" fontSize="8" fontWeight="700">{n.split(' ').pop()}</text>
                        <text dy="30" textAnchor="middle" fill="var(--text-muted)" fontSize="7.5" fontFamily="var(--font-mono)">{nd.total_duration}s</text>
                      </g>
                    );
                  })}
                </svg>
              </div>
            </div>

            {/* Behavioral metrics */}
            <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              <div>
                <span className="mono label-sm">Behavioral Metrics</span>
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.25rem' }}>Interaction Profile</h3>
              </div>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.825rem', marginBottom: '0.375rem' }}>
                  <span>Hesitation Index</span>
                  <strong>{result.session_profile?.hesitation_score || 0.0}</strong>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${(result.session_profile?.hesitation_score || 0) * 100}%`, background: 'var(--hesitated)' }} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.65rem', color: 'var(--text-muted)', marginTop: '0.25rem' }} className="mono">
                  <span>Low Friction</span><span>Threshold: 0.30</span>
                </div>
              </div>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.825rem', marginBottom: '0.375rem' }}>
                  <span>Pre-Purchase Time Ratio</span>
                  <strong>{Math.round((result.session_profile?.pre_purchase_time_ratio || 0) * 100)}%</strong>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${(result.session_profile?.pre_purchase_time_ratio || 0) * 100}%` }} />
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', borderTop: '1px solid var(--border)', paddingTop: '1rem' }}>
                {[['REVERSALS', result.session_profile?.reversal_count], ['RETURNS', result.session_profile?.return_count], ['TOUCHES', result.session_profile?.touch_count]].map(([l, v]) => (
                  <div key={l}>
                    <span style={{ fontSize: '0.6rem', color: 'var(--text-muted)' }} className="mono">{l}</span>
                    <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>{v || 0}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Explainability drawer */}
          <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
            <button onClick={() => setExplainDrawerOpen(!explainDrawerOpen)} style={{ width: '100%', background: 'transparent', border: 'none', padding: '1.25rem 1.5rem', cursor: 'pointer', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 600, fontSize: '0.875rem', color: 'var(--text-primary)' }}>
                <FileText size={15} style={{ color: 'var(--text-muted)' }} />
                Technical Explainability Metrics
              </div>
              {explainDrawerOpen ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
            </button>
            {explainDrawerOpen && (
              <div style={{ borderTop: '1px solid var(--border)', padding: '1.5rem', background: 'var(--bg-muted)', display: 'flex', flexDirection: 'column', gap: '1.25rem', fontSize: '0.85rem' }}>
                <div>
                  <strong style={{ display: 'block', marginBottom: '0.375rem', fontSize: '0.825rem' }}>Decision Rule Applied</strong>
                  <p style={{ color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    Rule: <code>{result.explanation?.decision_rule_applied || 'N/A'}</code>.
                    {' '}Hesitation threshold: 0.30. Put ratio: {result.explanation?.put_ratio_check?.put_ratio || 0}.
                  </p>
                </div>
                <div>
                  <strong style={{ display: 'block', marginBottom: '0.375rem', fontSize: '0.825rem' }}>Narrative Explanation</strong>
                  <p style={{ color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    {result.explanation?.narrative || 'No narrative available.'}
                  </p>
                </div>
                <button className="btn btn-outline" style={{ alignSelf: 'flex-start' }} onClick={resetFlow}>
                  Analyze New Video
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
