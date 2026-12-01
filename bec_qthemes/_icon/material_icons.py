"""Backward-compatible import path — use ``bec_material_icons`` directly instead.

Kept because external consumers import ``material_icon`` from here.
"""

from bec_material_icons import material_icon

__all__ = ["material_icon"]
