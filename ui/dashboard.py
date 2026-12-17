"""Dashboard page for HackForge AI."""

from __future__ import annotations

import customtkinter as ctk

from ui.theme import COLOURS, FONTS, icon_button, card, label, LoadingIndicator, StatCard


class Dashboard(ctk.CTkFrame):
    """Dashboard showing statistics, quick actions and recent problems."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_stats()
        self._build_actions()
        self._build_recent()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=3, sticky="ew", padx=30, pady=(26, 14))
        header.grid_columnconfigure(0, weight=1)

        label(
            header,
            "Turn Ideas Into Winning Projects.",
            style="heading",
        ).pack(anchor="w")
        label(
            header,
            "Your AI-powered hackathon innovation workspace.",
            style="body",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(8, 0))

        # Welcome section — terminal-style panel
        welcome = card(
            header,
            height=96,
            fg_color=COLOURS["surface"],
            border_color=COLOURS["accent_dark"],
        )
        welcome.pack(fill="x", pady=(20, 0))
        welcome.pack_propagate(False)
        welcome.grid_columnconfigure(0, weight=1)
        welcome.grid_rowconfigure(0, weight=1)
        inner = ctk.CTkFrame(welcome, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")
        label(
            inner,
            "> welcome_to_hackforge.exe",
            style="subheading",
            text_color=COLOURS["accent"],
        ).pack(anchor="w")
        label(
            inner,
            "generate problems // evaluate ideas // save concepts",
            style="small",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(6, 0))

    def _stat_card(self, column, title, value, subtext, accent) -> StatCard:
        c = StatCard(self, title=title, value=value, subtext=subtext, accent=accent)
        c.grid(row=1, column=column, sticky="nsew", padx=12, pady=12)
        return c

    def _build_stats(self) -> None:
        self.total_card = self._stat_card(
            0, "Total Problems Generated", "0", "Stored in SQLite", COLOURS["accent"]
        )
        self.saved_card = self._stat_card(
            1, "Saved Problems", "0", "Persisted locally", COLOURS["demo"]
        )
        self.eval_card = self._stat_card(
            2, "Ideas Evaluated", "0", "Idea Evaluator", COLOURS["warning"]
        )

        # API connection status card
        self.api_card = card(self, height=116)
        self.api_card.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=12, pady=12)
        self.api_card.grid_propagate(False)
        self.api_card.grid_columnconfigure(0, weight=1)
        inner = ctk.CTkFrame(self.api_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=16)
        inner.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)
        label(top, "Groq API Connection", style="label").pack(side="left")
        self.api_status = label(
            top,
            "Not configured",
            style="body",
            text_color=COLOURS["error"],
        )
        self.api_status.pack(side="right")

        self.api_btn = icon_button(
            inner,
            text="Open Settings",
            icon="settings",
            command=self.app.open_settings,
            kind="ghost",
            width=130,
            height=34,
            compound="left",
        )
        inner.grid_rowconfigure(1, weight=1)
        self.api_btn.grid(row=1, column=0, sticky="e", pady=(12, 0))

    def _build_actions(self) -> None:
        actions = card(self, height=120)
        actions.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=12, pady=12)
        actions.grid_propagate(False)
        actions.grid_columnconfigure(0, weight=1)
        inner = ctk.CTkFrame(actions, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")
        label(inner, "Start generating", style="subheading").pack(pady=(0, 10))
        icon_button(
            inner,
            text="Generate New Problem",
            icon="generate",
            command=self.app.go_generate,
            kind="primary",
            width=250,
            height=48,
            compound="left",
        ).pack()

    def _build_recent(self) -> None:
        self.recent_frame = card(self)
        self.recent_frame.grid(row=4, column=0, columnspan=3, sticky="nsew", padx=12, pady=(12, 26))
        self.recent_frame.grid_rowconfigure(1, weight=1)
        self.recent_frame.grid_columnconfigure(0, weight=1)

        header_bar = ctk.CTkFrame(self.recent_frame, fg_color="transparent")
        header_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 10))
        label(header_bar, "Recent Generated Problems", style="subheading").pack(side="left")

        self.recent_list = ctk.CTkScrollableFrame(
            self.recent_frame,
            fg_color="transparent",
        )
        self.recent_list.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.recent_list.grid_columnconfigure(0, weight=1)

        self.refresh()

    def refresh(self) -> None:
        """Refresh statistics and recent problems from the database."""
        db = self.app.db
        total = db.count_problems()
        saved = total  # all saved problems live in the same table

        self.total_card.set_value(str(total))
        self.saved_card.set_value(str(saved))
        self.eval_card.set_value(str(db.count_evaluations()))

        # API status
        settings = self.app.settings
        groq = self.app.groq
        if settings.is_demo_mode() or not settings.has_api_key():
            self.api_status.configure(text="Demo mode (no API key)", text_color=COLOURS["warning"])
            self.api_btn.configure(text="Open Settings")
        elif groq.is_configured():
            self.api_status.configure(text="Connected", text_color=COLOURS["success"])
            self.api_btn.configure(text="Test Connection", command=self.app.test_api_connection)
        else:
            self.api_status.configure(text="Not connected", text_color=COLOURS["error"])
            self.api_btn.configure(text="Open Settings", command=self.app.open_settings)

        # Recent list
        for widget in self.recent_list.winfo_children():
            widget.destroy()
        recent = db.recent_problems(limit=6)
        if not recent:
            label(
                self.recent_list,
                "No problems generated yet.",
                style="small",
                text_color=COLOURS["muted"],
            ).pack(anchor="w", pady=8)
            return
        for item in recent:
            row = ctk.CTkFrame(
                self.recent_list,
                fg_color=COLOURS["surface"],
                corner_radius=8,
                border_width=1,
                border_color=COLOURS["border"],
            )
            row.pack(fill="x", pady=5)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=14, pady=10)
            label(info, item["title"], style="body").pack(anchor="w")
            label(
                info,
                f"{item['category']}  \u00b7  {item['difficulty']}",
                style="small",
                text_color=COLOURS["text_secondary"],
            ).pack(anchor="w")
            tag = "[DEMO]" if item.get("is_demo") else "[AI]"
            tag_color = COLOURS["demo"] if item.get("is_demo") else COLOURS["accent"]
            label(row, tag, style="caption", text_color=tag_color).pack(
                side="right", padx=14, pady=10
            )
