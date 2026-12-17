"""Hackathon Winning Tips page."""

from __future__ import annotations

import customtkinter as ctk

from ui.theme import COLOURS, FONTS, card, label


class TipsPage(ctk.CTkFrame):
    """Practical hackathon advice organised into sections."""

    SECTIONS = {
        "Before the hackathon": [
            "Register early and read the rulebook, judging criteria and prizes.",
            "Form a balanced team: at least one builder, one designer and one presenter.",
            "Set up your repo, CI and deployment before day one to save time.",
            "Research past winning projects for inspiration, not copying.",
        ],
        "Finding the right problem": [
            "Solve a real problem you or your community actually face.",
            "Avoid generic chatbots and CRUD clones unless they have a novel angle.",
            "Pick a problem you can demo within the time limit.",
            "Validate the problem quickly with potential users before hacking.",
        ],
        "Team management": [
            "Assign clear roles and use a shared task board (Trello, GitHub Projects).",
            "Communicate daily stand-ups, even if only five minutes long.",
            "Respect rest and breaks; burnout kills demos.",
            "Have a decision-maker for tie-breaks to avoid endless debate.",
        ],
        "MVP development": [
            "Build the smallest thing that demonstrates the core value.",
            "Use off-the-shelf components and APIs instead of building from scratch.",
            "Prioritise the happy path; edge cases can wait.",
            "Demo-first: make sure the core flow works end-to-end early.",
        ],
        "AI integration": [
            "Use AI where it adds clear value, not as a gimmick.",
            "Pick a fast, cheap model (e.g. Groq) for responsive demos.",
            "Handle API failures gracefully with fallback responses.",
            "Never hard-code API keys in public repositories.",
        ],
        "UI/UX": [
            "A clean, simple UI beats a flashy broken one.",
            "Use a component library or CSS framework to move fast.",
            "Ensure the demo works on mobile if judges use phones.",
            "One clear call to action on every screen.",
        ],
        "Presentation": [
            "Tell a story: problem, solution, demo, impact, ask.",
            "Practice a 3-minute pitch and a 2-minute demo.",
            "Show real data or a realistic scenario, not placeholder text.",
            "End with a clear call to action for judges.",
        ],
        "Live demonstration": [
            "Record a backup video of the demo in case of internet failure.",
            "Test on the venue Wi-Fi before presenting.",
            "Have localhost and production URLs ready.",
            "Know the exact clicks for the demo path; rehearse them.",
        ],
        "Judging strategy": [
            "Read the judging rubric and optimise for those criteria.",
            "Highlight measurable impact and technical decisions.",
            "Be honest about limitations and future work.",
            "Answer judges' questions directly; don't over-promise.",
        ],
    }

    STAND_OUT_SECTIONS = [
        "Find a genuine problem. Judges reward solutions to real pain points over clever demos.",
        "Build something meaningfully different. Avoid the top five most common hackathon ideas.",
        "Demonstrate a functional MVP. A working prototype beats a slide deck.",
        "Make the user experience polished. Small UX details signal care and quality.",
        "Explain your technical decisions. Judges want to know why you chose each tool.",
        "Show measurable impact. Use numbers, even if estimated, to make results concrete.",
        "Prepare a convincing pitch. Storytelling wins close calls.",
        "Anticipate judges' questions. Prepare answers for scalability, privacy and business model.",
    ]

    HACKATHON_TIMELINE = [
        ("First 10%", "Understand and plan: read rules, define problem, sketch solution."),
        ("Next 15%", "Architecture and task division: choose stack, assign roles, set up repo."),
        ("Next 50%", "Build MVP: implement core feature, end-to-end flow, basic UI."),
        ("Next 15%", "Testing and bug fixing: test on real devices, fix critical bugs."),
        ("Final 10%", "Presentation and demonstration: rehearse pitch, record backup demo."),
    ]

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_list()
        self._build_stand_out()
        self._build_timeline()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(22, 10))
        label(header, "Hackathon Winning Tips", style="heading").pack(anchor="w")
        label(
            header,
            "Practical advice from an experienced hackathon mentor and product strategist.",
            style="body",
            text_color=COLOURS["text_secondary"],
        ).pack(anchor="w", pady=(8, 0))

    def _build_list(self) -> None:
        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, sticky="nsew", padx=28, pady=(0, 12))
        self.scroll.grid_columnconfigure(0, weight=1)
        for title, items in self.SECTIONS.items():
            box = card(self.scroll)
            box.pack(fill="x", pady=7, padx=2)
            box.grid_columnconfigure(0, weight=1)
            label(box, title, style="label", text_color=COLOURS["accent"]).pack(
                anchor="w", padx=18, pady=(12, 6)
            )
            text = "\n".join(f"\u2022 {item}" for item in items)
            label(box, text, style="body", text_color=COLOURS["text"]).pack(
                anchor="w", padx=18, pady=(0, 14)
            )

    def _build_stand_out(self) -> None:
        box = card(self)
        box.grid(row=2, column=0, sticky="ew", padx=28, pady=(0, 12))
        box.grid_columnconfigure(0, weight=1)
        label(
            box,
            "HOW TO STAND OUT FROM 100+ TEAMS",
            style="subheading",
            text_color=COLOURS["accent"],
        ).pack(anchor="w", padx=18, pady=(16, 10))
        inner = ctk.CTkFrame(box, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=(0, 16))
        inner.grid_columnconfigure(0, weight=1)
        for index, item in enumerate(self.STAND_OUT_SECTIONS):
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.grid(row=index, column=0, sticky="w", pady=3)
            label(row, f"{index + 1}.", style="body", text_color=COLOURS["accent"]).pack(
                side="left", padx=(0, 8)
            )
            label(row, item, style="body", text_color=COLOURS["text"]).pack(
                side="left", fill="x", expand=True
            )

    def _build_timeline(self) -> None:
        box = card(self)
        box.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 26))
        box.grid_columnconfigure(0, weight=1)
        label(
            box,
            "Suggested Hackathon Timeline",
            style="subheading",
            text_color=COLOURS["accent"],
        ).pack(anchor="w", padx=18, pady=(16, 10))
        inner = ctk.CTkFrame(box, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=(0, 16))
        inner.grid_columnconfigure(0, weight=1)
        for index, (phase, description) in enumerate(self.HACKATHON_TIMELINE):
            row = ctk.CTkFrame(inner, fg_color="transparent")
            row.grid(row=index, column=0, sticky="w", pady=3)
            label(row, f"{phase}:", style="body", text_color=COLOURS["accent"]).pack(
                side="left", padx=(0, 8)
            )
            label(row, description, style="body", text_color=COLOURS["text"]).pack(
                side="left", fill="x", expand=True
            )
