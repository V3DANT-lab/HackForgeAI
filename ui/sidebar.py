"""Left sidebar navigation for HackForge AI."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from ui.theme import COLOURS, FONTS, card, icon_button, label

NAV_ITEMS = [
    ("dashboard", "Dashboard", "dashboard"),
    ("generate", "Generate Problems", "generate"),
    ("evaluate", "Idea Evaluator", "evaluate"),
    ("saved", "Saved Problems", "saved"),
    ("tips", "Winning Tips", "tips"),
    ("settings", "Settings", "settings"),
    ("about", "About", "about"),
]


class Sidebar(ctk.CTkFrame):
    """Permanent left sidebar with navigation."""

    def __init__(
        self,
        parent,
        on_navigate: Callable[[str], None],
        active_page: str = "dashboard",
        **kwargs,
    ) -> None:
        super().__init__(parent, fg_color=COLOURS["sidebar"], width=250, **kwargs)
        self.on_navigate = on_navigate
        self.active_page = active_page
        self.buttons: dict[str, ctk.CTkButton] = {}
        self.indicators: dict[str, ctk.CTkFrame] = {}

        self.grid_rowconfigure(1, weight=1)
        self.grid_propagate(False)

        self._build_header()
        self._build_nav()
        self._build_footer()
        self._refresh_states()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=22, pady=(24, 14))
        header.grid_columnconfigure(0, weight=1)

        prompt = label(
            header,
            "hackforge@ai",
            style="caption",
            text_color=COLOURS["muted"],
        )
        prompt.pack(anchor="w")

        app_label = label(
            header,
            "HACKFORGE",
            style="heading",
            text_color=COLOURS["accent"],
        )
        app_label.pack(anchor="w", pady=(2, 0))

        sub = label(
            header,
            "// AI //",
            style="caption",
            text_color=COLOURS["text_secondary"],
        )
        sub.pack(anchor="w", pady=(4, 10))

        # Thin neon divider
        divider = ctk.CTkFrame(header, height=1, fg_color=COLOURS["border"])
        divider.pack(fill="x")

    def _build_nav(self) -> None:
        nav = ctk.CTkFrame(self, fg_color="transparent")
        nav.grid(row=1, column=0, sticky="nsew", padx=14, pady=(10, 0))

        for key, title, icon in NAV_ITEMS:
            is_active = key == self.active_page
            row = ctk.CTkFrame(nav, fg_color="transparent")
            row.pack(fill="x", pady=2)

            # Left indicator bar shown only on the active item
            bar = ctk.CTkFrame(
                row,
                width=3,
                fg_color=COLOURS["accent"] if is_active else "transparent",
                corner_radius=2,
            )
            bar.pack(side="left", fill="y", padx=(0, 8), pady=4)
            self.indicators[key] = bar

            btn = icon_button(
                row,
                text=title,
                icon=icon,
                command=lambda k=key: self._select(k),
                kind="primary" if is_active else "ghost",
                width=204,
                height=42,
                compound="left",
            )
            btn.pack(side="left", fill="x", expand=True, pady=2)
            self.buttons[key] = btn

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=22, pady=20)
        version = label(
            footer,
            "v1.0.0 // offline-ready",
            style="caption",
            text_color=COLOURS["muted"],
        )
        version.pack(anchor="w")
        status = label(
            footer,
            ">_ system: online",
            style="caption",
            text_color=COLOURS["accent"],
        )
        status.pack(anchor="w", pady=(4, 0))

    def _select(self, key: str) -> None:
        if key == self.active_page:
            return
        self.active_page = key
        self._refresh_states()
        self.on_navigate(key)

    def set_active(self, key: str) -> None:
        """Programmatically set the active page without triggering nav."""
        if key == self.active_page:
            return
        self.active_page = key
        self._refresh_states()

    def _refresh_states(self) -> None:
        for key, btn in self.buttons.items():
            is_active = key == self.active_page
            btn.configure(
                fg_color=COLOURS["sidebar_active"] if is_active else "transparent",
                hover_color=COLOURS["card_hover"],
                text_color=COLOURS["accent"] if is_active else COLOURS["text"],
                border_width=1,
                border_color=COLOURS["accent_dark"] if is_active else COLOURS["border"],
            )
            self.indicators[key].configure(
                fg_color=COLOURS["accent"] if is_active else "transparent"
            )
