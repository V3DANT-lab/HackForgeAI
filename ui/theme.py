"""Shared colours, fonts and reusable widget helpers for HackForge AI.

Cyberpunk design system:
- Main background: #06080f (near-black navy)
- Panels/cards: #0c1220 / #101a2c
- Primary accent: #00e5ff (neon cyan)
- Secondary accent: #ff2d78 (hot magenta)
- Status colours: neon green / amber / red
- Typography: JetBrains Mono for headings/labels, DejaVu Sans for body
"""

from __future__ import annotations

from typing import Optional

import customtkinter as ctk
import tkinter as tk
import tkinter.font as tkfont

from ui import icons


# Font families are resolved lazily: tkfont.families() requires a Tk root,
# which does not exist yet when this module is first imported.
_MONO_FAMILY = "monospace"
_SANS_FAMILY = "sans-serif"


def _pick_font(candidates: list[str]) -> str:
    """Return the first installed font family from candidates."""
    try:
        available = set(tkfont.families())
    except (tk.TclError, RuntimeError):
        return candidates[0]
    for name in candidates:
        if name in available:
            return name
    return candidates[-1]


FONTS: dict = {}


def _ensure_fonts() -> None:
    """Populate FONTS on first use (requires a live Tk root)."""
    if FONTS:
        return
    global _MONO_FAMILY, _SANS_FAMILY
    _MONO_FAMILY = _pick_font(
        ["JetBrains Mono", "DejaVu Sans Mono", "Noto Sans Mono", "monospace"]
    )
    _SANS_FAMILY = _pick_font(["DejaVu Sans", "Noto Sans", "sans-serif"])
    FONTS.update({
        "heading": (_MONO_FAMILY, 25, "bold"),
        "subheading": (_MONO_FAMILY, 15, "bold"),
        "title": (_MONO_FAMILY, 14, "bold"),
        "body": (_SANS_FAMILY, 13),
        "small": (_SANS_FAMILY, 11),
        "caption": (_MONO_FAMILY, 10),
        "button": (_MONO_FAMILY, 12, "bold"),
        "label": (_MONO_FAMILY, 11, "bold"),
        "stat_value": (_MONO_FAMILY, 30, "bold"),
    })


def apply_theme() -> None:
    """Apply the dark appearance and default colour theme."""
    _ensure_fonts()
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

COLOURS = {
    "bg": "#06080f",
    "bg_secondary": "#0a0e18",
    "sidebar": "#080b13",
    "sidebar_active": "#0e2233",
    "card": "#0c1220",
    "card_hover": "#142033",
    "accent": "#00e5ff",
    "accent_hover": "#5ff7ff",
    "accent_dark": "#0e6d80",
    "accent2": "#ff2d78",
    "text": "#e8f0f8",
    "text_secondary": "#9fb0c3",
    "muted": "#5b6b80",
    "border": "#1c2b40",
    "border_glow": "#00e5ff",
    "success": "#00ffa3",
    "warning": "#ffd60a",
    "error": "#ff4d6d",
    "demo": "#ff5fd2",
    "surface": "#0a1120",
}

def card(parent, **kwargs) -> ctk.CTkFrame:
    """Create a rounded card frame with subtle neon-tinted border."""
    defaults = {
        "fg_color": COLOURS["card"],
        "corner_radius": 12,
        "border_width": 1,
        "border_color": COLOURS["border"],
    }
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def surface(parent, **kwargs) -> ctk.CTkFrame:
    """Create a slightly lighter surface frame (e.g. for modal panels)."""
    defaults = {
        "fg_color": COLOURS["surface"],
        "corner_radius": 12,
    }
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def label(parent, text: str, style: str = "body", **kwargs) -> ctk.CTkLabel:
    _ensure_fonts()
    defaults = {
        "text": text,
        "font": FONTS.get(style, FONTS["body"]),
        "text_color": COLOURS["text"],
        "anchor": "w",
        "justify": "left",
    }
    defaults.update(kwargs)
    return ctk.CTkLabel(parent, **defaults)


