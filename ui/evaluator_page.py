"""Idea Evaluator page."""

from __future__ import annotations

import tkinter.messagebox as messagebox

import customtkinter as ctk

from ui.theme import (
    COLOURS,
    FONTS,
    icon_button,
    card,
    label,
    textbox,
    LoadingIndicator,
    ScoreBadge,
)


class EvaluatorPage(ctk.CTkFrame):
    """Evaluate an existing project idea using Groq AI."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_input()
        self._build_action()
        self._build_results()
        self._build_status()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
        label(header, "Idea Evaluator", style="heading").pack(anchor="w")
        label(
            header,
            "Paste your project idea and get an honest evaluation with scores and improvements.",
            style="body",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(8, 0))

    def _build_input(self) -> None:
        box = card(self)
        box.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 12))
        box.grid_columnconfigure(0, weight=1)
        box.grid_rowconfigure(1, weight=1)

        label(box, "Your Project Idea", style="label").grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 8)
        )
        self.idea_text = textbox(box, height=200)
        self.idea_text.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 16))
        label(
            box,
            "Describe what your project does, who it's for and what makes it different.",
            style="small",
            text_color=COLOURS["text_secondary"],
        ).grid(row=2, column=0, sticky="w", padx=20, pady=(0, 16))

    def _build_action(self) -> None:
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 12))
        bar.grid_columnconfigure(0, weight=1)

        self.eval_btn = icon_button(
            bar,
            text="Evaluate Idea",
            icon="evaluate",
            command=self._on_evaluate,
            kind="primary",
            width=240,
            height=48,
            compound="left",
        )
        self.eval_btn.pack()

        self.demo_btn = icon_button(
            bar,
            text="Use Demo Evaluation",
            icon="dashboard",
            command=self._on_demo,
            kind="demo",
            width=240,
            height=42,
            compound="left",
        )
        self.demo_btn.pack(pady=(12, 0))

    def _build_results(self) -> None:
        self.results_frame = card(self)
        self.results_frame.grid(row=3, column=0, sticky="nsew", padx=28, pady=(0, 12))
        self.results_frame.grid_columnconfigure(0, weight=1)
        self.results_frame.grid_rowconfigure(1, weight=1)

        label(self.results_frame, "Evaluation Results", style="subheading").grid(
            row=0, column=0, sticky="w", padx=20, pady=(16, 10)
        )
        self.results_scroll = ctk.CTkScrollableFrame(self.results_frame, fg_color="transparent")
        self.results_scroll.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 18))
        self.results_scroll.grid_columnconfigure(0, weight=1)
        self.empty = label(
            self.results_scroll,
            "Run an evaluation to see scores and suggestions.",
            style="small",
            text_color=COLOURS["text_secondary"],
        )
        self.empty.pack(anchor="w", pady=24)

    def _build_status(self) -> None:
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.grid(row=4, column=0, sticky="ew", padx=28, pady=(0, 22))
        self.status_label = label(self.status_frame, "", style="small",
                                  text_color=COLOURS["text_secondary"])
        self.status_label.pack(anchor="w")
        self.loading_label = label(self.status_frame, "", style="small",
                                   text_color=COLOURS["accent"])
        self.loading_label.pack(anchor="w", pady=(6, 0))
        self.loading = LoadingIndicator(self.loading_label)

    # ------------------------------------------------------------------ actions
    def _validate(self) -> str | None:
        idea = self.idea_text.get("1.0", "end").strip()
        if not idea:
            return "Please paste a project idea to evaluate."
        if len(idea) < 20:
            return "Please provide a more detailed idea (at least 20 characters)."
        return None

    def _set_loading(self, loading: bool) -> None:
        self.eval_btn.configure(state="disabled" if loading else "normal")
        self.demo_btn.configure(state="disabled" if loading else "normal")
        if loading:
            self.loading.start()
        else:
            self.loading.stop()

    def _on_evaluate(self) -> None:
        error = self._validate()
        if error:
            messagebox.showerror("Validation Error", error, parent=self)
            return
        idea = self.idea_text.get("1.0", "end").strip()
        self._set_loading(True)
        self.status_label.configure(text="Evaluating with Groq AI\u2026")
        self.app.generator.groq.run_async(
            lambda: self.app.evaluator.evaluate(idea, use_demo=False),
            on_success=self._on_evaluated,
            on_error=self._on_error,
            root=self,
        )

    def _on_demo(self) -> None:
        self._set_loading(True)
        self.status_label.configure(text="Loading demo evaluation\u2026")
        self.app.generator.groq.run_async(
            lambda: self.app.evaluator.evaluate("demo", use_demo=True),
            on_success=self._on_evaluated,
            on_error=self._on_error,
            root=self,
        )

    def _on_evaluated(self, result: dict) -> None:
        self._set_loading(False)
        self.status_label.configure(text="Evaluation complete.", text_color=COLOURS["success"])
        self._render_results(result)

    def _on_error(self, message: str) -> None:
        self._set_loading(False)
        self.status_label.configure(text="Evaluation failed.", text_color=COLOURS["error"])
        messagebox.showerror("Evaluation Failed", message, parent=self)

    def _render_results(self, result: dict) -> None:
        for widget in self.results_scroll.winfo_children():
            widget.destroy()
        self.empty.pack_forget()

        score_keys = [
            ("originality", "Originality"),
            ("problem_relevance", "Problem Relevance"),
            ("innovation", "Innovation"),
            ("technical_feasibility", "Technical Feasibility"),
            ("real_world_usefulness", "Real-World Usefulness"),
            ("demo_potential", "Demo Potential"),
            ("hackathon_suitability", "Hackathon Suitability"),
        ]

        # Scores grid
        scores_row = ctk.CTkFrame(self.results_scroll, fg_color="transparent")
        scores_row.pack(fill="x", pady=(0, 16))
        for i in range(4):
            scores_row.grid_columnconfigure(i, weight=1)
        for i, (key, label_text) in enumerate(score_keys):
            obj = result.get(key, {})
            score = obj.get("score", "N/A")
            expl = obj.get("explanation", "")
            col = i % 4
            group = i // 4
            badge = ScoreBadge(scores_row, score, label_text, size=72)
            badge.grid(row=group * 2, column=col, padx=6, pady=6, sticky="nsew")
            expl_lbl = label(
                scores_row,
                expl,
                style="caption",
                text_color=COLOURS["text_secondary"],
            )
            expl_lbl.grid(row=group * 2 + 1, column=col, padx=6, pady=(0, 10), sticky="ew")
            expl_lbl.configure(wraplength=160, justify="center")

        # Text sections
        sections = [
            ("Suggested Improvements", result.get("suggested_improvements", [])),
            ("Missing Features", result.get("missing_features", [])),
            ("Weaknesses", result.get("weaknesses", [])),
            ("Differentiation Opportunities", result.get("differentiation_opportunities", [])),
        ]
        for title, items in sections:
            box = card(self.results_scroll)
            box.pack(fill="x", pady=7, padx=2)
            box.grid_columnconfigure(0, weight=1)
            label(box, title, style="label", text_color=COLOURS["accent"]).pack(
                anchor="w", padx=16, pady=(12, 6)
            )
            text = "\n".join(f"\u2022 {item}" for item in items) if items else "Not specified"
            label(box, text, style="body", text_color=COLOURS["text"]).pack(
                anchor="w", padx=16, pady=(0, 14)
            )

        pitch = result.get("improved_project_pitch", "")
        if pitch:
            box = card(self.results_scroll)
            box.pack(fill="x", pady=7, padx=2)
            box.grid_columnconfigure(0, weight=1)
            label(box, "Improved Project Pitch", style="label",
                  text_color=COLOURS["accent"]).pack(anchor="w", padx=16, pady=(12, 6))
            label(box, pitch, style="body", text_color=COLOURS["text"]).pack(
                anchor="w", padx=16, pady=(0, 14)
            )

        note = label(
            self.results_scroll,
            "Note: AI scores are guidance only and do not predict actual hackathon results.",
            style="small",
            text_color=COLOURS["muted"],
        )
        note.pack(anchor="w", pady=(12, 0))
        note.configure(wraplength=700, justify="left")
