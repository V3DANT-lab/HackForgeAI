"""Problem Statement Generator page."""

from __future__ import annotations

import tkinter.messagebox as messagebox

import customtkinter as ctk

from ui.theme import (
    COLOURS,
    FONTS,
    icon_button,
    card,
    entry,
    label,
    option_menu,
    textbox,
    LoadingIndicator,
    checkbox,
)

THEMES = [
    "Artificial Intelligence",
    "Machine Learning",
    "Healthcare",
    "Education",
    "FinTech",
    "Cybersecurity",
    "Agriculture",
    "Climate Change",
    "Smart Cities",
    "Social Impact",
    "Open Innovation",
    "Custom Theme",
]

DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]
DURATIONS = ["6 hours", "12 hours", "24 hours", "48 hours", "72 hours"]
TEAM_SIZES = ["Solo", "2 members", "3 members", "4 members", "5+ members"]
TECHNOLOGIES = [
    "Python",
    "JavaScript",
    "React",
    "Node.js",
    "Flutter",
    "AI/ML",
    "Computer Vision",
    "IoT",
    "Open Source",
    "No Preference",
]
COUNTS = ["1", "3", "5"]


class GeneratorPage(ctk.CTkFrame):
    """Generator form for creating hackathon problem statements."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.tech_vars: dict[str, ctk.StringVar] = {}

        # Scrollable container so everything fits on small screens
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=28, pady=20)
        self.scroll.grid_columnconfigure(0, weight=1)

        self._build_header()
        self._build_form()
        self._build_action_bar()
        self._build_status()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self.scroll, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        label(header, "Generate Problem Statements", style="heading").pack(anchor="w")
        label(
            header,
            "Configure your constraints and generate original challenges — works offline, Groq optional.",
            style="body",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(8, 0))

    def _labeled(self, row, text, widget, pady=(0, 12)):
        lbl = label(self.scroll, text, style="label")
        lbl.grid(row=row, column=0, sticky="w", pady=pady)
        widget.grid(row=row + 1, column=0, sticky="ew", pady=(0, pady[1]))
        return widget

    def _build_form(self) -> None:
        form = card(self.scroll)
        form.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        inner = ctk.CTkFrame(form, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=22)
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_columnconfigure(1, weight=1)

        r = 0
        # Hackathon Theme
        label(inner, "Hackathon Theme", style="label").grid(
            row=r, column=0, sticky="w", pady=(0, 6)
        )
        self.theme_menu = option_menu(inner, THEMES, command=self._on_theme_change)
        self.theme_menu.grid(row=r + 1, column=0, sticky="ew", padx=(0, 10), pady=(0, 16))

        # Custom theme entry (hidden by default)
        self.custom_theme_entry = entry(inner, placeholder="Enter custom theme")
        self.custom_theme_entry.grid(row=r + 1, column=1, sticky="ew", pady=(0, 16))
        self.custom_theme_entry.grid_remove()

        # Difficulty
        label(inner, "Difficulty", style="label").grid(
            row=r + 2, column=0, sticky="w", pady=(0, 6)
        )
        self.diff_menu = option_menu(inner, DIFFICULTIES)
        self.diff_menu.grid(row=r + 3, column=0, sticky="ew", padx=(0, 10), pady=(0, 16))

        # Duration
        label(inner, "Hackathon Duration", style="label").grid(
            row=r + 2, column=1, sticky="w", pady=(0, 6)
        )
        self.dur_menu = option_menu(inner, DURATIONS)
        self.dur_menu.grid(row=r + 3, column=1, sticky="ew", pady=(0, 16))

        # Team Size
        label(inner, "Team Size", style="label").grid(
            row=r + 4, column=0, sticky="w", pady=(0, 6)
        )
        self.team_menu = option_menu(inner, TEAM_SIZES)
        self.team_menu.grid(row=r + 5, column=0, sticky="ew", padx=(0, 10), pady=(0, 16))

        # Number of problems
        label(inner, "Number of Problems", style="label").grid(
            row=r + 4, column=1, sticky="w", pady=(0, 6)
        )
        self.count_menu = option_menu(inner, COUNTS)
        self.count_menu.grid(row=r + 5, column=1, sticky="ew", pady=(0, 16))

        # Preferred technologies
        label(
            inner, "Preferred Technologies", style="label"
        ).grid(row=r + 6, column=0, columnspan=2, sticky="w", pady=(0, 6))
        tech_wrap = ctk.CTkFrame(inner, fg_color="transparent")
        tech_wrap.grid(row=r + 7, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        for i in range(5):
            tech_wrap.grid_columnconfigure(i, weight=1)
        for index, tech in enumerate(TECHNOLOGIES):
            var = ctk.StringVar(value="off")
            self.tech_vars[tech] = var
            cb = checkbox(tech_wrap, tech, var)
            cb.grid(row=index // 5, column=index % 5, sticky="w", padx=(0, 12), pady=4)

        # Additional instructions
        label(
            inner, "Additional Instructions", style="label"
        ).grid(row=r + 8, column=0, columnspan=2, sticky="w", pady=(0, 6))
        self.instructions = textbox(inner, height=100)
        self.instructions.grid(row=r + 9, column=0, columnspan=2, sticky="ew", pady=(0, 0))

    def _on_theme_change(self, value) -> None:
        if value == "Custom Theme":
            self.custom_theme_entry.grid()
        else:
            self.custom_theme_entry.grid_remove()

    def _build_action_bar(self) -> None:
        bar = ctk.CTkFrame(self.scroll, fg_color="transparent")
        bar.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        bar.grid_columnconfigure(0, weight=1)

        self.generate_btn = icon_button(
            bar,
            text="Generate Problems",
            icon="generate",
            command=self._on_generate,
            kind="primary",
            width=280,
            height=52,
            compound="left",
        )
        self.generate_btn.pack()

        self.demo_btn = icon_button(
            bar,
            text="Try Demo Data",
            icon="dashboard",
            command=self._on_demo,
            kind="demo",
            width=280,
            height=44,
            compound="left",
        )
        self.demo_btn.pack(pady=(12, 0))

    def _build_status(self) -> None:
        self.status_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.status_frame.grid(row=3, column=0, sticky="ew")
        self.status_frame.grid_columnconfigure(0, weight=1)

        self.status_label = label(self.status_frame, "", style="small",
                                  text_color=COLOURS["text_secondary"])
        self.status_label.pack(anchor="w")

        self.loading_label = label(self.status_frame, "", style="small",
                                   text_color=COLOURS["accent"])
        self.loading_label.pack(anchor="w", pady=(6, 0))
        self.loading = LoadingIndicator(self.loading_label)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _selected_technologies(self) -> list[str]:
        return [t for t, v in self.tech_vars.items() if v.get() == "on"]

    def _validate(self) -> str | None:
        theme = self.theme_menu.get()
        if theme == "Custom Theme":
            theme = self.custom_theme_entry.get().strip()
            if not theme:
                return "Please enter a custom theme."
        if not theme:
            return "Please select a hackathon theme."
        if not self.diff_menu.get():
            return "Please select a difficulty."
        if not self.dur_menu.get():
            return "Please select a hackathon duration."
        if not self.team_menu.get():
            return "Please select a team size."
        if not self.count_menu.get():
            return "Please select the number of problems."
        return None

    def _set_loading(self, loading: bool) -> None:
        self.generate_btn.configure(state="disabled" if loading else "normal")
        self.demo_btn.configure(state="disabled" if loading else "normal")
        if loading:
            self.loading.start()
            self.status_label.configure(text="")
        else:
            self.loading.stop()

    def _on_generate(self) -> None:
        error = self._validate()
        if error:
            messagebox.showerror("Validation Error", error, parent=self)
            return

        theme = self.theme_menu.get()
        if theme == "Custom Theme":
            theme = self.custom_theme_entry.get().strip()

        count = int(self.count_menu.get())
        technologies = self._selected_technologies()
        extra = self.instructions.get("1.0", "end").strip()

        self._set_loading(True)
        self.status_label.configure(text="Generating with Groq AI\u2026")

        self.app.generator.generate_async(
            root=self,
            on_success=self._on_generated,
            on_error=self._on_error,
            theme=theme,
            difficulty=self.diff_menu.get(),
            duration=self.dur_menu.get(),
            team_size=self.team_menu.get(),
            technologies=technologies,
            count=count,
            extra_instructions=extra,
            use_demo=False,
        )

    def _on_demo(self) -> None:
        theme = self.theme_menu.get()
        if theme == "Custom Theme":
            theme = self.custom_theme_entry.get().strip() or "Custom Theme"
        count = int(self.count_menu.get())
        self._set_loading(True)
        self.status_label.configure(text="Preparing demo data\u2026")
        self.app.generator.generate_async(
            root=self,
            on_success=self._on_generated,
            on_error=self._on_error,
            theme=theme,
            difficulty=self.diff_menu.get(),
            duration=self.dur_menu.get(),
            team_size=self.team_menu.get(),
            technologies=self._selected_technologies(),
            count=count,
            extra_instructions=self.instructions.get("1.0", "end").strip(),
            use_demo=True,
        )

    def _on_generated(self, problems) -> None:
        self._set_loading(False)
        self.status_label.configure(
            text=f"Generated {len(problems)} problem(s).",
            text_color=COLOURS["success"],
        )
        self.app.show_results(problems)

    def _on_error(self, message: str) -> None:
        self._set_loading(False)
        self.status_label.configure(text="Generation failed.", text_color=COLOURS["error"])
        messagebox.showerror("Generation Failed", message, parent=self)
