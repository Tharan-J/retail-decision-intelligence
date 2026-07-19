"""
decision/session_accumulator.py
===============================
Accumulates temporal behavior into a session profile and calculates hesitation metrics.
"""

from __future__ import annotations

from typing import List, Dict, Any


class SessionAccumulator:
    """Accumulates session metrics and calculates rule-based hesitation scores."""

    def build_profile(
        self,
        session_id: str,
        journey_graph: Dict[str, Any],
        segments: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate a SessionProfile from journey graph and segment metadata.

        Parameters
        ----------
        session_id : str
            Unique session name (e.g. video file stem).
        journey_graph : Dict[str, Any]
            Graph output from JourneyGraphBuilder.build().
        segments : List[Dict[str, Any]]
            Segments output from SegmentBuilder.build().

        Returns
        -------
        Dict[str, Any]
            SessionProfile dictionary containing session behavioral metrics.
        """
        if not segments:
            return {
                "session_id": session_id,
                "ordered_actions": [],
                "action_counts": {"Viewing": 0, "Touching": 0, "Picking & Putting": 0, "Picking & Returning": 0},
                "transition_counts": {},
                "total_duration": 0.0,
                "action_durations": {"Viewing": 0.0, "Touching": 0.0, "Picking & Putting": 0.0, "Picking & Returning": 0.0},
                "return_count": 0,
                "touch_count": 0,
                "reversal_count": 0,
                "pre_purchase_time_ratio": 0.0,
                "hesitation_score": 0.0,
            }

        ordered_actions = journey_graph["ordered_sequence"]
        
        # Initialize metrics
        action_counts = {"Viewing": 0, "Touching": 0, "Picking & Putting": 0, "Picking & Returning": 0}
        action_durations = {"Viewing": 0.0, "Touching": 0.0, "Picking & Putting": 0.0, "Picking & Returning": 0.0}
        
        for node in journey_graph["nodes"]:
            act = node["action"]
            if act in action_counts:
                action_counts[act] = node["occurrences"]
                action_durations[act] = node["total_duration"]

        total_duration = round(sum(seg["duration"] for seg in segments), 3)

        # Transition strings mapping
        transition_counts = {}
        for edge in journey_graph["edges"]:
            key = f"{edge['from']}→{edge['to']}"
            transition_counts[key] = edge["count"]

        # 1. Count key metrics
        return_count = action_counts.get("Picking & Returning", 0)
        touch_count = action_counts.get("Touching", 0)

        # 2. Count reversals: transitions from Picking (2 or 3) back to Touching (1)
        reversal_count = 0
        for i in range(len(ordered_actions) - 1):
            src = ordered_actions[i]
            dst = ordered_actions[i + 1]
            if src in ("Picking & Putting", "Picking & Returning") and dst == "Touching":
                reversal_count += 1

        # 3. Calculate pre-purchase time ratio
        # Time elapsed before the FINAL "Picking & Putting" segment starts
        pre_purchase_time_ratio = 0.0
        final_put_idx = -1
        for idx, seg in enumerate(segments):
            if seg["action"] == "Picking & Putting":
                final_put_idx = idx

        if final_put_idx != -1 and total_duration > 0:
            pre_purchase_time = segments[final_put_idx]["start_time"]
            pre_purchase_time_ratio = round(pre_purchase_time / total_duration, 4)

        # 4. Calculate hesitation score
        # hesitation_score = (
        #     0.4 * min(return_count / 3, 1.0)
        #   + 0.3 * min(max(touch_count - 1, 0) / 3, 1.0)
        #   + 0.2 * min(reversal_count / 2, 1.0)
        #   + 0.1 * pre_purchase_time_ratio
        # )
        norm_return = min(return_count / 3.0, 1.0)
        norm_touch = min(max(touch_count - 1, 0) / 3.0, 1.0)
        norm_reversal = min(reversal_count / 2.0, 1.0)
        
        hesitation_score = (
            0.4 * norm_return
            + 0.3 * norm_touch
            + 0.2 * norm_reversal
            + 0.1 * pre_purchase_time_ratio
        )
        hesitation_score = round(hesitation_score, 4)

        return {
            "session_id": session_id,
            "ordered_actions": ordered_actions,
            "action_counts": action_counts,
            "transition_counts": transition_counts,
            "total_duration": total_duration,
            "action_durations": {k: round(v, 3) for k, v in action_durations.items()},
            "return_count": return_count,
            "touch_count": touch_count,
            "reversal_count": reversal_count,
            "pre_purchase_time_ratio": pre_purchase_time_ratio,
            "hesitation_score": hesitation_score,
        }
