// mockData.js

export const mockSessionsList = [
  {
    session_id: "demo_accepted",
    timestamp: "2026-07-18T13:42:00Z",
    duration: 89.6,
    shelf: "Shelf Zone A",
    decision: "ACCEPTED",
    confidence: 0.8142,
    journey_shape: "Viewing → Putting → Viewing → Returning → Putting → Viewing"
  },
  {
    session_id: "demo_rejected",
    timestamp: "2026-07-18T13:45:00Z",
    duration: 84.2,
    shelf: "Shelf Zone B",
    decision: "REJECTED",
    confidence: 0.8667,
    journey_shape: "Returning → Viewing"
  },
  {
    session_id: "demo_hesitated",
    timestamp: "2026-07-18T13:48:00Z",
    duration: 137.3,
    shelf: "Shelf Zone A",
    decision: "HESITATED", // Will map to HESITATED THEN ACCEPTED in UI
    confidence: 0.5844,
    journey_shape: "Putting → Returning → Viewing → Touching → Viewing → Putting → Touching → Viewing"
  }
];

export const mockProcessedResults = {
  demo_accepted: {
    analysis_id: "analysis_acc_101",
    session_id: "demo_accepted",
    created_at: "2026-07-18T13:42:00Z",
    completed_at: "2026-07-18T13:42:45Z",
    video: {
      filename: "demo_accepted.mp4",
      duration_seconds: 89.6,
      fps: 15.0,
      frame_count: 1344,
      width: 1920,
      height: 1080
    },
    perception: {
      total_frames_processed: 1344,
      frames_with_person: 1250,
      frames_with_pose: 1210,
      frames_on_shelf: 610,
      detection_coverage_pct: 93.0,
      pose_coverage_pct: 90.0,
      shelf_coverage_pct: 45.4,
      dominant_shelf_id: 1,
      person_track_id: 1
    },
    features: {
      total_frames: 1344,
      max_hand_velocity: 0.1245,
      mean_hand_velocity: 0.0215
    },
    segments: [
      { action: "Viewing", start_frame: 0, end_frame: 149, start_time: 0.0, end_time: 9.9, duration: 9.9, window_count: 9 },
      { action: "Picking & Putting", start_frame: 135, end_frame: 314, start_time: 9.0, end_time: 20.9, duration: 11.9, window_count: 11 },
      { action: "Viewing", start_frame: 300, end_frame: 569, start_time: 20.0, end_time: 37.9, duration: 17.9, window_count: 17 },
      { action: "Picking & Returning", start_frame: 555, end_frame: 719, start_time: 37.0, end_time: 47.9, duration: 10.9, window_count: 10 },
      { action: "Picking & Putting", start_frame: 705, end_frame: 839, start_time: 47.0, end_time: 55.9, duration: 8.9, window_count: 8 },
      { action: "Viewing", start_frame: 825, end_frame: 1274, start_time: 55.0, end_time: 84.9, duration: 29.9, window_count: 30 }
    ],
    journey: {
      ordered_sequence: ["Viewing", "Picking & Putting", "Viewing", "Picking & Returning", "Picking & Putting", "Viewing"],
      total_duration: 89.6,
      action_count: 6
    },
    journey_graph: {
      ordered_sequence: ["Viewing", "Picking & Putting", "Viewing", "Picking & Returning", "Picking & Putting", "Viewing"],
      nodes: [
        { action: "Viewing", total_duration: 57.8, occurrences: 3 },
        { action: "Picking & Putting", total_duration: 20.9, occurrences: 2 },
        { action: "Picking & Returning", total_duration: 10.9, occurrences: 1 }
      ],
      edges: [
        { from: "Viewing", to: "Picking & Putting", count: 1 },
        { from: "Picking & Putting", to: "Viewing", count: 2 },
        { from: "Viewing", to: "Picking & Returning", count: 1 },
        { from: "Picking & Returning", to: "Picking & Putting", count: 1 }
      ]
    },
    session_profile: {
      session_id: "demo_accepted",
      ordered_actions: ["Viewing", "Picking & Putting", "Viewing", "Picking & Returning", "Picking & Putting", "Viewing"],
      action_counts: { "Viewing": 3, "Touching": 0, "Picking & Putting": 2, "Picking & Returning": 1 },
      transition_counts: { "Viewing→Putting": 1, "Putting→Viewing": 2, "Viewing→Returning": 1 },
      total_duration: 89.6,
      action_durations: { "Viewing": 57.8, "Touching": 0.0, "Picking & Putting": 20.9, "Picking & Returning": 10.9 },
      return_count: 1,
      touch_count: 0,
      reversal_count: 0,
      pre_purchase_time_ratio: 0.5246,
      hesitation_score: 0.1858
    },
    decision: {
      session_id: "demo_accepted",
      decision: "ACCEPTED",
      confidence: 0.8142,
      reason: "Customer accepted the item with minimal hesitation (score: 0.19 < threshold: 0.30)."
    },
    explanation: {
      decision_rule_applied: "ACCEPTED_LOW_HESITATION",
      hesitation_score_breakdown: {
        norm_returns: 0.3333,
        norm_touches: 0.0,
        norm_reversals: 0.0,
        pre_purchase_ratio: 0.5246,
        weights: { returns: 0.4, touches: 0.3, reversals: 0.2, pre_purchase: 0.1 }
      },
      put_ratio_check: { put_ratio: 0.657, threshold: 0.20, passed: true },
      has_purchased: true,
      left_empty_handed: false,
      narrative: "The customer demonstrated immediate interest, physically took the product, briefly reconsidered, but finalized the purchase."
    },
    insights: {
      engagement_level: "HIGH",
      behavioral_summary: "Quick purchase path with minor self-correction.",
      flags: ["PURCHASED", "MINIMAL_HESITATION"]
    }
  },

  demo_rejected: {
    analysis_id: "analysis_rej_102",
    session_id: "demo_rejected",
    created_at: "2026-07-18T13:45:00Z",
    completed_at: "2026-07-18T13:45:40Z",
    video: {
      filename: "demo_rejected.mp4",
      duration_seconds: 84.2,
      fps: 15.0,
      frame_count: 1263,
      width: 1920,
      height: 1080
    },
    perception: {
      total_frames_processed: 1263,
      frames_with_person: 1100,
      frames_with_pose: 1050,
      frames_on_shelf: 150,
      detection_coverage_pct: 87.0,
      pose_coverage_pct: 83.1,
      shelf_coverage_pct: 11.9,
      dominant_shelf_id: 2,
      person_track_id: 1
    },
    features: {
      total_frames: 1263,
      max_hand_velocity: 0.0982,
      mean_hand_velocity: 0.0122
    },
    segments: [
      { action: "Picking & Returning", start_frame: 0, end_frame: 104, start_time: 0.0, end_time: 6.9, duration: 6.9, window_count: 6 },
      { action: "Viewing", start_frame: 90, end_frame: 1262, start_time: 6.0, end_time: 84.2, duration: 78.2, window_count: 75 }
    ],
    journey: {
      ordered_sequence: ["Picking & Returning", "Viewing"],
      total_duration: 84.2,
      action_count: 2
    },
    journey_graph: {
      ordered_sequence: ["Picking & Returning", "Viewing"],
      nodes: [
        { action: "Viewing", total_duration: 78.2, occurrences: 1 },
        { action: "Picking & Returning", total_duration: 6.9, occurrences: 1 }
      ],
      edges: [
        { from: "Picking & Returning", to: "Viewing", count: 1 }
      ]
    },
    session_profile: {
      session_id: "demo_rejected",
      ordered_actions: ["Picking & Returning", "Viewing"],
      action_counts: { "Viewing": 1, "Touching": 0, "Picking & Putting": 0, "Picking & Returning": 1 },
      transition_counts: { "Returning→Viewing": 1 },
      total_duration: 84.2,
      action_durations: { "Viewing": 78.2, "Touching": 0.0, "Picking & Putting": 0.0, "Picking & Returning": 6.9 },
      return_count: 1,
      touch_count: 0,
      reversal_count: 0,
      pre_purchase_time_ratio: 0.0,
      hesitation_score: 0.1333
    },
    decision: {
      session_id: "demo_rejected",
      decision: "REJECTED",
      confidence: 0.8667,
      reason: "Customer returned the item to the shelf before leaving."
    },
    explanation: {
      decision_rule_applied: "REJECTED_NO_PUT",
      hesitation_score_breakdown: {
        norm_returns: 0.3333,
        norm_touches: 0.0,
        norm_reversals: 0.0,
        pre_purchase_ratio: 0.0,
        weights: { returns: 0.4, touches: 0.3, reversals: 0.2, pre_purchase: 0.1 }
      },
      put_ratio_check: { put_ratio: 0.0, threshold: 0.20, passed: false },
      has_purchased: false,
      left_empty_handed: true,
      narrative: "The customer interacted with a product, evaluated it briefly, then returned it back to the shelf and walked away."
    },
    insights: {
      engagement_level: "LOW",
      behavioral_summary: "Physical interaction leading to explicit rejection.",
      flags: ["REJECTED", "PHYSICAL_DROP"]
    }
  },

  demo_hesitated: {
    analysis_id: "analysis_hes_103",
    session_id: "demo_hesitated",
    created_at: "2026-07-18T13:48:00Z",
    completed_at: "2026-07-18T13:49:05Z",
    video: {
      filename: "demo_hesitated.mp4",
      duration_seconds: 137.3,
      fps: 15.0,
      frame_count: 2060,
      width: 1920,
      height: 1080
    },
    perception: {
      total_frames_processed: 2060,
      frames_with_person: 1950,
      frames_with_pose: 1900,
      frames_on_shelf: 950,
      detection_coverage_pct: 94.6,
      pose_coverage_pct: 92.2,
      shelf_coverage_pct: 46.1,
      dominant_shelf_id: 1,
      person_track_id: 1
    },
    features: {
      total_frames: 2060,
      max_hand_velocity: 0.1421,
      mean_hand_velocity: 0.0342
    },
    segments: [
      { action: "Picking & Putting", start_frame: 0, end_frame: 282, start_time: 0.0, end_time: 18.8, duration: 18.8, window_count: 18 },
      { action: "Picking & Returning", start_frame: 270, end_frame: 1154, start_time: 18.0, end_time: 76.9, duration: 58.9, window_count: 55 },
      { action: "Viewing", start_frame: 1140, end_frame: 1289, start_time: 76.0, end_time: 85.9, duration: 9.9, window_count: 9 },
      { action: "Touching", start_frame: 1275, end_frame: 1529, start_time: 85.0, end_time: 101.9, duration: 16.9, window_count: 16 },
      { action: "Viewing", start_frame: 1515, end_frame: 1634, start_time: 101.0, end_time: 108.9, duration: 7.9, window_count: 7 },
      { action: "Picking & Putting", start_frame: 1620, end_frame: 1804, start_time: 108.0, end_time: 120.3, duration: 12.3, window_count: 12 },
      { action: "Touching", start_frame: 1785, end_frame: 1949, start_time: 119.0, end_time: 129.9, duration: 10.9, window_count: 10 },
      { action: "Viewing", start_frame: 1935, end_frame: 2059, start_time: 129.0, end_time: 137.3, duration: 8.3, window_count: 8 }
    ],
    journey: {
      ordered_sequence: ["Picking & Putting", "Picking & Returning", "Viewing", "Touching", "Viewing", "Picking & Putting", "Touching", "Viewing"],
      total_duration: 137.3,
      action_count: 8
    },
    journey_graph: {
      ordered_sequence: ["Picking & Putting", "Picking & Returning", "Viewing", "Touching", "Viewing", "Picking & Putting", "Touching", "Viewing"],
      nodes: [
        { action: "Viewing", total_duration: 26.1, occurrences: 3 },
        { action: "Touching", total_duration: 27.8, occurrences: 2 },
        { action: "Picking & Putting", total_duration: 31.1, occurrences: 2 },
        { action: "Picking & Returning", total_duration: 58.9, occurrences: 1 }
      ],
      edges: [
        { from: "Picking & Putting", to: "Picking & Returning", count: 1 },
        { from: "Picking & Returning", to: "Viewing", count: 1 },
        { from: "Viewing", to: "Touching", count: 1 },
        { from: "Touching", to: "Viewing", count: 2 },
        { from: "Viewing", to: "Picking & Putting", count: 1 },
        { from: "Picking & Putting", to: "Touching", count: 1 }
      ]
    },
    session_profile: {
      session_id: "demo_hesitated",
      ordered_actions: ["Picking & Putting", "Picking & Returning", "Viewing", "Touching", "Viewing", "Picking & Putting", "Touching", "Viewing"],
      action_counts: { "Viewing": 3, "Touching": 2, "Picking & Putting": 2, "Picking & Returning": 1 },
      transition_counts: { "Putting→Returning": 1, "Returning→Viewing": 1, "Viewing→Touching": 1, "Touching→Viewing": 2, "Viewing→Putting": 1, "Putting→Touching": 1 },
      total_duration: 137.3,
      action_durations: { "Viewing": 26.1, "Touching": 27.8, "Picking & Putting": 31.1, "Picking & Returning": 58.9 },
      return_count: 1,
      touch_count: 2,
      reversal_count: 1,
      pre_purchase_time_ratio: 0.8228,
      hesitation_score: 0.4156
    },
    decision: {
      session_id: "demo_hesitated",
      decision: "HESITATED", // Displayed as HESITATED THEN ACCEPTED
      confidence: 0.5844,
      reason: "Customer accepted the item but exhibited hesitation (score: 0.42 >= threshold: 0.30)."
    },
    explanation: {
      decision_rule_applied: "HESITATED_HIGH_SCORE",
      hesitation_score_breakdown: {
        norm_returns: 0.3333,
        norm_touches: 0.3333,
        norm_reversals: 0.5,
        pre_purchase_ratio: 0.8228,
        weights: { returns: 0.4, touches: 0.3, reversals: 0.2, pre_purchase: 0.1 }
      },
      put_ratio_check: { put_ratio: 0.345, threshold: 0.20, passed: true },
      has_purchased: true,
      left_empty_handed: false,
      narrative: "Multiple touchpoints, putting followed by immediate return, and long dwell times indicate extreme hesitation prior to final acceptance."
    },
    insights: {
      engagement_level: "HIGH",
      behavioral_summary: "High friction path but converted in the end.",
      flags: ["HESITATED", "CONVERTED_WITH_FRICTION"]
    }
  }
};

