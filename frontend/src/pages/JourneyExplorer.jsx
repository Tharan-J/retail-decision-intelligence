// JourneyExplorer.jsx
import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { intelligenceService } from '../services/intelligenceService';
import { ArrowLeft, Clock, ShoppingCart, HelpCircle, Download } from 'lucide-react';

export default function JourneyExplorer() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [sessions, setSessions] = useState([]);
  const [selectedSessionId, setSelectedSessionId] = useState(null);
  const [sessionDetail, setSessionDetail] = useState(null);
  const [loadingList, setLoadingList] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);

  const urlSessionId = searchParams.get('id');

  useEffect(() => {
    async function loadSessions() {
      try {
        const data = await intelligenceService.getSessions();
        setSessions(data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoadingList(false);
      }
    }
    loadSessions();
  }, []);

  useEffect(() => {
    if (urlSessionId) {
      setSelectedSessionId(urlSessionId);
    }
  }, [urlSessionId]);

  useEffect(() => {
    if (selectedSessionId) {
      async function loadDetail() {
        setLoadingDetail(true);
        try {
          const detail = await intelligenceService.getSession(selectedSessionId);
          setSessionDetail(detail);
        } catch (err) {
          console.error(err);
        } finally {
          setLoadingDetail(false);
        }
      }
      loadDetail();
    } else {
      setSessionDetail(null);
    }
  }, [selectedSessionId]);

  const selectSession = (id) => {
    setSelectedSessionId(id);
    setSearchParams({ id });
  };

  const clearSelection = () => {
    setSelectedSessionId(null);
    setSessionDetail(null);
    setSearchParams({});
  };

  const getActionColor = (action) => {
    switch (action) {
      case "Viewing": return "var(--action-viewing)";
      case "Touching": return "var(--action-touching)";
      case "Picking & Putting": return "var(--action-putting)";
      case "Picking & Returning": return "var(--action-returning)";
      default: return "var(--text-muted)";
    }
  };

  return (
    <div className="page container fade-up" style={{ paddingBottom: '4rem' }}>
      {!selectedSessionId ? (
        // LIST VIEW
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <div style={{ borderBottom: '1px solid var(--border)', paddingBottom: '1.5rem' }}>
            <span className="mono label-sm">Audit Log</span>
            <h2 style={{ fontSize: '1.8rem', fontWeight: 600, marginTop: '0.25rem' }}>Session History</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
              Inspect and audit historical customer shelf journeys detected in-store.
            </p>
          </div>

          {loadingList ? (
            <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
              <div className="spinner"></div>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {sessions.length > 0 ? (
                sessions.map((sess) => (
                  <button
                    key={sess.session_id}
                    className="btn btn-outline"
                    style={{
                      width: '100%',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'stretch',
                      padding: '1.25rem',
                      textAlign: 'left',
                      height: 'auto',
                      gap: '0.75rem',
                      borderRadius: '8px'
                    }}
                    onClick={() => selectSession(sess.session_id)}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%' }}>
                      <span className="mono" style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
                        {(sess.session_id || "").toUpperCase()}
                      </span>
                      <span className={`badge ${
                        sess.decision === "ACCEPTED" ? "badge-accepted" : 
                        sess.decision === "REJECTED" ? "badge-rejected" : 
                        "badge-hesitated"
                      }`}>
                        {sess.decision === "HESITATED" ? "HESITATED THEN ACCEPTED" : (sess.decision || "UNKNOWN")}
                      </span>
                    </div>

                    <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                      Path: {sess.journey_shape || "None"}
                    </div>

                    <div style={{ display: 'flex', gap: '2rem', fontSize: '0.75rem', color: 'var(--text-muted)' }} className="mono">
                      <span>DURATION: {sess.duration || 0}s</span>
                      <span>SHELF: {sess.shelf || "Unknown"}</span>
                      <span>CONFIDENCE: {Math.round((sess.confidence || 0) * 100)}%</span>
                    </div>
                  </button>
                ))
              ) : (
                <div className="card" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>
                  <HelpCircle size={32} style={{ marginBottom: '1rem', color: 'var(--border-strong)' }} />
                  <p style={{ fontSize: '0.85rem' }}>No session records were found on disk. Run a video analysis to create session data.</p>
                </div>
              )}
            </div>
          )}
        </div>
      ) : (
        // DETAILS VIEW
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <button className="btn btn-outline" style={{ alignSelf: 'flex-start' }} onClick={clearSelection}>
            <ArrowLeft size={14} style={{ marginRight: '0.25rem' }} /> Back to History
          </button>

          {loadingDetail || !sessionDetail ? (
            <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem' }}>
              <div className="spinner"></div>
            </div>
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', gap: '2rem' }} className="grid-stack">
              {/* Left Details Card */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span className="mono label-sm">Session profile</span>
                    <a 
                      href={`/api/report/${sessionDetail.session_id}`} 
                      download
                      className="btn btn-outline"
                      style={{ padding: '0.375rem 0.75rem', fontSize: '0.8rem', gap: '0.25rem' }}
                    >
                      <Download size={14} /> Report
                    </a>
                  </div>

                  <h3 style={{ fontSize: '1.5rem', fontWeight: 700 }}>{(sessionDetail.session_id || "").toUpperCase()}</h3>
                  
                  <div>
                    <span className={`badge ${
                      sessionDetail.decision?.decision === "ACCEPTED" ? "badge-accepted" : 
                      sessionDetail.decision?.decision === "REJECTED" ? "badge-rejected" : 
                      "badge-hesitated"
                    }`}>
                      {sessionDetail.decision?.decision === "HESITATED" ? "HESITATED THEN ACCEPTED" : (sessionDetail.decision?.decision || "UNKNOWN")}
                    </span>
                  </div>

                  <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                    {sessionDetail.decision?.reason || "No outcome reason narrative was returned."}
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', borderTop: '1px solid var(--border)', paddingTop: '1.25rem' }}>
                    <div>
                      <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="mono">HESITATION</span>
                      <div style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--accent)' }}>{sessionDetail.session_profile?.hesitation_score || 0.0}</div>
                    </div>
                    <div>
                      <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="mono">PRE-PURCHASE</span>
                      <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{Math.round((sessionDetail.session_profile?.pre_purchase_time_ratio || 0.0) * 100)}%</div>
                    </div>
                    <div>
                      <span style={{ fontSize: '0.65rem', color: 'var(--text-muted)' }} className="mono">REVERSALS</span>
                      <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{sessionDetail.session_profile?.reversal_count || 0}</div>
                    </div>
                  </div>
                </div>

                <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                  <div>
                    <span className="mono label-sm">Dwell Breakdown</span>
                    <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Dwell Time per Action</h4>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    {Object.entries(sessionDetail.session_profile?.action_durations || {}).map(([act, dur]) => (
                      <div key={act} style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                          <span style={{ color: 'var(--text-primary)' }}>{act}</span>
                          <strong>{dur}s</strong>
                        </div>
                        <div className="progress-bar">
                          <div 
                            className="progress-fill" 
                            style={{ 
                              width: `${(dur / (sessionDetail.session_profile?.total_duration || 1)) * 100}%`,
                              backgroundColor: getActionColor(act)
                            }}
                          ></div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Right Graph/Timeline Card */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                  <div>
                    <span className="mono label-sm">Observed sequence</span>
                    <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Behavior Timeline</h4>
                  </div>

                  <div style={{ height: '32px', background: 'var(--bg-muted)', border: '1px solid var(--border)', borderRadius: '6px', width: '100%', display: 'flex', overflow: 'hidden' }}>
                    {(sessionDetail.segments || []).length > 0 ? (
                      (sessionDetail.segments || []).map((seg, idx) => {
                        const widthPct = (seg.duration / (sessionDetail.video?.duration_seconds || 1)) * 100;
                        return (
                          <div
                            key={idx}
                            style={{ 
                              width: `${widthPct}%`, 
                              backgroundColor: getActionColor(seg.action),
                              opacity: 0.85,
                              borderRight: '1px solid rgba(255,255,255,0.25)',
                              height: '100%'
                            }}
                            title={`${seg.action}: ${seg.duration}s`}
                          ></div>
                        );
                      })
                    ) : (
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', width: '100%', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                        No segments recorded.
                      </div>
                    )}
                  </div>
                </div>

                <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '340px' }}>
                  <div>
                    <span className="mono label-sm">State map</span>
                    <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Journey Graph</h4>
                  </div>

                  <div style={{ flex: 1, border: '1px solid var(--border)', background: 'var(--bg-muted)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1rem' }}>
                    <svg viewBox="0 0 500 320" style={{ width: '100%', height: '100%', maxHeight: '250px' }}>
                      <defs>
                        <marker id="arrow-detail-work" viewBox="0 0 10 10" refX="24" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                          <path d="M 0 2 L 10 5 L 0 8 z" fill="var(--text-muted)" />
                        </marker>
                      </defs>

                      {(sessionDetail.journey_graph?.edges || []).map((edge, idx) => {
                        const pos = {
                          "Viewing": { x: 90, y: 160 },
                          "Touching": { x: 250, y: 80 },
                          "Picking & Putting": { x: 410, y: 160 },
                          "Picking & Returning": { x: 250, y: 240 }
                        };
                        const fromNode = pos[edge.from] || { x: 250, y: 160 };
                        const toNode = pos[edge.to] || { x: 250, y: 160 };
                        
                        return (
                          <g key={idx}>
                            <line 
                              x1={fromNode.x} 
                              y1={fromNode.y} 
                              x2={toNode.x} 
                              y2={toNode.y} 
                              stroke="var(--border-strong)" 
                              strokeWidth="1.5" 
                              markerEnd="url(#arrow-detail-work)"
                              strokeDasharray="4 2"
                            />
                            <text 
                              x={(fromNode.x + toNode.x) / 2} 
                              y={(fromNode.y + toNode.y) / 2 - 6} 
                              fill="var(--accent)" 
                              fontSize="9" 
                              fontFamily="var(--font-mono)"
                              textAnchor="middle"
                              fontWeight="700"
                            >
                              {edge.count}x
                            </text>
                          </g>
                        );
                      })}

                      {["Viewing", "Touching", "Picking & Putting", "Picking & Returning"].map((nodeName, idx) => {
                        const pos = {
                          "Viewing": { x: 90, y: 160 },
                          "Touching": { x: 250, y: 80 },
                          "Picking & Putting": { x: 410, y: 160 },
                          "Picking & Returning": { x: 250, y: 240 }
                        };
                        const nodePos = pos[nodeName];
                        const nodeData = (sessionDetail.journey_graph?.nodes || []).find(n => n.action === nodeName) || { occurrences: 0, total_duration: 0 };
                        if (nodeData.occurrences === 0 && nodeName === "Touching") return null;

                        return (
                          <g key={idx} transform={`translate(${nodePos.x}, ${nodePos.y})`}>
                            <circle r="22" fill="var(--bg-card)" stroke={getActionColor(nodeName)} strokeWidth="2.5" />
                            <text dy="4" textAnchor="middle" fill="var(--text-primary)" fontSize="9" fontWeight="700">
                              {nodeName.split(" ").pop()}
                            </text>
                            <text dy="32" textAnchor="middle" fill="var(--text-secondary)" fontSize="8" fontFamily="var(--font-mono)">
                              {nodeData.total_duration}s ({nodeData.occurrences}x)
                            </text>
                          </g>
                        );
                      })}
                    </svg>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      <style>{`
        @media (max-width: 768px) {
          .grid-stack {
            grid-template-columns: 1fr !important;
          }
        }
      `}</style>
    </div>
  );
}
