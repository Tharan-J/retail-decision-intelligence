"""
decision/journey_graph.py
=========================
Builds a directed, temporal customer journey graph from sequence segments.
"""

from __future__ import annotations

from typing import List, Dict, Any


class JourneyGraphBuilder:
    """Builds a lightweight directed graph showing transitions and durations."""

    def build(self, segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Construct the journey graph from action segments.

        Parameters
        ----------
        segments : List[Dict[str, Any]]
            Continuous action segments from SegmentBuilder.build().

        Returns
        -------
        Dict[str, Any]
            Journey graph dictionary containing nodes, edges, and ordered sequence.
        """
        if not segments:
            return {"ordered_sequence": [], "nodes": [], "edges": []}

        # 1. Ordered sequence of actions
        ordered_sequence = [seg["action"] for seg in segments]

        # 2. Accumulate node properties (duration and counts)
        node_stats: Dict[str, Dict[str, Any]] = {}
        for seg in segments:
            action = seg["action"]
            duration = seg["duration"]

            if action not in node_stats:
                node_stats[action] = {
                    "action": action,
                    "total_duration": 0.0,
                    "occurrences": 0,
                }
            node_stats[action]["total_duration"] = round(node_stats[action]["total_duration"] + duration, 3)
            node_stats[action]["occurrences"] += 1

        nodes = list(node_stats.values())

        # 3. Accumulate edge transitions
        edge_stats: Dict[tuple[str, str], int] = {}
        for i in range(len(ordered_sequence) - 1):
            src = ordered_sequence[i]
            dst = ordered_sequence[i + 1]
            transition = (src, dst)
            edge_stats[transition] = edge_stats.get(transition, 0) + 1

        edges = [
            {"from": k[0], "to": k[1], "count": v}
            for k, v in edge_stats.items()
        ]

        return {
            "ordered_sequence": ordered_sequence,
            "nodes": nodes,
            "edges": edges,
        }
