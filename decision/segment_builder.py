"""
decision/segment_builder.py
===========================
Groups smoothed predictions into continuous action segments with start/end frames/timestamps.
"""

from __future__ import annotations

from typing import List, Dict, Any


class SegmentBuilder:
    """Aggregates smoothed window-level predictions into continuous action segments."""

    def build(self, smoothed_predictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Construct segments from smoothed window predictions.

        Parameters
        ----------
        smoothed_predictions : List[Dict[str, Any]]
            Output list of dictionaries from TemporalSmoother.smooth().

        Returns
        -------
        List[Dict[str, Any]]
            List of dictionaries representing segments. Each dict contains:
            - action: str
            - start_frame: int
            - end_frame: int
            - start_time: float
            - end_time: float
            - duration: float
            - window_count: int
        """
        if not smoothed_predictions:
            return []

        segments: List[Dict[str, Any]] = []
        current_segment: Dict[str, Any] | None = None

        for pred in smoothed_predictions:
            action = pred["smoothed_action"]
            start_f = pred["start_frame"]
            end_f = pred["end_frame"]
            start_t = pred["start_time"]
            end_t = pred["end_time"]

            if current_segment is None:
                current_segment = {
                    "action": action,
                    "start_frame": start_f,
                    "end_frame": end_f,
                    "start_time": start_t,
                    "end_time": end_t,
                    "window_count": 1,
                }
            elif current_segment["action"] == action:
                # Extend current segment
                current_segment["end_frame"] = end_f
                current_segment["end_time"] = end_t
                current_segment["window_count"] += 1
            else:
                # Close current segment and start a new one
                current_segment["duration"] = round(current_segment["end_time"] - current_segment["start_time"], 3)
                segments.append(current_segment)
                current_segment = {
                    "action": action,
                    "start_frame": start_f,
                    "end_frame": end_f,
                    "start_time": start_t,
                    "end_time": end_t,
                    "window_count": 1,
                }

        if current_segment is not None:
            current_segment["duration"] = round(current_segment["end_time"] - current_segment["start_time"], 3)
            segments.append(current_segment)

        # Post-processing: merge any adjacent segments that got split but have the same action
        merged_segments: List[Dict[str, Any]] = []
        for seg in segments:
            if not merged_segments:
                merged_segments.append(seg)
            elif merged_segments[-1]["action"] == seg["action"]:
                merged_segments[-1]["end_frame"] = seg["end_frame"]
                merged_segments[-1]["end_time"] = seg["end_time"]
                merged_segments[-1]["window_count"] += seg["window_count"]
                merged_segments[-1]["duration"] = round(
                    merged_segments[-1]["end_time"] - merged_segments[-1]["start_time"], 3
                )
            else:
                merged_segments.append(seg)

        return merged_segments
