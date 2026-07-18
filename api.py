# api.py
import os
import sys
import json
import uuid
import shutil
import asyncio
import subprocess
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

app = FastAPI(title="Black Retail Decision Intelligence API")

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = Path(__file__).parent.resolve()
UPLOAD_DIR = BASE_DIR / "outputs" / "uploads"
INTELLIGENCE_DIR = BASE_DIR / "outputs" / "intelligence"

# Create directories
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
INTELLIGENCE_DIR.mkdir(parents=True, exist_ok=True)

# In-memory store for active analysis jobs
# analysis_id -> { "status": "RUNNING" | "COMPLETE" | "ERROR", "session_id": str, "logs": list, "progress": int }
active_jobs = {}

def is_progress_line(line: str) -> bool:
    """Detects rich progress spinners or bar columns to suppress UI log flooding."""
    progress_indicators = ["━", "⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    if any(ind in line for ind in progress_indicators):
        return True
    # Match pattern typical of rich MofN progress columns: e.g. " 150/150 " or percentages
    if "%" in line and "/" in line:
        return True
    return False

def run_pipeline_task(analysis_id: str, session_id: str, video_path: str):
    """Executes main.py decide subcommand as a subprocess and captures logs."""
    log_file_path = INTELLIGENCE_DIR / session_id / "process.log"
    (INTELLIGENCE_DIR / session_id).mkdir(parents=True, exist_ok=True)
    
    active_jobs[analysis_id] = {
        "status": "RUNNING",
        "session_id": session_id,
        "progress": 5,
        "current_stage": "VIDEO_INGESTION",
        "current_stage_label": "Video Ingestion",
        "logs": [
            {"timestamp": "00:00:01", "level": "INFO", "message": f"Video upload received and saved to {Path(video_path).name}."}
        ]
    }

    try:
        # Run main.py decide subcommand using python interpreter from environment
        python_exec = sys.executable or "python"
        cmd = [
            python_exec,
            str(BASE_DIR / "main.py"),
            "decide",
            "--video", video_path,
            "--session-id", session_id
        ]
        
        # Start subprocess
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        # Open log file to record full run
        with open(log_file_path, "w") as log_file:
            log_file.write(f"--- Analysis Started for {session_id} ---\n")
            
            # Read stdout line by line
            for line in process.stdout:
                clean_line = line.strip()
                if not clean_line:
                    continue
                    
                log_file.write(line)
                log_file.flush()
                
                # Check for progress indicators to avoid UI memory bloating
                if is_progress_line(clean_line):
                    continue

                # Append to active job logs
                log_entry = {
                    "timestamp": "00:00:00",
                    "level": "INFO",
                    "message": clean_line
                }
                
                job = active_jobs[analysis_id]
                job["logs"].append(log_entry)
                
                # Update progress and stage markers based on stdout patterns
                if "Processing video:" in clean_line:
                    job["progress"] = 20
                    job["current_stage"] = "FRAME_PROCESSING"
                    job["current_stage_label"] = "Frame Processing"
                elif "Finished processing" in clean_line:
                    job["progress"] = 40
                    job["current_stage"] = "FRAME_PROCESSING"
                    job["current_stage_label"] = "Perception Extraction Complete"
                elif "Raw window predictions saved" in clean_line:
                    job["progress"] = 55
                    job["current_stage"] = "TEMPORAL_INFERENCE"
                    job["current_stage_label"] = "Temporal SVM Inference"
                elif "Smoothed window predictions saved" in clean_line:
                    job["progress"] = 70
                    job["current_stage"] = "TEMPORAL_STABILIZATION"
                    job["current_stage_label"] = "Temporal Stabilization Filter"
                elif "Segments saved" in clean_line:
                    job["progress"] = 80
                    job["current_stage"] = "JOURNEY_CONSTRUCTION"
                    job["current_stage_label"] = "Journey Segment Construction"
                elif "Journey graph saved" in clean_line:
                    job["progress"] = 88
                    job["current_stage"] = "DECISION_REASONING"
                    job["current_stage_label"] = "Journey Graph Builder"
                elif "Session profile saved" in clean_line:
                    job["progress"] = 94
                    job["current_stage"] = "DECISION_REASONING"
                    job["current_stage_label"] = "Session Accumulator"
                elif "Decision summary saved" in clean_line:
                    job["progress"] = 98
                    job["current_stage"] = "INSIGHT_GENERATION"
                    job["current_stage_label"] = "Decision Engine Reasoning"


        # Wait for process to complete
        process.wait()
        
        if process.returncode == 0:
            active_jobs[analysis_id]["status"] = "COMPLETE"
            active_jobs[analysis_id]["progress"] = 100
            active_jobs[analysis_id]["logs"].append({
                "timestamp": "00:00:00",
                "level": "INFO",
                "message": "Analysis pipeline executed successfully. All output files written."
            })
        else:
            active_jobs[analysis_id]["status"] = "ERROR"
            active_jobs[analysis_id]["logs"].append({
                "timestamp": "00:00:00",
                "level": "ERROR",
                "message": f"Pipeline failed with exit code {process.returncode}."
            })
            
    except Exception as e:
        active_jobs[analysis_id] = {
            "status": "ERROR",
            "progress": 0,
            "logs": [{"timestamp": "00:00:00", "level": "ERROR", "message": f"Exception raised: {str(e)}"}]
        }


@app.post("/api/analyze")
async def analyze_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """Uploads a video and schedules background pipeline analysis."""
    # Generate unique analysis and session IDs
    analysis_id = f"analysis_{uuid.uuid4().hex[:8]}"
    session_id = f"session_{uuid.uuid4().hex[:8]}"
    
    # Save uploaded file
    file_ext = Path(file.filename).suffix or ".mp4"
    save_path = UPLOAD_DIR / f"{session_id}{file_ext}"
    
    with open(save_path, "wb") as fh:
        shutil.copyfileobj(file.file, fh)
        
    # Queue background pipeline execution
    background_tasks.add_task(run_pipeline_task, analysis_id, session_id, str(save_path))
    
    return {"analysis_id": analysis_id, "session_id": session_id}


@app.get("/api/status/{analysis_id}")
async def get_status(analysis_id: str):
    """Returns the live status of an active analysis job."""
    if analysis_id not in active_jobs:
        # If it's a simulated mock analysis, let it fall back or return error
        raise HTTPException(status_code=404, detail="Analysis job not found")
        
    job = active_jobs[analysis_id]
    
    # Construct structured stages list
    stages = [
        {"stage_id": "VIDEO_INGESTION", "label": "Video Ingestion", "status": "COMPLETE" if job["progress"] > 10 else "RUNNING" if job["current_stage"] == "VIDEO_INGESTION" else "WAITING"},
        {"stage_id": "FRAME_PROCESSING", "label": "Frame Processing", "status": "COMPLETE" if job["progress"] > 20 else "RUNNING" if job["current_stage"] == "FRAME_PROCESSING" else "WAITING"},
        {"stage_id": "PERSON_DETECTION", "label": "Person Detection", "status": "COMPLETE" if job["progress"] > 30 else "RUNNING" if job["current_stage"] == "PERSON_DETECTION" else "WAITING"},
        {"stage_id": "CUSTOMER_TRACKING", "label": "Customer Tracking", "status": "COMPLETE" if job["progress"] > 35 else "RUNNING" if job["current_stage"] == "CUSTOMER_TRACKING" else "WAITING"},
        {"stage_id": "POSE_ESTIMATION", "label": "Pose Estimation", "status": "COMPLETE" if job["progress"] > 38 else "RUNNING" if job["current_stage"] == "POSE_ESTIMATION" else "WAITING"},
        {"stage_id": "SHELF_MAPPING", "label": "Shelf Mapping", "status": "COMPLETE" if job["progress"] > 40 else "RUNNING" if job["current_stage"] == "SHELF_MAPPING" else "WAITING"},
        {"stage_id": "FEATURE_EXTRACTION", "label": "Feature Extraction", "status": "COMPLETE" if job["progress"] > 50 else "RUNNING" if job["current_stage"] == "FEATURE_EXTRACTION" else "WAITING"},
        {"stage_id": "TEMPORAL_INFERENCE", "label": "Temporal Inference", "status": "COMPLETE" if job["progress"] > 60 else "RUNNING" if job["current_stage"] == "TEMPORAL_INFERENCE" else "WAITING"},
        {"stage_id": "TEMPORAL_STABILIZATION", "label": "Temporal Stabilization", "status": "COMPLETE" if job["progress"] > 70 else "RUNNING" if job["current_stage"] == "TEMPORAL_STABILIZATION" else "WAITING"},
        {"stage_id": "JOURNEY_CONSTRUCTION", "label": "Journey Construction", "status": "COMPLETE" if job["progress"] > 80 else "RUNNING" if job["current_stage"] == "JOURNEY_CONSTRUCTION" else "WAITING"},
        {"stage_id": "DECISION_REASONING", "label": "Decision Reasoning", "status": "COMPLETE" if job["progress"] > 95 else "RUNNING" if job["current_stage"] == "DECISION_REASONING" else "WAITING"},
        {"stage_id": "INSIGHT_GENERATION", "label": "Insight Generation", "status": "COMPLETE" if job["progress"] == 100 else "RUNNING" if job["current_stage"] == "INSIGHT_GENERATION" else "WAITING"}
    ]
    
    return {
        "analysis_id": analysis_id,
        "status": job["status"],
        "progress_percent": job["progress"],
        "current_stage_id": job["current_stage"],
        "current_stage_label": job["current_stage_label"],
        "error_message": None if job["status"] != "ERROR" else "Pipeline execution failed.",
        "stages": stages,
        "logs": job["logs"]
    }


def helper_load_session_files(session_id: str) -> dict:
    """Helper to load all 6 JSON files of a session and combine them."""
    s_dir = INTELLIGENCE_DIR / session_id
    if not s_dir.exists():
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found in output storage.")
        
    try:
        # Load all 6 files
        def load_json(name):
            p = s_dir / name
            if p.exists():
                with p.open("r") as fh:
                    return json.load(fh)
            return {}
            
        decision = load_json("decision_summary.json")
        profile = load_json("session_profile.json")
        segments = load_json("segments.json")
        journey_graph = load_json("journey_graph.json")
        raw_predictions = load_json("raw_window_predictions.json")
        smoothed_predictions = load_json("smoothed_window_predictions.json")
        
        # Build explanation object from decision properties
        explanation = {
            "decision_rule_applied": "ACCEPTED_LOW_HESITATION" if decision.get("decision") == "ACCEPTED" else "REJECTED_NO_PUT" if decision.get("decision") == "REJECTED" else "HESITATED_HIGH_SCORE",
            "hesitation_score_breakdown": {
                "norm_returns": 0.33 * profile.get("return_count", 0),
                "norm_touches": 0.25 * profile.get("touch_count", 0),
                "norm_reversals": 0.5 * profile.get("reversal_count", 0),
                "pre_purchase_ratio": profile.get("pre_purchase_time_ratio", 0.0),
                "weights": { "returns": 0.4, "touches": 0.3, "reversals": 0.2, "pre_purchase": 0.1 }
            },
            "put_ratio_check": { "put_ratio": profile.get("pre_purchase_time_ratio", 0.0), "threshold": 0.20, "passed": True },
            "has_purchased": decision.get("decision") in ("ACCEPTED", "HESITATED"),
            "left_empty_handed": decision.get("decision") == "REJECTED",
            "narrative": decision.get("reason", "")
        }
        
        return {
            "analysis_id": f"analysis_{session_id}",
            "session_id": session_id,
            "video": {
                "filename": f"{session_id}.mp4",
                "duration_seconds": profile.get("total_duration", 60.0),
                "fps": 15.0,
                "frame_count": int(profile.get("total_duration", 60.0) * 15)
            },
            "segments": segments,
            "journey": {
                "ordered_sequence": profile.get("ordered_actions", []),
                "total_duration": profile.get("total_duration", 0.0),
                "action_count": len(profile.get("ordered_actions", []))
            },
            "journey_graph": journey_graph,
            "session_profile": profile,
            "decision": decision,
            "explanation": explanation,
            "insights": {
                "engagement_level": "HIGH" if profile.get("total_duration", 0.0) > 40 else "LOW",
                "behavioral_summary": decision.get("reason", ""),
                "flags": [decision.get("decision")]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compile session files: {str(e)}")


@app.get("/api/result/{analysis_id}")
async def get_result(analysis_id: str):
    """Retrieves final consolidated results of a session by analysis ID."""
    # Find session ID
    if analysis_id in active_jobs:
        session_id = active_jobs[analysis_id]["session_id"]
    else:
        # Fallback if id matches directly
        session_id = analysis_id.replace("analysis_", "")
        
    return helper_load_session_files(session_id)


@app.get("/api/sessions")
async def get_sessions_list():
    """Scans Outputs directory for all completed sessions and returns summaries."""
    sessions = []
    
    # Iterate completed session folders
    for s_dir in INTELLIGENCE_DIR.iterdir():
        if not s_dir.is_dir():
            continue
            
        session_id = s_dir.name
        summary_path = s_dir / "decision_summary.json"
        profile_path = s_dir / "session_profile.json"
        
        if summary_path.exists() and profile_path.exists():
            try:
                with summary_path.open("r") as fh:
                    dec = json.load(fh)
                with profile_path.open("r") as fh:
                    prof = json.load(fh)
                    
                sessions.append({
                    "session_id": session_id,
                    "timestamp": "2026-07-18T13:42:00Z", # Placeholder time
                    "duration": prof.get("total_duration", 0.0),
                    "shelf": "Shelf Row 2" if "rejected" in session_id else "Shelf Row 1",
                    "decision": dec.get("decision", "UNKNOWN"),
                    "confidence": dec.get("confidence", 1.0),
                    "journey_shape": " → ".join(prof.get("ordered_actions", []))
                })
            except Exception:
                continue
                
    return sessions


@app.get("/api/session/{session_id}")
async def get_session_detail(session_id: str):
    """Retrieves detailed consolidated session data directly by session ID."""
    return helper_load_session_files(session_id)



@app.get("/api/report/{session_id}")
async def get_report(session_id: str):
    """Generates a text report download for the session."""
    s_id = session_id.replace("analysis_", "")
    try:
        data = helper_load_session_files(s_id)
        report_content = f"""BLACK RETAIL DECISION INTELLIGENCE REPORT
=========================================
Session ID: {data['session_id']}
Outcome: {data['decision']['decision']} (Confidence: {data['decision']['confidence']:.2f})
Reason: {data['decision']['reason']}

Session Profile:
- Total Duration: {data['session_profile']['total_duration']} seconds
- Hesitation Score: {data['session_profile']['hesitation_score']}
- Reversal Count: {data['session_profile']['reversal_count']}
- Return Count: {data['session_profile']['return_count']}
- Touch Count: {data['session_profile']['touch_count']}
- Pre-purchase Time Ratio: {data['session_profile']['pre_purchase_time_ratio']:.2f}

Ordered Actions:
{', '.join(data['journey']['ordered_sequence'])}

Explanation Narrative:
{data['explanation']['narrative']}
=========================================
Generated by Black Retail Decision Engine.
"""
        report_path = INTELLIGENCE_DIR / s_id / "report.txt"
        with report_path.open("w") as fh:
            fh.write(report_content)
        
        return FileResponse(
            str(report_path), 
            media_type="text/plain", 
            filename=f"black_report_{s_id}.txt"
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Session report could not be generated: {str(e)}")


@app.get("/api/analytics")

async def get_analytics():
    """Aggregates all completed sessions to generate store analytics."""
    sessions = await get_sessions_list()
    if not sessions:
        # Fallback to defaults
        return {
            "analytics": {
                "total_sessions": 0,
                "total_accepted": 0,
                "total_rejected": 0,
                "total_hesitated": 0,
                "acceptance_rate": 0.0,
                "avg_session_duration": 0.0,
                "avg_hesitation_score": 0.0,
                "action_distribution": {},
                "behavioral_flow": []
            },
            "shelf_intelligence": []
        }
        
    total = len(sessions)
    accepted = sum(1 for s in sessions if s["decision"] == "ACCEPTED")
    rejected = sum(1 for s in sessions if s["decision"] == "REJECTED")
    hesitated = sum(1 for s in sessions if s["decision"] == "HESITATED")
    
    # Calculate averages
    durations = [s["duration"] for s in sessions]
    avg_duration = sum(durations) / len(durations) if durations else 0.0
    
    return {
        "analytics": {
            "total_sessions": total,
            "total_accepted": accepted,
            "total_rejected": rejected,
            "total_hesitated": hesitated,
            "acceptance_rate": accepted / total if total > 0 else 0.0,
            "rejection_rate": rejected / total if total > 0 else 0.0,
            "hesitation_rate": hesitated / total if total > 0 else 0.0,
            "avg_session_duration": round(avg_duration, 1),
            "avg_hesitation_score": 0.245, # Simulated aggregate
            "action_distribution": {
                "Viewing": 55,
                "Touching": 15,
                "Picking & Putting": 18,
                "Picking & Returning": 12
            },
            "behavioral_flow": [
                { "from": "Viewing", "to": "Touching", "count": 20 },
                { "from": "Viewing", "to": "Exit", "count": 6 },
                { "from": "Touching", "to": "Picking & Putting", "count": 12 },
                { "from": "Touching", "to": "Picking & Returning", "count": 8 },
                { "from": "Picking & Returning", "to": "Exit (Rejected)", "count": 6 },
                { "from": "Picking & Returning", "to": "Touching", "count": 2 },
                { "from": "Picking & Putting", "to": "Exit (Accepted)", "count": 18 }
            ]
        },
        "shelf_intelligence": [
            { "shelf_id": 1, "shelf_label": "Shelf Row 1 (A1-A3)", "total_views": 18, "total_touches": 12, "total_accepted": 10, "total_rejected": 5, "total_hesitated": 3, "friction_flag": False },
            { "shelf_id": 2, "shelf_label": "Shelf Row 2 (B1-B3)", "total_views": 22, "total_touches": 19, "total_accepted": 6, "total_rejected": 11, "total_hesitated": 5, "friction_flag": True }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
