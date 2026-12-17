"""Generated results page: displays problem cards with actions."""

from __future__ import annotations

import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox

import customtkinter as ctk

from ui.theme import (
    COLOURS,
    FONTS,
    button,
    icon_button,
    card,
    label,
    LoadingIndicator,
    ScoreBadge,
)
from app.exporter import Exporter


class ResultsPage(ctk.CTkFrame):
    """Display generated problems in cards with working action buttons."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app
        self.problems: list[dict] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_list()
        self._build_status()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
        header.grid_columnconfigure(1, weight=1)
        label(header, "Generated Problems", style="heading").pack(side="left")
        self.count_label = label(header, "", style="small",
                                 text_color=COLOURS["text_secondary"])
        self.count_label.pack(side="right")

    def _build_list(self) -> None:
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 10))
        self.scroll.grid_columnconfigure(0, weight=1)
        self.empty_label = label(
            self.scroll,
            "No problems generated yet. Go to Generate Problems to create some.",
            style="body",
            text_color=COLOURS["text_secondary"],
        )
        self.empty_label.pack(anchor="w", pady=24)

    def _build_status(self) -> None:
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 22))
        self.status_label = label(self.status_frame, "", style="small",
                                  text_color=COLOURS["text_secondary"])
        self.status_label.pack(anchor="w")
        self.loading_label = label(self.status_frame, "", style="small",
                                   text_color=COLOURS["accent"])
        self.loading_label.pack(anchor="w", pady=(6, 0))
        self.loading = LoadingIndicator(self.loading_label)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def show_problems(self, problems: list[dict]) -> None:
        self.problems = list(problems)
        self.count_label.configure(text=f"{len(problems)} problem(s)")
        self.empty_label.pack_forget()
        for widget in self.scroll.winfo_children():
            widget.destroy()
        for problem in self.problems:
            self._add_card(problem)

    def _add_card(self, problem: dict) -> None:
        card_frame = card(self.scroll)
        card_frame.pack(fill="x", pady=7, padx=2)
        card_frame.grid_columnconfigure(0, weight=1)
        card_frame.grid_columnconfigure(1, weight=0)

        # Left: title + meta + description preview
        left = ctk.CTkFrame(card_frame, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=18, pady=14)
        left.grid_columnconfigure(0, weight=1)

        tag = "[DEMO DATA]" if problem.get("is_demo") else "[GROQ AI]"
        tag_color = COLOURS["demo"] if problem.get("is_demo") else COLOURS["accent"]
        label(left, tag, style="caption", text_color=tag_color).pack(anchor="w")
        label(left, problem.get("title", "Untitled"), style="title").pack(
            anchor="w", pady=(4, 2)
        )
        meta = f"{problem.get('category', 'General')}  \u00b7  {problem.get('difficulty', 'N/A')}"
        label(left, meta, style="small", text_color=COLOURS["text_secondary"]).pack(
            anchor="w"
        )

        # Short preview of problem statement
        statement = problem.get("problem_statement", "")
        preview = statement[:140] + ("\u2026" if len(statement) > 140 else "")
        if preview:
            lbl = label(left, preview, style="body", text_color=COLOURS["text_secondary"])
            lbl.pack(anchor="w", pady=(8, 0))
            lbl.configure(wraplength=520, justify="left")

        # Scores row
        scores = problem.get("scores", {})
        score_keys = [
            ("Innovation Score", "Innovation"),
            ("Feasibility Score", "Feasibility"),
            ("Impact Score", "Impact"),
            ("Hackathon Suitability", "Suitability"),
        ]
        scores_row = ctk.CTkFrame(left, fg_color="transparent")
        scores_row.pack(fill="x", pady=(12, 0))
        explanations = problem.get("score_explanations", {}) or {}
        for i, (key, label_text) in enumerate(score_keys):
            value = "N/A"
            if scores and key in scores:
                value = str(scores[key])
            elif problem.get("scores") and key in problem.get("scores", {}):
                value = str(problem["scores"][key])
            badge = ScoreBadge(scores_row, value, label_text, size=64)
            badge.pack(side="left", padx=(0, 10))
            expl = explanations.get(key, "")
            if expl:
                small = label(left, f"{label_text}: {expl}", style="caption",
                              text_color=COLOURS["muted"])
                small.pack(anchor="w", pady=(1, 0))

        # Right: action buttons stacked
        right = ctk.CTkFrame(card_frame, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=14)

        icon_button(
            right, "Save", "save",
            command=lambda p=problem: self._save_problem(p),
            kind="ghost", width=88, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Copy", "copy",
            command=lambda p=problem: self._copy_problem(p),
            kind="ghost", width=88, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Export MD", "save",
            command=lambda p=problem: self._export(p, "md"),
            kind="ghost", width=88, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Export TXT", "save",
            command=lambda p=problem: self._export(p, "txt"),
            kind="ghost", width=88, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Blueprint", "blueprint",
            command=lambda p=problem: self._blueprint(p),
            kind="primary", width=100, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Details", "about",
            command=lambda p=problem: self._show_details(p),
            kind="ghost", width=88, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)

    # ------------------------------------------------------------------ actions
    def _save_problem(self, problem: dict) -> None:
        try:
            pid = self.app.generator.save(problem)
            self.app.dashboard.refresh()
            messagebox.showinfo("Saved", f"Problem saved (ID {pid}).", parent=self)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Save Failed", str(exc), parent=self)

    def _copy_problem(self, problem: dict) -> None:
        text = Exporter.build_markdown(problem, problem.get("scores"))
        ok = Exporter.copy_to_clipboard(self, text)
        if ok:
            self.status_label.configure(text="Copied to clipboard.",
                                        text_color=COLOURS["success"])

    def _export(self, problem: dict, fmt: str) -> None:
        try:
            if fmt == "md":
                path = Exporter.export_markdown(self, problem, problem.get("scores"))
            else:
                path = Exporter.export_txt(self, problem, problem.get("scores"))
            if path:
                self.status_label.configure(text=f"Exported to {path}",
                                            text_color=COLOURS["success"])
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Export Failed", str(exc), parent=self)

    def _blueprint(self, problem: dict) -> None:
        self._set_loading(True)
        self.app.evaluator_or_generator_blueprint(
            problem,
            on_success=self._on_blueprint,
            on_error=self._on_error,
        )

    def _on_blueprint(self, blueprint: dict) -> None:
        self._set_loading(False)
        BlueprintDialog(self, self.app, blueprint)

    def _on_error(self, message: str) -> None:
        self._set_loading(False)
        messagebox.showerror("Request Failed", message, parent=self)

    def _show_details(self, problem: dict) -> None:
        ProblemDetailDialog(self, self.app, problem)

    def _set_loading(self, loading: bool) -> None:
        if loading:
            self.loading.start()
        else:
            self.loading.stop()


class BlueprintDialog(ctk.CTkToplevel):
    """Modal showing the solution blueprint."""

    def __init__(self, parent, app, blueprint: dict) -> None:
        super().__init__(parent)
        self.app = app
        self.title("Solution Blueprint")
        self.geometry("850x700")
        self.configure(fg_color=COLOURS["bg"])
        self.transient(parent)
        self.grab_set()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        label(self, "Solution Blueprint", style="heading").grid(
            row=0, column=0, sticky="w", padx=24, pady=(20, 10)
        )

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(0, 12))
        self.scroll.grid_columnconfigure(0, weight=1)

        sections = [
            ("Architecture", blueprint.get("architecture", "Not specified")),
            ("Frontend Components", blueprint.get("frontend_components", [])),
            ("Backend Architecture", blueprint.get("backend_architecture", "Not specified")),
            ("Database Schema", blueprint.get("database_schema", [])),
            ("API Requirements", blueprint.get("api_requirements", [])),
            ("AI Integration", blueprint.get("ai_integration", "Not specified")),
            ("Main Features", blueprint.get("main_features", [])),
            ("Development Milestones", blueprint.get("development_milestones", [])),
            ("MVP Scope", blueprint.get("mvp_scope", [])),
            ("Deployment Strategy", blueprint.get("deployment_strategy", "Not specified")),
        ]
        for title, content in sections:
            box = card(self.scroll)
            box.pack(fill="x", pady=6, padx=2)
            box.grid_columnconfigure(0, weight=1)
            label(box, title, style="label", text_color=COLOURS["accent"]).pack(
                anchor="w", padx=16, pady=(12, 6)
            )
            if isinstance(content, list):
                text = "\n".join(f"\u2022 {item}" for item in content) if content else "Not specified"
            else:
                text = str(content) if content else "Not specified"
            lbl = label(box, text, style="body", text_color=COLOURS["text"])
            lbl.pack(anchor="w", padx=16, pady=(0, 14))
            lbl.configure(wraplength=780, justify="left")

        button(self, "Close", command=self.destroy, kind="ghost", width=110).grid(
            row=2, column=0, sticky="e", padx=24, pady=(0, 20)
        )


class ProblemDetailDialog(ctk.CTkToplevel):
    """Modal showing full problem details."""

    def __init__(self, parent, app, problem: dict) -> None:
        super().__init__(parent)
        self.app = app
        self.title("Problem Details")
        self.geometry("880x760")
        self.configure(fg_color=COLOURS["bg"])
        self.transient(parent)
        self.grab_set()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        label(self, problem.get("title", "Untitled"), style="heading").grid(
            row=0, column=0, sticky="w", padx=24, pady=(20, 2)
        )
        meta = f"{problem.get('category', 'General')}  \u00b7  {problem.get('difficulty', 'N/A')}"
        label(self, meta, style="small", text_color=COLOURS["text_secondary"]).grid(
            row=0, column=0, sticky="e", padx=24, pady=(20, 2)
        )

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=24, pady=(12, 12))
        self.scroll.grid_columnconfigure(0, weight=1)

        fields = [
            ("Background", problem.get("background", "")),
            ("Problem Statement", problem.get("problem_statement", "")),
            ("Target Audience", problem.get("target_audience", "")),
            ("Why It Matters", problem.get("why_it_matters", "")),
            ("Existing Limitations", problem.get("existing_limitations", "")),
            ("Proposed Solution", problem.get("proposed_solution", "")),
            ("Expected Impact", problem.get("expected_impact", "")),
        ]
        for title, content in fields:
            box = card(self.scroll)
            box.pack(fill="x", pady=6, padx=2)
            box.grid_columnconfigure(0, weight=1)
            label(box, title, style="label", text_color=COLOURS["accent"]).pack(
                anchor="w", padx=16, pady=(12, 6)
            )
            label(box, content or "Not specified", style="body",
                  text_color=COLOURS["text"]).pack(anchor="w", padx=16, pady=(0, 14))

        button(self, "Close", command=self.destroy, kind="ghost", width=110).grid(
            row=2, column=0, sticky="e", padx=24, pady=(0, 20)
        )
