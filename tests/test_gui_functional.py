"""Functional GUI test driving HackForge AI through key workflows.

Uses after() to schedule actions on the mainloop, then destroys the app.
No live Groq key required (demo mode).
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk  # noqa: E402

os.environ.setdefault("HACKFORGE_TEST_DB", "1")


def run_functional_test():
    import main  # noqa: E402

    app = main.HackForgeApp()

    # Point the DB at a temp file for isolation
    app.db.close()
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    app.db = main.Database(path)
    app.generator.db = app.db
    app.evaluator.db = app.db

    results = {}

    def step_navigate():
        """Navigate through every page to verify they load."""
        for key in ["dashboard", "generate", "evaluate", "saved", "tips", "settings", "about"]:
            app.show_page(key)
            results[key] = app.pages[key] is not None
        app.after(100, step_generate_demo)

    def step_generate_demo():
        """Trigger demo problem generation via the generator page."""
        gen_page = app.pages["generate"]
        gen_page.theme_menu.set("Artificial Intelligence")
        gen_page.diff_menu.set("Beginner")
        gen_page.dur_menu.set("24 hours")
        gen_page.team_menu.set("Solo")
        gen_page.count_menu.set("1")
        for var in gen_page.tech_vars.values():
            var.set("off")
        gen_page.tech_vars["Python"].set("on")
        gen_page.instructions.delete("1.0", "end")

        def on_success(problems):
            results["generated_count"] = len(problems)
            results["generated_demo"] = all(p.get("is_demo") for p in problems)
            results["generated_title"] = bool(problems[0].get("title"))
            app.show_results(problems)
            app.after(100, step_save_problem)

        def on_error(msg):
            results["generate_error"] = msg
            app.after(100, step_save_problem)

        app.generator.generate_async(
            root=gen_page,
            on_success=on_success,
            on_error=on_error,
            theme="Artificial Intelligence",
            difficulty="Beginner",
            duration="24 hours",
            team_size="Solo",
            technologies=["Python"],
            count=1,
            extra_instructions="",
            use_demo=True,
        )

    def step_save_problem():
        """Save the generated problem and verify persistence."""
        results_page = app.pages.get("results")
        if results_page and results_page.problems:
            problem = results_page.problems[0]
            pid = app.generator.save(problem)
            results["saved_id"] = pid
            results["db_count"] = app.db.count_problems()
            # dashboard refresh
            app.pages["dashboard"].refresh()
            app.after(100, step_navigate_saved)
        else:
            results["save_error"] = "no results page problems"
            app.after(100, step_navigate_saved)

    def step_navigate_saved():
        app.show_page("saved")
        app.pages["saved"].refresh()
        results["saved_page_loaded"] = True
        app.after(100, step_finish)

    def step_finish():
        results["completed"] = True
        app.destroy()

    app.after(100, step_navigate)
    app.mainloop()

    # Cleanup temp db
    try:
        os.unlink(path)
    except OSError:
        pass

    print("FUNCTIONAL TEST RESULTS:")
    for k, v in results.items():
        print(f"  {k}: {v}")
    assert results.get("completed") is True
    assert results.get("generated_count") == 1
    assert results.get("generated_demo") is True
    assert results.get("db_count") == 1
    assert results.get("saved_page_loaded") is True
    assert "generate_error" not in results
    print("ALL FUNCTIONAL GUI TESTS PASSED")


if __name__ == "__main__":
    run_functional_test()
