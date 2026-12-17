"""Saved Problems page: browse, search, delete and view saved problems."""

from __future__ import annotations

import tkinter.messagebox as messagebox

import customtkinter as ctk

from ui.theme import COLOURS, FONTS, icon_button, card, entry, label
from ui.results_page import ProblemDetailDialog


class SavedPage(ctk.CTkFrame):
    """List of saved problems with search, delete and detail view."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_search()
        self._build_list()
        self._build_status()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
        header.grid_columnconfigure(1, weight=1)
        label(header, "Saved Problems", style="heading").pack(side="left")
        self.count_label = label(header, "", style="small",
                                 text_color=COLOURS["text_secondary"])
        self.count_label.pack(side="right")

    def _build_search(self) -> None:
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, sticky="ew", padx=28, pady=(0, 12))
        bar.grid_columnconfigure(0, weight=1)
        label(bar, "Search", style="small", text_color=COLOURS["text_secondary"]).pack(
            side="left", padx=(0, 10)
        )
        self.search_entry = entry(bar, placeholder="Search by title or category\u2026")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda _e: self._on_search())
        icon_button(bar, "Clear", "search", command=self._clear_search, kind="ghost",
                   width=80, height=34, compound="left").pack(side="left")

    def _build_list(self) -> None:
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=28, pady=(0, 12))
        self.scroll.grid_columnconfigure(0, weight=1)
        self.empty = label(
            self.scroll,
            "No saved problems yet. Generate a problem and click Save.",
            style="small",
            text_color=COLOURS["text_secondary"],
        )
        self.empty.pack(anchor="w", pady=24)

    def _build_status(self) -> None:
        self.status_label = label(self, "", style="small",
                                  text_color=COLOURS["text_secondary"])
        self.status_label.grid(row=3, column=0, sticky="w", padx=28, pady=(0, 22))

    def refresh(self) -> None:
        self._on_search()

    def _on_search(self) -> None:
        query = self.search_entry.get().strip() or None
        problems = self.app.db.list_problems(search=query, limit=100)
        self.count_label.configure(text=f"{len(problems)} saved")
        self.empty.pack_forget()
        for widget in self.scroll.winfo_children():
            widget.destroy()
        if not problems:
            self.empty.pack(anchor="w", pady=24)
            return
        for problem in problems:
            self._add_row(problem)

    def _add_row(self, problem: dict) -> None:
        row = card(self.scroll)
        row.pack(fill="x", pady=6, padx=2)
        row.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(row, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=18, pady=12)
        left.grid_columnconfigure(0, weight=1)

        tag = "[DEMO]" if problem.get("is_demo") else "[AI]"
        tag_color = COLOURS["demo"] if problem.get("is_demo") else COLOURS["accent"]
        label(left, tag, style="caption", text_color=tag_color).pack(anchor="w")
        label(left, problem.get("title", "Untitled"), style="title").pack(
            anchor="w", pady=(4, 2)
        )
        meta = f"{problem.get('category', 'General')}  \u00b7  {problem.get('difficulty', 'N/A')}"
        label(left, meta, style="small", text_color=COLOURS["text_secondary"]).pack(
            anchor="w"
        )
        created = problem.get("created_at", "")
        if created:
            label(left, f"Saved {created[:10]}", style="small",
                  text_color=COLOURS["muted"]).pack(anchor="w")

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e", padx=18, pady=12)
        icon_button(
            right, "View", "about",
            command=lambda p=problem: self._view(p),
            kind="ghost", width=80, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)
        icon_button(
            right, "Delete", "delete",
            command=lambda p=problem: self._delete(p),
            kind="danger", width=80, height=34, compound="left",
        ).pack(side="top", anchor="e", pady=2)

    def _clear_search(self) -> None:
        self.search_entry.delete(0, "end")
        self._on_search()

    def _view(self, problem: dict) -> None:
        ProblemDetailDialog(self, self.app, problem)

    def _delete(self, problem: dict) -> None:
        confirm = messagebox.askyesno(
            "Delete Problem",
            f'Delete "{problem.get("title", "Untitled")}"?',
            parent=self,
        )
        if not confirm:
            return
        try:
            self.app.db.delete_problem(int(problem["id"]))
            self.status_label.configure(text="Deleted.", text_color=COLOURS["success"])
            self.refresh()
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Delete Failed", str(exc), parent=self)