def _kind_style(kind: str) -> dict:
    """Button colour styles. kind: primary | ghost | danger | demo | success"""
    styles = {
        "primary": {
            "fg_color": COLOURS["accent"],
            "hover_color": COLOURS["accent_hover"],
            "text_color": "#03161c",
        },
        "ghost": {
            "fg_color": "transparent",
            "hover_color": COLOURS["card_hover"],
            "text_color": COLOURS["text"],
            "border_width": 1,
            "border_color": COLOURS["border"],
        },
        "danger": {
            "fg_color": COLOURS["error"],
            "hover_color": "#ff7089",
            "text_color": "#ffffff",
        },
        "demo": {
            "fg_color": COLOURS["accent2"],
            "hover_color": "#ff5c96",
            "text_color": "#ffffff",
        },
        "success": {
            "fg_color": COLOURS["success"],
            "hover_color": "#4dffc4",
            "text_color": "#03161c",
        },
    }
    return styles.get(kind, styles["primary"])


def button(
    parent,
    text: str,
    command=None,
    kind: str = "primary",
    width: int = 200,
    height: int = 40,
    **kwargs,
) -> ctk.CTkButton:
    """Create a styled button."""
    _ensure_fonts()
    defaults = {
        "text": text,
        "command": command,
        "width": width,
        "height": height,
        "corner_radius": 8,
        "font": FONTS["button"],
        "cursor": "hand2",
    }
    defaults.update(_kind_style(kind))
    defaults.update(kwargs)
    return ctk.CTkButton(parent, **defaults)


def icon_button(
    parent,
    text: str,
    icon: str,
    command=None,
    kind: str = "primary",
    width: int = 200,
    height: int = 40,
    compound: str = "left",
    **kwargs,
) -> ctk.CTkButton:
    """Create a button with an inline XBM icon.

    icon: name of the icon (see ui.icons.available_icons())
    compound: "left", "right", "top", or "bottom"
    """
    img = icons.icon_image(icon, size=20)
    _ensure_fonts()
    defaults = {
        "text": text,
        "command": command,
        "width": width,
        "height": height,
        "corner_radius": 8,
        "font": FONTS["button"],
        "cursor": "hand2",
        "compound": compound,
    }
    if img is not None:
        defaults["image"] = img
    defaults.update(_kind_style(kind))
    defaults.update(kwargs)
    return ctk.CTkButton(parent, **defaults)


def entry(parent, placeholder: str = "", show: Optional[str] = None, **kwargs) -> ctk.CTkEntry:
    _ensure_fonts()
    defaults = {
        "placeholder_text": placeholder,
        "show": show,
        "font": FONTS["body"],
        "corner_radius": 8,
        "border_width": 1,
        "border_color": COLOURS["border"],
        "fg_color": COLOURS["surface"],
        "text_color": COLOURS["text"],
        "placeholder_text_color": COLOURS["muted"],
        "height": 42,
    }
    defaults.update(kwargs)
    return ctk.CTkEntry(parent, **defaults)


def textbox(parent, **kwargs) -> ctk.CTkTextbox:
    _ensure_fonts()
    defaults = {
        "font": FONTS["body"],
        "corner_radius": 8,
        "border_width": 1,
        "border_color": COLOURS["border"],
        "fg_color": COLOURS["surface"],
        "text_color": COLOURS["text"],
        "scrollbar_button_color": COLOURS["accent"],
        "scrollbar_button_hover_color": COLOURS["accent_hover"],
    }
    defaults.update(kwargs)
    return ctk.CTkTextbox(parent, **defaults)


def option_menu(parent, values, command=None, **kwargs) -> ctk.CTkOptionMenu:
    _ensure_fonts()
    defaults = {
        "values": values,
        "command": command,
        "font": FONTS["body"],
        "dropdown_font": FONTS["body"],
        "corner_radius": 8,
        "button_color": COLOURS["surface"],
        "button_hover_color": COLOURS["card_hover"],
        "fg_color": COLOURS["surface"],
        "text_color": COLOURS["text"],
        "dropdown_fg_color": COLOURS["card"],
        "dropdown_text_color": COLOURS["text"],
        "height": 42,
    }
    defaults.update(kwargs)
    return ctk.CTkOptionMenu(parent, **defaults)