export const mockAggregateAnalytics = {
  analytics: {
    total_sessions: 34,
    total_accepted: 18,
    total_rejected: 10,
    total_hesitated: 6,
    acceptance_rate: 0.529,
    rejection_rate: 0.294,
    hesitation_rate: 0.176,
    avg_session_duration: 86.4,
    avg_hesitation_score: 0.245,
    action_distribution: {
      "Viewing": 55,
      "Touching": 15,
      "Picking & Putting": 18,
      "Picking & Returning": 12
    },
    behavioral_flow: [
      { from: "Viewing", to: "Touching", count: 20 },
      { from: "Viewing", to: "Exit", count: 6 },
      { from: "Touching", to: "Picking & Putting", count: 12 },
      { from: "Touching", to: "Picking & Returning", count: 8 },
      { from: "Picking & Returning", to: "Exit (Rejected)", count: 6 },
      { from: "Picking & Returning", to: "Touching", count: 2 },
      { from: "Picking & Putting", to: "Exit (Accepted)", count: 18 }
    ]
  },
  shelf_intelligence: [
    { shelf_id: 1, shelf_label: "Row 1 (A1-A3)", total_views: 18, total_touches: 12, total_accepted: 10, total_rejected: 5, total_hesitated: 3, friction_flag: false },
    { shelf_id: 2, shelf_label: "Row 2 (B1-B3)", total_views: 22, total_touches: 19, total_accepted: 6, total_rejected: 11, total_hesitated: 5, friction_flag: true },
    { shelf_id: 3, shelf_label: "Row 3 (C1-C3)", total_views: 10, total_touches: 4, total_accepted: 2, total_rejected: 1, total_hesitated: 1, friction_flag: false }
  ]
};

