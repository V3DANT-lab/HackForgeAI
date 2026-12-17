"""Inline XBM icons for HackForge AI.

Tkinter supports XBM (monochrome bitmap) natively via PhotoImage, so we can
ship crisp icons without PIL/Pillow or any external image dependency. Each
icon is a small 24x24 monochrome bitmap defined inline as a string.
"""

from __future__ import annotations

import tkinter as tk
from typing import Optional

# Each icon: (name, xbm_string)
_ICON_XBM: dict[str, str] = {}


def _register(name: str, width: int, height: int, bits: str) -> None:
    _ICON_XBM[name] = f"""#define {name}_width {width}
#define {name}_height {height}
static char {name}_bits[] = {{
{bits}
}};"""


# ---- 24x24 monochrome icons (drawn with 'X' = on, '.' = off) ----

def _xbm_from_grid(name: str, grid: list[str]) -> None:
    h = len(grid)
    w = max(len(row) for row in grid)
    # Pad rows to width
    grid = [row.ljust(w, ".") for row in grid]
    # Pack bits: 8 pixels per byte, MSB first
    bytes_per_row = (w + 7) // 8
    hex_rows: list[str] = []
    for row in grid:
        row_bytes: list[str] = []
        for b in range(bytes_per_row):
            byte_val = 0
            for bit in range(8):
                idx = b * 8 + bit
                if idx < w and row[idx] == "X":
                    byte_val |= 1 << (7 - bit)
            row_bytes.append(f"0x{byte_val:02x}")
        hex_rows.append(", ".join(row_bytes))
    bits_str = ",\n    ".join(hex_rows)
    _register(name, w, h, bits_str)


# Home / Dashboard
_xbm_from_grid("dashboard", [
    "........................",
    "..........XXXX..........",
    "........XXXXXX..........",
    "......XXXXXXXX..........",
    "....XXXXXXXXXX..........",
    "..XXXXXXXXXXXX..........",
    ".XXXXXXXXXXXXXX.........",
    "XXXXXXXXXXXXXXXX........",
    ".XXXX..XXXX..XXXX.......",
    "..XX..XXXX..XX..........",
    "..XX..XXXX..XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "..XX........XX..........",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
])

# Play / Generate
_xbm_from_grid("generate", [
    "........................",
    "............X...........",
    "...........XXX..........",
    "..........XXXXX.........",
    ".........XXXXXXX........",
    "........XXXXXXXXX.......",
    ".......XXXXXXXXXXX......",
    "......XXXXXXXXXXXXX.....",
    ".....XXXXXXXXXXXXXXX....",
    "....XXXXXXXXXXXXXXXXX...",
    "...XXXXXXXXXXXXXXXXXXX..",
    "..XXXXXXXXXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXXXXXXXXXXX",
    "..XXXXXXXXXXXXXXXXXXXXX.",
    "...XXXXXXXXXXXXXXXXXXX..",
    "....XXXXXXXXXXXXXXXXX...",
    ".....XXXXXXXXXXXXXXX....",
    "......XXXXXXXXXXXXX.....",
    ".......XXXXXXXXXXX......",
    "........XXXXXXXXX.......",
    ".........XXXXXXX........",
    "..........XXXXX.........",
    "...........XXX..........",
])

# Check / Evaluate
_xbm_from_grid("evaluate", [
    "........................",
    "........................",
    "........................",
    ".............XX.........",
    "............XXXX........",
    "...........XXXXXX.......",
    "..........XXXXXXXX......",
    ".........XXXXXXXXXX.....",
    "........XXXXXXXXXXXX....",
    ".......XXXXXXXXXXXXXX...",
    "......XXXXXXXXXXXXXXXX..",
    ".....XXXXXXXXXXXXXXXXXX.",
    "....XXXXXXXXXXXXXXXXXXXX",
    "...XXXXXX..............XX",
    "..XXXX................XXX",
    ".XXX...................XX",
    ".XX....................XX",
    "..XX..................XXX",
    "...XXX...............XXXX",
    "....XXXX............XXXXX",
    "......XXXXXXXXXXXXXXXXXX.",
    "........XXXXXXXXXXXXXX...",
    "..........XXXXXXXXXX.....",
    "........................",
])

