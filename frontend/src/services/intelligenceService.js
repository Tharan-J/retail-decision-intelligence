// intelligenceService.js
import * as mock from './mockData';

// Toggle mock mode. When true, all APIs bypass backend and simulate output locally.
const MOCK_MODE = false;
const API_BASE = '/api';

export const isMockMode = () => MOCK_MODE;

export const intelligenceService = {
  // === LIVE PROCESSING ===
  async analyzeVideo(file) {
    if (MOCK_MODE) {
      // Simulate short delay and return a random session ID based on file name or a default
      await new Promise(resolve => setTimeout(resolve, 600));
      let session_id = "demo_accepted";
      if (file.name.includes("rejected")) {
        session_id = "demo_rejected";
      } else if (file.name.includes("hesitated") || file.name.includes("reconsider")) {
        session_id = "demo_hesitated";
      }
      return { analysis_id: `mock_analysis_${Date.now()}`, session_id };
    }

    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Video upload failed');
    return res.json(); // { analysis_id, session_id }
  },

  async getAnalysisStatus(analysisId, stageIndex = 0) {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 100));
      const stages = [
        { stage_id: "VIDEO_INGESTION", label: "Video Ingestion", status: "WAITING" },
        { stage_id: "FRAME_PROCESSING", label: "Frame Processing", status: "WAITING" },
        { stage_id: "PERSON_DETECTION", label: "Person Detection", status: "WAITING" },
        { stage_id: "CUSTOMER_TRACKING", label: "Customer Tracking", status: "WAITING" },
        { stage_id: "POSE_ESTIMATION", label: "Pose Estimation", status: "WAITING" },
        { stage_id: "SHELF_MAPPING", label: "Shelf Mapping", status: "WAITING" },
        { stage_id: "FEATURE_EXTRACTION", label: "Feature Extraction", status: "WAITING" },
        { stage_id: "TEMPORAL_INFERENCE", label: "Temporal Inference", status: "WAITING" },
        { stage_id: "TEMPORAL_STABILIZATION", label: "Temporal Stabilization", status: "WAITING" },
        { stage_id: "JOURNEY_CONSTRUCTION", label: "Journey Construction", status: "WAITING" },
        { stage_id: "DECISION_REASONING", label: "Decision Reasoning", status: "WAITING" },
        { stage_id: "INSIGHT_GENERATION", label: "Insight Generation", status: "WAITING" }
      ];

      // Update stage statuses up to stageIndex
      for (let i = 0; i < stages.length; i++) {
        if (i < stageIndex) {
          stages[i].status = "COMPLETE";
        } else if (i === stageIndex) {
          stages[i].status = "RUNNING";
        } else {
          stages[i].status = "WAITING";
        }
      }

      const progress_percent = Math.round(((stageIndex) / stages.length) * 100);
      const isComplete = stageIndex >= stages.length;

      return {
        analysis_id: analysisId,
        status: isComplete ? "COMPLETE" : "RUNNING",
        progress_percent: isComplete ? 100 : progress_percent,
        current_stage_id: isComplete ? "INSIGHT_GENERATION" : stages[stageIndex].stage_id,
        current_stage_label: isComplete ? "Complete" : stages[stageIndex].label,
        error_message: null,
        stages: stages.map(s => {
          if (isComplete) s.status = "COMPLETE";
          return s;
        }),
        logs: mock.getSimulatedLogs(isComplete ? stages.length - 1 : stageIndex)
      };
    }

    const res = await fetch(`${API_BASE}/status/${analysisId}`);
    if (!res.ok) throw new Error('Failed to fetch status');
    return res.json();
  },

  // === FINAL RESULT ===
  async getAnalysisResult(analysisId, sessionId = "demo_accepted") {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 300));
      // Fallback to demo_accepted if sessionId isn't matches keys
      const data = mock.mockProcessedResults[sessionId] || mock.mockProcessedResults["demo_accepted"];
      return { ...data, analysis_id: analysisId };
    }

    const res = await fetch(`${API_BASE}/result/${analysisId}`);
    if (!res.ok) throw new Error('Failed to fetch analysis result');
    return res.json();
  },

  // === SESSION MANAGEMENT ===
  async getSessions() {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 300));
      return mock.mockSessionsList;
    }

    const res = await fetch(`${API_BASE}/sessions`);
    if (!res.ok) throw new Error('Failed to fetch sessions list');
    return res.json();
  },

  async getSession(sessionId) {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 200));
      return mock.mockProcessedResults[sessionId] || mock.mockProcessedResults["demo_accepted"];
    }

    const res = await fetch(`${API_BASE}/session/${sessionId}`);
    if (!res.ok) throw new Error('Failed to fetch session detail');
    return res.json();
  },

  // === STORE INTELLIGENCE ===
  async getRetailIntelligence() {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 400));
      return mock.mockAggregateAnalytics;
    }

    const res = await fetch(`${API_BASE}/analytics`);
    if (!res.ok) throw new Error('Failed to fetch retail intelligence');
    return res.json();
  },

  // === EXPORT ===
  async downloadReport(analysisId) {
    if (MOCK_MODE) {
      await new Promise(resolve => setTimeout(resolve, 500));
      return {
        url: "#",
        filename: `black_report_${analysisId}.pdf`,
        message: "PDF download generated on client side (simulation)."
      };
    }

    const res = await fetch(`${API_BASE}/report/${analysisId}`);
    if (!res.ok) throw new Error('Failed to download report');
    return res.blob();
  }
};
