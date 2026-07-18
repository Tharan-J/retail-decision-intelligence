"""
perception/shelf_mapper.py
==========================
Deterministic, geometry-only shelf mapper.

Maps a hand's pixel coordinate ``(x, y)`` to a ``ShelfLocation`` that
identifies the shelf, row, and column using the polygon definitions in
``camera.yaml``.

Algorithm
---------
1. For each configured shelf, test whether ``(x, y)`` falls inside the
   outer polygon using ``cv2.pointPolygonTest``.
2. If inside, perform a binary search through ``row_boundaries`` (Y axis)
   and ``col_boundaries`` (X axis) to resolve the exact ``(row, col)``.
3. If the point is outside all polygons, return a sentinel with
   ``shelf_id = -1``.

No machine learning is used at any point.
"""

from __future__ import annotations

import bisect
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np
import yaml

logger = logging.getLogger(__name__)


# ── Data contract ─────────────────────────────────────────────────────────────

@dataclass
class ShelfLocation:
    """Result of mapping a hand position to the shelf grid.

    Attributes
    ----------
    shelf_id:
        Integer index of the shelf (matches ``id`` in ``camera.yaml``).
        ``-1`` when the point is outside all shelf polygons.
    shelf_name:
        Human-readable name (e.g. ``"Shelf_A"``).  Empty string when
        ``shelf_id == -1``.
    row:
        Zero-based row index within the shelf.  ``-1`` when outside.
    col:
        Zero-based column index within the shelf.  ``-1`` when outside.
    """

    shelf_id: int = -1
    shelf_name: str = ""
    row: int = -1
    col: int = -1

    @property
    def is_on_shelf(self) -> bool:
        """Return ``True`` when the location is inside a valid shelf."""
        return self.shelf_id >= 0


# ── Internal shelf descriptor ─────────────────────────────────────────────────

@dataclass
class _ShelfDescriptor:
    """Parsed representation of one entry from ``camera.yaml``."""

    shelf_id: int
    name: str
    polygon: np.ndarray          # shape (N, 1, 2), int32, for cv2
    row_boundaries: List[float]  # sorted Y thresholds, length = rows + 1
    col_boundaries: List[float]  # sorted X thresholds, length = cols + 1


# ── Mapper ────────────────────────────────────────────────────────────────────

class ShelfMapper:
    """Maps pixel coordinates to shelf/row/column locations.

    Parameters
    ----------
    config_path:
        Path to ``camera.yaml``.

    Examples
    --------
    >>> mapper = ShelfMapper("configs/camera.yaml")
    >>> loc = mapper.map(x=2100, y=800)
    >>> print(loc.shelf_name, loc.row, loc.col)
    Shelf_A  1  2
    """

    def __init__(self, config_path: str | Path = "configs/camera.yaml") -> None:
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Camera config not found: {config_path}")

        with config_path.open("r") as fh:
            cfg = yaml.safe_load(fh)

        self._frame_width: int = int(cfg["frame"]["width"])
        self._frame_height: int = int(cfg["frame"]["height"])
        self._shelves: List[_ShelfDescriptor] = self._parse_shelves(
            cfg["shelves"]
        )

        logger.info(
            "ShelfMapper initialised | shelves=%d frame=%dx%d",
            len(self._shelves),
            self._frame_width,
            self._frame_height,
        )

    # ── Public API ────────────────────────────────────────────────────────────

    def map(self, x: float, y: float) -> ShelfLocation:
        """Map a pixel coordinate to a shelf location.

        Parameters
        ----------
        x, y:
            Pixel coordinates in the **original** (non-resized) frame.

        Returns
        -------
        ShelfLocation
            Populated location when inside a shelf; sentinel
            ``(shelf_id=-1, row=-1, col=-1)`` otherwise.
        """
        for shelf in self._shelves:
            # cv2.pointPolygonTest returns positive when inside.
            dist = cv2.pointPolygonTest(shelf.polygon, (float(x), float(y)), False)
            if dist >= 0:
                row = self._resolve_axis(y, shelf.row_boundaries)
                col = self._resolve_axis(x, shelf.col_boundaries)
                loc = ShelfLocation(
                    shelf_id=shelf.shelf_id,
                    shelf_name=shelf.name,
                    row=row,
                    col=col,
                )
                logger.debug(
                    "map(%.1f, %.1f) → shelf=%s row=%d col=%d",
                    x, y, shelf.name, row, col,
                )
                return loc

        logger.debug("map(%.1f, %.1f) → outside all shelves", x, y)
        return ShelfLocation()

    def map_normalised(self, x_norm: float, y_norm: float) -> ShelfLocation:
        """Map normalised ``[0, 1]`` coordinates to a shelf location.

        Converts to pixel space using the configured frame dimensions before
        delegating to :meth:`map`.

        Parameters
        ----------
        x_norm, y_norm:
            Normalised coordinates in ``[0, 1]``.

        Returns
        -------
        ShelfLocation
        """
        x_px = x_norm * self._frame_width
        y_px = y_norm * self._frame_height
        return self.map(x_px, y_px)

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _resolve_axis(coord: float, boundaries: List[float]) -> int:
        """Return the zero-based bin index for ``coord`` in ``boundaries``.

        Uses ``bisect_right`` so that a coord equal to a boundary falls in the
        bin to the right.  Clips to ``[0, len(boundaries) - 2]`` to stay
        within valid grid indices.
        """
        idx = bisect.bisect_right(boundaries, coord) - 1
        max_idx = len(boundaries) - 2
        return int(max(0, min(idx, max_idx)))

    @staticmethod
    def _parse_shelves(raw: list) -> List[_ShelfDescriptor]:
        """Convert raw YAML shelf entries into ``_ShelfDescriptor`` objects."""
        shelves: List[_ShelfDescriptor] = []
        for entry in raw:
            pts = np.array(entry["polygon"], dtype=np.int32).reshape((-1, 1, 2))
            shelves.append(
                _ShelfDescriptor(
                    shelf_id=int(entry["id"]),
                    name=str(entry["name"]),
                    polygon=pts,
                    row_boundaries=[float(v) for v in entry["row_boundaries"]],
                    col_boundaries=[float(v) for v in entry["col_boundaries"]],
                )
            )
        logger.debug("Parsed %d shelf descriptors.", len(shelves))
        return shelves
