"""
decision/temporal_smoother.py
==============================
Applies rolling majority vote and stability/transition constraints to raw predictions.
"""

from __future__ import annotations

from typing import List, Dict, Any
from collections import Counter


class TemporalSmoother:
    """Applies temporal smoothing to sequence predictions to filter transient noise.

    Parameters
    ----------
    smoothing_window : int
        Window size for rolling majority vote. Should be an odd number (default: 5).
    minimum_stable_windows : int
        Number of consecutive identical predictions required to transition to a new state (default: 3).
    """

    def __init__(
        self,
        smoothing_window: int = 5,
        minimum_stable_windows: int = 5,
    ) -> None:
        self.smoothing_window = smoothing_window
        self.minimum_stable_windows = minimum_stable_windows

    def smooth(self, raw_predictions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Smooth raw predictions using rolling majority and stability constraints.

        Parameters
        ----------
        raw_predictions : List[Dict[str, Any]]
            Output list of dictionaries from TemporalSVMInference.infer().

        Returns
        -------
        List[Dict[str, Any]]
            The input list with a new "smoothed_action" key added to each dictionary.
        """
        if not raw_predictions:
            return []

        n = len(raw_predictions)

        # 1. Centered rolling probability-sum based soft voting
        majority_voted: List[str] = []
        half = self.smoothing_window // 2

        for i in range(n):
            start = max(0, i - half)
            end = min(n, i + half + 1)
            window_preds = raw_predictions[start:end]

            # Sum class probabilities in this window
            sums = Counter()
            for pred in window_preds:
                for cls_name, prob in pred["probabilities"].items():
                    sums[cls_name] += prob

            best_action = sums.most_common(1)[0][0]
            majority_voted.append(best_action)

        # 2. Transition stability enforcement
        # We confirm a transition to state B if B continues for minimum_stable_windows,
        # OR if the transition occurs at the very end of the video (so it is the final observed state).
        smoothed_actions: List[str] = []
        
        # Initialise with the first state
        current_stable = majority_voted[0]
        i = 0
        
        while i < n:
            # Look ahead to see if the state has changed
            proposed = majority_voted[i]
            if proposed == current_stable:
                smoothed_actions.append(current_stable)
                i += 1
            else:
                # Find how long the proposed state persists
                length = 0
                while (i + length < n) and (majority_voted[i + length] == proposed):
                    length += 1
                
                # Check if it satisfies stability constraint or is the end of the video
                is_end = (i + length == n)
                if length >= self.minimum_stable_windows or is_end:
                    # Confirmed transition
                    current_stable = proposed
                    for _ in range(length):
                        smoothed_actions.append(current_stable)
                    i += length
                else:
                    # Transient state, override back to previous stable state
                    for _ in range(length):
                        smoothed_actions.append(current_stable)
                    i += length

        # 3. Add smoothed results to prediction dicts
        for idx, pred in enumerate(raw_predictions):
            pred["smoothed_action"] = smoothed_actions[idx]

        return raw_predictions