# Star / Saved
_xbm_from_grid("saved", [
    "........................",
    "..........XXXX..........",
    "........XXXXXXXX........",
    "......XXXXXXXXXX........",
    "....XXXXXXXXXXXX........",
    "..XXXXXXXXXXXXXX........",
    ".XXXXXXXXXXXXXXXX.......",
    "XXXX............XXXX....",
    ".XX..............XX.....",
    "..XX............XX......",
    "...XX..........XX.......",
    "....XX........XX........",
    ".....XX......XX.........",
    "......XX....XX..........",
    ".......XX..XX...........",
    "........XXXX............",
    ".........XX.............",
    "..........X.............",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
])

# Lightbulb / Tips
_xbm_from_grid("tips", [
    "........................",
    "..........XX............",
    "........XXXXXX..........",
    "......XXXXXXXXXX........",
    "....XXXXXXXXXXXX........",
    "..XXXXXXXXXXXXXX........",
    ".XXXXXXXXXXXXXXXX.......",
    "XXXXXXXXXXXXXXXXXXXX....",
    ".XX..............XX.....",
    "..XX............XX......",
    "...XX..........XX.......",
    "....XX........XX........",
    ".....XX......XX.........",
    "......XX....XX..........",
    ".......XX..XX...........",
    "........XXXX............",
    ".........XX.............",
    "..........X.............",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
])

# Gear / Settings
_xbm_from_grid("settings", [
    "........................",
    "..........XXXX..........",
    "........XXXXXXXX........",
    "......XXXXXXXXXX........",
    "....XXXX....XXXX........",
    "..XXXX......XXXX........",
    ".XXXX.........XXXX......",
    ".XXXX.........XXXX......",
    ".XXXX........XXXX.......",
    ".XXXX........XXXX.......",
    "XXXXXXXXXXXXXXXXXXXXXXXX",
    ".XXXX........XXXX.......",
    ".XXXX.........XXXX......",
    ".XXXX.........XXXX......",
    "..XXXX......XXXX........",
    "....XXXX....XXXX........",
    "......XXXXXXXXXX........",
    "........XXXXXXXX........",
    "..........XXXX..........",
    "........................",
    "........................",
    "........................",
    "........................",
])

# Info / About
_xbm_from_grid("about", [
    "........................",
    "..........XXXX..........",
    "........XXXXXXXX........",
    "......XXXXXXXXXX........",
    "....XX........XX........",
    "..XX..........XX........",
    ".XX..............XX.....",
    ".XX..............XX.....",
    ".XX..............XX.....",
    ".XX..............XX.....",
    ".XXXX............XX.....",
    "..XXXX..........XX......",
    "...XXXX........XX.......",
    "....XXXX......XX........",
    ".....XXX....XXX.........",
    "......XXXXXXXXX.........",
    ".........XXX............",
    ".........XXX............",
    ".........XXX............",
    ".........XXX............",
    ".........XXX............",
    "........................",
    "........................",
])

# Save
_xbm_from_grid("save", [
    "........................",
    "............XX..........",
    "...........XXXX.........",
    "..........XXXXXX........",
    ".........XXXXXXXX.......",
    "........XXXXXXXXXX......",
    ".......XXXXXXXXXXXX.....",
    "......XXXXXXXXXXXXXX....",
    ".....XXXXXXXXXXXXXXXX...",
    "....XXXXXXXXXXXXXXXXXX..",
    "...XXXXXXXXXXXXXXXXXXX..",
    "..XXXXXXXXXXXXXXXXXXXX..",
    ".XXXX..............XX...",
    "..XX..............XX....",
    "...XX...........XXXX....",
    "....XX........XXXX......",
    ".....XX......XXXX.......",
    "......XX....XXXX........",
    ".......XX..XXXX.........",
    "........XXXXXXXX........",
    ".........XXXXXX.........",
    "..........XXXX..........",
    "........................",
    "........................",
])