def switch(parent, text: str, command=None, **kwargs) -> ctk.CTkSwitch:
    _ensure_fonts()
    defaults = {
        "text": text,
        "command": command,
        "font": FONTS["body"],
        "text_color": COLOURS["text"],
        "fg_color": COLOURS["border"],
        "progress_color": COLOURS["accent"],
        "button_color": COLOURS["text"],
        "button_hover_color": COLOURS["accent"],
    }
    defaults.update(kwargs)
    return ctk.CTkSwitch(parent, **defaults)


def checkbox(parent, text: str, variable, **kwargs) -> ctk.CTkCheckBox:
    _ensure_fonts()
    defaults = {
        "text": text,
        "variable": variable,
        "onvalue": "on",
        "offvalue": "off",
        "fg_color": COLOURS["accent"],
        "hover_color": COLOURS["accent_hover"],
        "border_color": COLOURS["border"],
        "text_color": COLOURS["text"],
        "checkmark_color": "#03161c",
        "font": FONTS["small"],
        "corner_radius": 4,
    }
    defaults.update(kwargs)
    return ctk.CTkCheckBox(parent, **defaults)


class ScoreBadge(ctk.CTkFrame):
    """A small circular badge showing a score out of 10."""

    def __init__(self, parent, score: int, badge_label: str = "", size: int = 78,
                 **kwargs) -> None:
        super().__init__(
            parent,
            width=size,
            height=size,
            fg_color=COLOURS["surface"],
            corner_radius=size // 2,
            border_width=1,
            border_color=COLOURS["border"],
            **kwargs,
        )
        self.pack_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1), weight=1)

        color = COLOURS["accent"]
        try:
            s = int(score)
            if s >= 8:
                color = COLOURS["success"]
            elif s >= 6:
                color = COLOURS["warning"]
            else:
                color = COLOURS["error"]
        except (TypeError, ValueError):
            pass

        self.value_label = label(
            self,
            str(score),
            style="stat_value",
            text_color=color,
        )
        self.value_label.configure(font=(_MONO_FAMILY, max(16, size // 3), "bold"))
        self.value_label.grid(row=0, column=0)

        if badge_label:
            self.name_label = label(
                self,
                badge_label,
                style="caption",
                text_color=COLOURS["text_secondary"],
            )
            self.name_label.grid(row=1, column=0)


class StatCard(ctk.CTkFrame):
    """A dashboard statistic card with big value and label."""

    def __init__(self, parent, title: str, value: str = "0", subtext: str = "",
                 accent: str = COLOURS["accent"], **kwargs) -> None:
        super().__init__(parent, fg_color=COLOURS["card"], corner_radius=12,
                         border_width=1, border_color=COLOURS["border"], **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=1)

        self.value_label = label(self, value, style="stat_value", text_color=accent)
        self.value_label.grid(row=0, column=0, pady=(18, 2))
        self.title_label = label(self, title.upper(), style="label",
                                 text_color=COLOURS["text_secondary"])
        self.title_label.grid(row=1, column=0, pady=(0, 2))
        self.sub_label = label(self, subtext, style="caption",
                               text_color=COLOURS["muted"])
        self.sub_label.grid(row=2, column=0, pady=(0, 16))

    def set_value(self, value: str) -> None:
        self.value_label.configure(text=str(value))


class LoadingIndicator:
    """A bounded, start/stop controllable loading indicator using after()."""

    def __init__(self, label_widget: ctk.CTkLabel, base_text: str = "Loading") -> None:
        self.label = label_widget
        self.base_text = base_text
        self._running = False
        self._dots = 0
        self._after_id: Optional[str] = None

    def start(self) -> None:
        self._running = True
        self._tick()

    def stop(self, final_text: Optional[str] = None) -> None:
        self._running = False
        if self._after_id is not None:
            try:
                self.label.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if final_text is not None:
            self.label.configure(text=final_text)

    def _tick(self) -> None:
        if not self._running:
            return
        self._dots = (self._dots + 1) % 4
        self.label.configure(text=self.base_text + "." * self._dots)
        self._after_id = self.label.after(400, self._tick)
