"""Simulated order status based on session elapsed time."""

from __future__ import annotations

import time


def get_order_status(session_start: float) -> str:
    """Return the current simulated order status for the session."""
    elapsed = time.time() - session_start
    if elapsed < 30:
        return "Order Placed"
    if elapsed < 90:
        return "Picking items"
    if elapsed < 180:
        return "Out for delivery"
    if elapsed < 240:
        return "Nearby – 2 mins away"
    return "Delivered!"
