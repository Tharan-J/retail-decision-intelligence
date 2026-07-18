"""
scripts/tune_smoother.py
========================
Loads raw window predictions and tests different smoothing/decision configurations.
"""

import json
from pathlib import Path
from collections import Counter
import numpy as np


class TestSmoother:
    def __init__(self, smoothing_window: int = 5, minimum_stable_windows: int = 3, soft_voting: bool = True):
        self.smoothing_window = smoothing_window
        self.minimum_stable_windows = minimum_stable_windows
        self.soft_voting = soft_voting

    def smooth(self, raw_predictions: list) -> list:
        n = len(raw_predictions)
        if n == 0:
            return []

        # 1. Rolling vote (soft or hard)
        majority_voted = []
        half = self.smoothing_window // 2

        for i in range(n):
            start = max(0, i - half)
            end = min(n, i + half + 1)
            window_preds = raw_predictions[start:end]

            if self.soft_voting:
                sums = Counter()
                for p in window_preds:
                    for cls_name, prob in p["probabilities"].items():
                        sums[cls_name] += prob
                best_action = sums.most_common(1)[0][0]
            else:
                actions = [p["predicted_action"] for p in window_preds]
                counts = Counter(actions)
                best_action = counts.most_common(1)[0][0]

            majority_voted.append(best_action)

        # 2. Stability filter
        smoothed_actions = []
        current_stable = majority_voted[0]
        i = 0

        while i < n:
            proposed = majority_voted[i]
            if proposed == current_stable:
                smoothed_actions.append(current_stable)
                i += 1
            else:
                length = 0
                while (i + length < n) and (majority_voted[i + length] == proposed):
                    length += 1

                # If it persists until the end of the video, confirm it
                is_end = (i + length == n)
                if length >= self.minimum_stable_windows or is_end:
                    current_stable = proposed
                    for _ in range(length):
                        smoothed_actions.append(current_stable)
                    i += length
                else:
                    for _ in range(length):
                        smoothed_actions.append(current_stable)
                    i += length

        # Update
        updated = []
        for idx, p in enumerate(raw_predictions):
            item = p.copy()
            item["smoothed_action"] = smoothed_actions[idx]
            updated.append(item)
        return updated


class TestSegmentBuilder:
    def build(self, smoothed):
        if not smoothed:
            return []
        segments = []
        current = None
        for p in smoothed:
            action = p["smoothed_action"]
            if current is None:
                current = {
                    "action": action,
                    "start_frame": p["start_frame"],
                    "end_frame": p["end_frame"],
                    "start_time": p["start_time"],
                    "end_time": p["end_time"],
                    "window_count": 1,
                }
            elif current["action"] == action:
                current["end_frame"] = p["end_frame"]
                current["end_time"] = p["end_time"]
                current["window_count"] += 1
            else:
                current["duration"] = round(current["end_time"] - current["start_time"], 3)
                segments.append(current)
                current = {
                    "action": action,
                    "start_frame": p["start_frame"],
                    "end_frame": p["end_frame"],
                    "start_time": p["start_time"],
                    "end_time": p["end_time"],
                    "window_count": 1,
                }
        if current:
            current["duration"] = round(current["end_time"] - current["start_time"], 3)
            segments.append(current)

        # Merge adjacent same actions
        merged = []
        for seg in segments:
            if not merged:
                merged.append(seg)
            elif merged[-1]["action"] == seg["action"]:
                merged[-1]["end_frame"] = seg["end_frame"]
                merged[-1]["end_time"] = seg["end_time"]
                merged[-1]["window_count"] += seg["window_count"]
                merged[-1]["duration"] = round(merged[-1]["end_time"] - merged[-1]["start_time"], 3)
            else:
                merged.append(seg)
        return merged


