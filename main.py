"""HackForge AI — main application entry point."""

from __future__ import annotations

import os
import sys
import tkinter as tk

import customtkinter as ctk

# Allow running both as `python main.py` from inside HackForgeAI/ and as a package.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import Database
from app.groq_service import GroqService
from app.generator import Generator
from app.local_generator import LocalGenerator
from app.evaluator import Evaluator
from app.settings import Settings
from ui.theme import COLOURS, apply_theme, card
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.generator_page import GeneratorPage
from ui.results_page import ResultsPage
from ui.evaluator_page import EvaluatorPage
from ui.saved_page import SavedPage
from ui.tips_page import TipsPage
from ui.settings_page import SettingsPage

APP_NAME = "HackForge AI"
WINDOW_SIZE = "1150x750"


class AboutPage(ctk.CTkFrame):
    """About page with app information."""

    def __init__(self, parent, app) -> None:
        super().__init__(parent, fg_color=COLOURS["bg"])
        self.app = app

        self.grid_columnconfigure(0, weight=1)

        card_frame = card(self, fg_color=COLOURS["card"], corner_radius=16)
        card_frame.grid(row=0, column=0, sticky="ew", padx=28, pady=24)
        card_frame.grid_columnconfigure(0, weight=1)

        from ui.theme import label

        label(card_frame, APP_NAME, style="heading").pack(anchor="w", padx=24, pady=(22, 4))
        label(card_frame, "AI-powered hackathon problem statement generator", style="body",
              text_color=COLOURS["text_secondary"]).pack(anchor="w", padx=24, pady=(0, 18))

        info = [
            ("Version", "1.0.0"),
            ("Stack", "Python 3, CustomTkinter, Groq SDK, SQLite, python-dotenv"),
            ("Database", "Local SQLite (data/hackforge.db)"),
            ("AI", "Groq Cloud API (configurable model)"),
            ("Platform", "Linux (optimised for low-spec devices)"),
        ]
        for k, v in info:
            row = ctk.CTkFrame(card_frame, fg_color="transparent")
            row.pack(fill="x", padx=24, pady=3)
            label(row, k, style="small", text_color=COLOURS["text_secondary"], width=110,
                  anchor="w").pack(side="left")
            label(row, v, style="small", text_color=COLOURS["text"]).pack(side="left")

        note = label(
            card_frame,
            "Demo mode lets you explore the app without a Groq API key. "
            "Demo content is clearly labelled and is not real AI output.",
            style="small",
            text_color=COLOURS["muted"],
        )
        note.pack(anchor="w", padx=24, pady=(20, 22))
        note.configure(wraplength=700, justify="left")


class HackForgeApp(ctk.CTk):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()

        apply_theme()
        self.title(APP_NAME)
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 600)
        self.configure(fg_color=COLOURS["bg"])

        # Performance optimizations for low-spec Linux systems
        self.update_idletasks()
        # Disable unnecessary window animations/transparency on X11
        try:
            self.wm_attributes("-alpha", 1.0)
        except tk.TclError:
            pass

        # Paths
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_dir = os.path.join(self.base_dir, "data")
        os.makedirs(self.data_dir, exist_ok=True)
        self.db_path = os.path.join(self.data_dir, "hackforge.db")

        # Services
        self.db = Database(self.db_path)

        def db_get(key, default=""):
            return self.db.get_setting(key, default)

        def db_set(key, value):
            self.db.set_setting(key, value)

        self.settings = Settings(db_get, db_set)
        self.groq = GroqService(
            api_key=self.settings.get("groq_api_key") or None,
            model=self.settings.get("groq_model"),
        )
        self.generator = Generator(self.groq, self.db)
        self.local = LocalGenerator()
        # Opt-in to Groq only when an API key is present; otherwise stay offline.
        if self.settings.get("groq_api_key"):
            self.generator.enable_groq(True)
        self.evaluator = Evaluator(self.groq, self.db)

        # Layout: sidebar + content container
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, on_navigate=self._on_navigate, active_page="dashboard")
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.container = ctk.CTkFrame(self, fg_color=COLOURS["bg"])
        self.container.grid(row=0, column=1, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        # Pages
        self.pages: dict[str, ctk.CTkFrame] = {}
        self._create_pages()

        # Show dashboard
        self.show_page("dashboard")

        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------ navigation
    def _create_pages(self) -> None:
        page_classes = {
            "dashboard": Dashboard,
            "generate": GeneratorPage,
            "evaluate": EvaluatorPage,
            "saved": SavedPage,
            "tips": TipsPage,
            "settings": SettingsPage,
            "about": AboutPage,
        }
        for key, klass in page_classes.items():
            page = klass(self.container, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page

    def _on_navigate(self, key: str) -> None:
        self.show_page(key)

    def show_page(self, key: str) -> None:
        self.sidebar.set_active(key)
        page = self.pages.get(key)
        if page is None:
            return
        page.tkraise()
        # Refresh dynamic pages
        if hasattr(page, "refresh"):
            try:
                page.refresh()
            except Exception:
                pass

    def go_generate(self) -> None:
        self.show_page("generate")

    def show_results(self, problems: list) -> None:
        page = self.pages.get("results")
        # ResultsPage is created lazily below if missing
        if page is None:
            from ui.results_page import ResultsPage
            page = ResultsPage(self.container, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages["results"] = page
        page.show_problems(problems)
        self.show_page("results")

    def open_settings(self) -> None:
        self.show_page("settings")

    def test_api_connection(self) -> None:
        self.show_page("settings")
        page = self.pages.get("settings")
        if hasattr(page, "_on_test"):
            page._on_test()

    # ------------------------------------------------------------------ blueprint
    def evaluator_or_generator_blueprint(self, problem: dict, on_success, on_error) -> None:
        """Generate a solution blueprint in a background thread.

        Uses Groq if enabled and available; otherwise falls back to the
        offline local blueprint generator.
        """

        def task() -> dict:
            if self.generator.groq_available():
                try:
                    return self.groq.generate_solution_blueprint(
                        title=problem.get("title", ""),
                        category=problem.get("category", ""),
                        problem_statement=problem.get("problem_statement", ""),
                        difficulty=problem.get("difficulty", ""),
                        duration=problem.get("_duration", "24 hours"),
                        team_size=problem.get("_team_size", "Solo"),
                        technologies=problem.get("_technologies", []),
                    )
                except Exception:
                    pass  # fall through to local
            return self.local.generate_blueprint(
                title=problem.get("title", ""),
                category=problem.get("category", ""),
                problem_statement=problem.get("problem_statement", ""),
                difficulty=problem.get("difficulty", ""),
                duration=problem.get("_duration", "24 hours"),
                team_size=problem.get("_team_size", "Solo"),
                technologies=problem.get("_technologies", []),
            )

        self.local.generate_async(
            self, on_success, on_error, **{}
        ) if False else self._run_bg(task, on_success, on_error)

    def _run_bg(self, task, on_success, on_error) -> None:
        import threading

        def target() -> None:
            try:
                result = task()
            except Exception as exc:  # noqa: BLE001
                self.after(0, lambda: on_error(str(exc)))
                return
            self.after(0, lambda: on_success(result))

        threading.Thread(target=target, daemon=True).start()

    # ------------------------------------------------------------------ lifecycle
    def _on_close(self) -> None:
        try:
            self.db.close()
        except Exception:
            pass
        self.destroy()


def main() -> None:
    app = HackForgeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