// Logs simulator
export const getSimulatedLogs = (stageIndex) => {
  const allLogs = [
    { timestamp: "00:00:01", level: "INFO", stage_id: "VIDEO_INGESTION", message: "Video source accepted by input handler." },
    { timestamp: "00:00:02", level: "INFO", stage_id: "VIDEO_INGESTION", message: "Resolution identified: 1920x1080 | Format: mp4" },
    { timestamp: "00:00:03", level: "INFO", stage_id: "FRAME_PROCESSING", message: "Decompressing video stream... 15.0 FPS target detected." },
    { timestamp: "00:00:05", level: "INFO", stage_id: "PERSON_DETECTION", message: "YOLOv11n engine loaded. Initializing spatial anchors." },
    { timestamp: "00:00:08", level: "INFO", stage_id: "PERSON_DETECTION", message: "Customer bbox locked in camera viewport." },
    { timestamp: "00:00:10", level: "INFO", stage_id: "CUSTOMER_TRACKING", message: "ByteTrack instance spawned. Track ID #1 established." },
    { timestamp: "00:00:13", level: "INFO", stage_id: "POSE_ESTIMATION", message: "MediaPipe pose tracker activated. 8 landmark pipelines opened." },
    { timestamp: "00:00:15", level: "INFO", stage_id: "POSE_ESTIMATION", message: "Extracting wrist coordinates... tracking confidence 0.94." },
    { timestamp: "00:00:18", level: "INFO", stage_id: "SHELF_MAPPING", message: "Loading camera.yaml shelf spatial maps." },
    { timestamp: "00:00:20", level: "INFO", stage_id: "SHELF_MAPPING", message: "Intersection computed: hand entering active Zone ROI." },
    { timestamp: "00:00:22", level: "INFO", stage_id: "FEATURE_EXTRACTION", message: "Running feature mapping: velocity, acceleration and coordinates." },
    { timestamp: "00:00:24", level: "INFO", stage_id: "FEATURE_EXTRACTION", message: "Frame-level feature sequence constructed. Shape: (T, 11)." },
    { timestamp: "00:00:27", level: "INFO", stage_id: "TEMPORAL_INFERENCE", message: "SVM sliding-window classifier active. Windows: 2s length." },
    { timestamp: "00:00:29", level: "INFO", stage_id: "TEMPORAL_INFERENCE", message: "Raw window class distribution computed." },
    { timestamp: "00:00:32", level: "INFO", stage_id: "TEMPORAL_STABILIZATION", message: "Smoothing window predictions via soft-voting." },
    { timestamp: "00:00:34", level: "INFO", stage_id: "TEMPORAL_STABILIZATION", message: "Stability constraints applied. Fluctuations filtered." },
    { timestamp: "00:00:36", level: "INFO", stage_id: "JOURNEY_CONSTRUCTION", message: "Continuous interaction segments consolidated." },
    { timestamp: "00:00:38", level: "INFO", stage_id: "JOURNEY_CONSTRUCTION", message: "Directed journey transition graph built successfully." },
    { timestamp: "00:00:40", level: "INFO", stage_id: "DECISION_REASONING", message: "Session profile accumulated. Calculating hesitation score..." },
    { timestamp: "00:00:42", level: "INFO", stage_id: "DECISION_REASONING", message: "Running decision logic rules..." },
    { timestamp: "00:00:43", level: "INFO", stage_id: "INSIGHT_GENERATION", message: "Decision engine report emitted. Process complete." }
  ];
  
  // Return logs up to the current stage index
  const stageLimitMap = {
    0: 2, // VIDEO_INGESTION
    1: 3, // FRAME_PROCESSING
    2: 5, // PERSON_DETECTION
    3: 6, // CUSTOMER_TRACKING
    4: 8, // POSE_ESTIMATION
    5: 10, // SHELF_MAPPING
    6: 12, // FEATURE_EXTRACTION
    7: 14, // TEMPORAL_INFERENCE
    8: 16, // TEMPORAL_STABILIZATION
    9: 18, // JOURNEY_CONSTRUCTION
    10: 20, // DECISION_REASONING
    11: 21  // INSIGHT_GENERATION
  };

  const limit = stageLimitMap[stageIndex] || allLogs.length;
  return allLogs.slice(0, limit);
};