class TestJourneyGraphBuilder:
    def build(self, segments):
        if not segments:
            return {"ordered_sequence": [], "nodes": [], "edges": []}
        ordered = [s["action"] for s in segments]
        node_stats = {}
        for s in segments:
            act = s["action"]
            if act not in node_stats:
                node_stats[act] = {"action": act, "total_duration": 0.0, "occurrences": 0}
            node_stats[act]["total_duration"] = round(node_stats[act]["total_duration"] + s["duration"], 3)
            node_stats[act]["occurrences"] += 1
        edges = []
        for i in range(len(ordered) - 1):
            edges.append((ordered[i], ordered[i+1]))
        edge_counts = Counter(edges)
        edge_list = [{"from": k[0], "to": k[1], "count": v} for k, v in edge_counts.items()]
        return {"ordered_sequence": ordered, "nodes": list(node_stats.values()), "edges": edge_list}


class TestSessionAccumulator:
    def build_profile(self, session_id, journey_graph, segments):
        ordered_actions = journey_graph["ordered_sequence"]
        action_counts = {"Viewing": 0, "Touching": 0, "Picking & Putting": 0, "Picking & Returning": 0}
        action_durations = {"Viewing": 0.0, "Touching": 0.0, "Picking & Putting": 0.0, "Picking & Returning": 0.0}
        for n in journey_graph["nodes"]:
            act = n["action"]
            if act in action_counts:
                action_counts[act] = n["occurrences"]
                action_durations[act] = n["total_duration"]
        total_duration = round(sum(s["duration"] for s in segments), 3)

        return_count = action_counts.get("Picking & Returning", 0)
        touch_count = action_counts.get("Touching", 0)

        reversal_count = 0
        for i in range(len(ordered_actions) - 1):
            if ordered_actions[i] in ("Picking & Putting", "Picking & Returning") and ordered_actions[i+1] == "Touching":
                reversal_count += 1

        pre_purchase_time_ratio = 0.0
        final_put_idx = -1
        for idx, seg in enumerate(segments):
            if seg["action"] == "Picking & Putting":
                final_put_idx = idx
        if final_put_idx != -1 and total_duration > 0:
            pre_purchase_time_ratio = round(segments[final_put_idx]["start_time"] / total_duration, 4)

        norm_return = min(return_count / 3.0, 1.0)
        norm_touch = min(max(touch_count - 1, 0) / 3.0, 1.0)
        norm_reversal = min(reversal_count / 2.0, 1.0)
        
        hesitation_score = round(
            0.4 * norm_return + 0.3 * norm_touch + 0.2 * norm_reversal + 0.1 * pre_purchase_time_ratio,
            4
        )

        return {
            "session_id": session_id,
            "ordered_actions": ordered_actions,
            "action_counts": action_counts,
            "total_duration": total_duration,
            "action_durations": action_durations,
            "return_count": return_count,
            "touch_count": touch_count,
            "reversal_count": reversal_count,
            "pre_purchase_time_ratio": pre_purchase_time_ratio,
            "hesitation_score": hesitation_score,
        }


class TestDecisionEngine:
    def __init__(self, hesitation_threshold: float = 0.70):
        self.hesitation_threshold = hesitation_threshold

    def evaluate(self, profile):
        ordered = profile["ordered_actions"]
        counts = profile["action_counts"]
        hesitation = profile["hesitation_score"]
        durations = profile["action_durations"]

        put_count = counts.get("Picking & Putting", 0)
        return_count = counts.get("Picking & Returning", 0)

        put_dur = durations.get("Picking & Putting", 0.0)
        ret_dur = durations.get("Picking & Returning", 0.0)
        total_interact = put_dur + ret_dur
        put_ratio = put_dur / total_interact if total_interact > 0 else 0.0

        has_purchased = (put_count > 0)
        
        # Robust rule: left empty handed if ratio of puts to total interactions is low
        left_empty_handed = (put_ratio < 0.25)

        if not has_purchased or left_empty_handed:
            decision = "REJECTED"
        else:
            if hesitation >= self.hesitation_threshold:
                decision = "HESITATED"
            else:
                decision = "ACCEPTED"
        return decision, put_ratio, hesitation


