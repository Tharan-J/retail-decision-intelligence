"""
decision/decision_engine.py
===========================
Executes a rule-based finite-state decision machine to classify the session outcome.
"""

from __future__ import annotations

from typing import Dict, Any


class DecisionEngine:
    """Classifies user interaction sessions into ACCEPTED, REJECTED, or HESITATED."""

    def __init__(self, hesitation_threshold: float = 0.30) -> None:
        self.hesitation_threshold = hesitation_threshold

    def evaluate(self, session_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Apply rules to session profile to determine the final decision.

        Parameters
        ----------
        session_profile : Dict[str, Any]
            The profile dictionary created by SessionAccumulator.build_profile().

        Returns
        -------
        Dict[str, Any]
            Decision summary dictionary containing decision, confidence, and reasoning.
        """
        ordered_actions = session_profile["ordered_actions"]
        action_counts = session_profile["action_counts"]
        action_durations = session_profile.get("action_durations", {})
        hesitation_score = session_profile["hesitation_score"]

        put_count = action_counts.get("Picking & Putting", 0)
        return_count = action_counts.get("Picking & Returning", 0)

        put_dur = action_durations.get("Picking & Putting", 0.0)
        ret_dur = action_durations.get("Picking & Returning", 0.0)
        total_interact = put_dur + ret_dur
        put_ratio = put_dur / total_interact if total_interact > 0 else 0.0

        # Check if the session is empty-handed / left empty
        # If there are no Picking & Putting actions, or if the ratio of putting to total
        # shelf interaction time is extremely low, the transaction is rejected.
        has_purchased = (put_count > 0)
        left_empty_handed = (put_ratio < 0.20)

        if not has_purchased or left_empty_handed:
            decision = "REJECTED"
            confidence = round(1.0 - hesitation_score, 4) if left_empty_handed else 1.0
            confidence = max(0.0, min(1.0, confidence))
            if left_empty_handed:
                reason = "Customer returned the item to the shelf before leaving."
            else:
                reason = "Customer left without picking up any items."
        else:
            # The customer picked up at least one item and didn't return it last.
            # Now determine if they hesitated.
            if hesitation_score >= self.hesitation_threshold:
                decision = "HESITATED"
                confidence = round(hesitation_score, 4)
                reason = (
                    f"Customer accepted the item but exhibited hesitation "
                    f"(score: {hesitation_score:.2f} >= threshold: {self.hesitation_threshold:.2f})."
                )
            else:
                decision = "ACCEPTED"
                confidence = round(1.0 - hesitation_score, 4)
                reason = (
                    f"Customer accepted the item with minimal hesitation "
                    f"(score: {hesitation_score:.2f} < threshold: {self.hesitation_threshold:.2f})."
                )

        return {
            "session_id": session_profile["session_id"],
            "decision": decision,
            "confidence": confidence,
            "reason": reason,
        }