# Delete
_xbm_from_grid("delete", [
    "........................",
    "............XX..........",
    "...........XXXX.........",
    "..........XXXXXX........",
    ".........XXXXXXXX.......",
    "........XXXXXXXXXX......",
    ".......XXXXXXXXXXXX.....",
    "......XXXXXXXXXXXXXX....",
    ".....XXXXXXXXXXXXXXXX...",
    "....XXXXXXXXXXXXXXXXXX..",
    "...XXXXXXXXXXXXXXXXXXX..",
    "..XXXX..............XX..",
    ".XXXX..............XXX..",
    "..XX..............XXXX..",
    "...XX..........XXXX.....",
    "....XX........XXXX......",
    ".....XX......XXXX.......",
    "......XX....XXXX........",
    ".......XXXXXXXX.........",
    "........XXXXXX..........",
    ".........XXXX...........",
    "........................",
    "........................",
    "........................",
])

# Copy
_xbm_from_grid("copy", [
    "........................",
    "............XX..........",
    "...........XXXX.........",
    "..........XXXXXX........",
    ".........XXXXXXXX.......",
    "........XXXXXXXXXX......",
    ".......XXXXXXXXXXXX.....",
    "......XXXXXXXXXXXXXX....",
    ".....XXXXXXXXXXXXXXXX...",
    "....XXXXXXXXXXXXXXXXXX..",
    "...XXXX..............XX.",
    "..XXXX............XXXX..",
    ".XXXX............XXXX...",
    ".XXXX............XXXX...",
    ".XXXX............XXXX...",
    ".XXXX............XXXX...",
    "..XXXX..........XXXX....",
    "...XXXX........XXXX.....",
    "....XXXX......XXXX......",
    ".....XXXX....XXXX.......",
    "......XXXXXXXXXXXX......",
    "........................",
    "........................",
    "........................",
])

# Blueprint / Architecture
_xbm_from_grid("blueprint", [
    "........................",
    "............XX..........",
    "...........XXXX.........",
    "..........XXXXXX........",
    ".........XXXXXXXX.......",
    "........XXXXXXXXXX......",
    ".......XXXXXXXXXXXX.....",
    "......XXXXXXXXXXXXXX....",
    ".....XXXX........XX.....",
    "....XXXX..........XXXX..",
    "...XXXX............XXX..",
    "..XXXX..............XX..",
    ".XXXX............XXXX...",
    ".XXXX............XXXX...",
    ".XXXX............XXXX...",
    "..XXXX..............XX..",
    "...XXXX............XXX..",
    "....XXXX..........XXXX..",
    ".....XXXX........XX.....",
    "......XXXXXXXXXXXXXX....",
    ".......XXXXXXXXXXXX.....",
    "........................",
    "........................",
    "........................",
])

# Search
_xbm_from_grid("search", [
    "........................",
    "........................",
    ".......XXXXXXXXX........",
    "......XXXXXXXXXXX.......",
    ".....XXXXXXXXXXXXXX.....",
    "....XXXXXXXXXXXXXXXX....",
    "...XXXX............XXX..",
    "..XXXX..............XXXX",
    ".XXXX..............XXXX.",
    ".XXXX..............XXXX.",
    "..XXXX..............XXXX",
    "...XXXX............XXX..",
    "....XXXXXXXXXXXXXXXX....",
    ".....XXXXXXXXXXXXXX.....",
    "......XXXXXXXXXXX.......",
    ".......XXXXXXXXX........",
    "..........XX............",
    "..........XX............",
    "..........XX............",
    "..........XX............",
    "..........XXXX..........",
    "...........XXXX.........",
    "........................",
    "........................",
])


_ICON_CACHE: dict[str, tk.PhotoImage] = {}


def icon_image(name: str, size: int = 24) -> Optional[tk.PhotoImage]:
    """Return a tkinter PhotoImage for the named icon.

    The image is cached after first creation. ``size`` is accepted for API
    compatibility but XBM bitmaps are fixed resolution (24x24).
    Returns None if the icon name is unknown.
    """
    if name in _ICON_CACHE:
        return _ICON_CACHE[name]
    xbm = _ICON_XBM.get(name)
    if xbm is None:
        return None
    try:
        img = tk.PhotoImage(data=xbm, format="xbm")
        _ICON_CACHE[name] = img
        return img
    except tk.TclError:
        return None


def available_icons() -> list[str]:
    """Return a list of available icon names."""
    return sorted(_ICON_XBM.keys())