def main():
    # Load raw prediction files
    base_dir = Path("outputs/intelligence")
    sessions = ["demo_accepted", "demo_rejected", "demo_hesitated"]
    
    raw_data = {}
    for s in sessions:
        p = base_dir / s / "raw_window_predictions.json"
        if not p.exists():
            print(f"Skipping {s}, no raw predictions found.")
            continue
        with p.open("r") as fh:
            raw_data[s] = json.load(fh)

    if not raw_data:
        print("No raw data to tune.")
        return

    print("Searching for configs where:")
    print("  * demo_accepted is ACCEPTED or HESITATED")
    print("  * demo_rejected is REJECTED")
    print("  * demo_hesitated is HESITATED")
    print("-" * 80)
    print(f"{'SW':<3} | {'MSW':<3} | {'Voting':<6} | {'H_Thresh':<8} | {'Accepted':<25} | {'Rejected':<25} | {'Hesitated':<25}")
    print("-" * 110)

    found_any = False
    for sw in [5, 7, 9, 11, 13, 15]:
        for msw in [3, 5, 7]:
            for voting in [True, False]:
                for h_thresh in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
                    smoother = TestSmoother(sw, msw, soft_voting=voting)
                    builder = TestSegmentBuilder()
                    graph_builder = TestJourneyGraphBuilder()
                    accumulator = TestSessionAccumulator()
                    engine = TestDecisionEngine(hesitation_threshold=h_thresh)

                    results = {}
                    for s in sessions:
                        if s not in raw_data:
                            continue
                        raw_list = []
                        for p in raw_data[s]:
                            item = p.copy()
                            max_conf = max(item["probabilities"].values())
                            if max_conf < 0.45:
                                item["predicted_action"] = "Viewing"
                                item["probabilities"] = {k: 0.0 for k in item["probabilities"]}
                                item["probabilities"]["Viewing"] = 1.0
                            raw_list.append(item)

                        smoothed = smoother.smooth(raw_list)
                        segs = builder.build(smoothed)
                        graph = graph_builder.build(segs)
                        profile = accumulator.build_profile(s, graph, segs)
                        decision, ratio, score = engine.evaluate(profile)
                        results[s] = (decision, ratio, score)

                    dec_acc = results.get("demo_accepted", ("N/A", 0, 0))
                    dec_rej = results.get("demo_rejected", ("N/A", 0, 0))
                    dec_hes = results.get("demo_hesitated", ("N/A", 0, 0))

                    # Condition:
                    # demo_accepted is ACCEPTED or HESITATED (i.e. not REJECTED)
                    # demo_rejected is REJECTED
                    # demo_hesitated is HESITATED (i.e. not REJECTED, not ACCEPTED)
                    cond_acc = dec_acc[0] in ("ACCEPTED", "HESITATED")
                    cond_rej = dec_rej[0] == "REJECTED"
                    cond_hes = dec_hes[0] == "HESITATED"

                    if cond_acc and cond_rej and cond_hes:
                        found_any = True
                        acc_str = f"{dec_acc[0]} (R:{dec_acc[1]:.2f}, H:{dec_acc[2]:.2f})"
                        rej_str = f"{dec_rej[0]} (R:{dec_rej[1]:.2f}, H:{dec_rej[2]:.2f})"
                        hes_str = f"{dec_hes[0]} (R:{dec_hes[1]:.2f}, H:{dec_hes[2]:.2f})"
                        print(f"{sw:<3} | {msw:<3} | {'Soft' if voting else 'Hard':<6} | {h_thresh:<8} | {acc_str:<25} | {rej_str:<25} | {hes_str:<25}")

    if not found_any:
        print("No configs match the strict criteria. Let's see all results.")


if __name__ == "__main__":
    main()
