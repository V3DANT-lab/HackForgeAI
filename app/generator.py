"""Problem generation orchestration.

Uses the offline LocalGenerator as the primary engine so the app always
works without an API key or internet. Groq is available as an optional
enhancement when explicitly configured and reachable.
"""

from __future__ import annotations

import threading
from typing import Any, Callable, Dict, List, Optional

from .demo_data import DEMO_PROBLEMS, get_demo_problem
from .groq_service import GroqService
from .local_generator import LocalGenerator


class Generator:
    """High-level problem generation manager.

    Primary engine: LocalGenerator (offline, always works).
    Optional engine: GroqService (when API key configured and working).
    """

    def __init__(self, groq_service: GroqService, db: Any) -> None:
        self.groq = groq_service
        self.db = db
        self.local = LocalGenerator()
        self._use_groq = False  # opt-in only; never auto-use Groq

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------
    def enable_groq(self, enabled: bool) -> None:
        """Opt-in to Groq. Only effective if GroqService is configured."""
        self._use_groq = bool(enabled) and self.groq.is_configured()

    def groq_available(self) -> bool:
        return self.groq.is_configured() and self._use_groq

    # ------------------------------------------------------------------
    # Primary generation (offline local)
    # ------------------------------------------------------------------
    def generate(
        self,
        theme: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
        count: int,
        extra_instructions: str = "",
        use_demo: bool = False,
        use_groq: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """Generate problems.

        By default uses the offline LocalGenerator. Pass use_groq=True to
        attempt Groq (only if configured and enabled).
        """
        use_groq = self._use_groq if use_groq is None else bool(use_groq)

        if use_demo:
            return self._demo_problems(
                count,
                duration=duration,
                team_size=team_size,
                technologies=technologies,
            )

        if use_groq and self.groq.is_configured():
            try:
                raw = self.groq.generate_problems(
                    theme=theme,
                    difficulty=difficulty,
                    duration=duration,
                    team_size=team_size,
                    technologies=technologies,
                    count=count,
                    extra_instructions=extra_instructions,
                )
                return self._normalise(
                    raw,
                    theme,
                    demo=False,
                    duration=duration,
                    team_size=team_size,
                    technologies=technologies,
                )
            except Exception:
                # Fall back silently to local generator on any Groq failure
                pass

        return self.local.generate(
            theme=theme,
            difficulty=difficulty,
            duration=duration,
            team_size=team_size,
            technologies=technologies,
            count=count,
            extra_instructions=extra_instructions,
        )

    def _demo_problems(
        self,
        count: int,
        duration: Optional[str] = None,
        team_size: Optional[str] = None,
        technologies: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        problems = []
        count = max(1, count)
        for i in range(count):
            base = get_demo_problem()
            if i > 0:
                base["title"] = f"{base['title']} (Variant {i + 1})"
                base["problem_statement"] = (
                    base["problem_statement"]
                    + f"\n\nDemo variant {i + 1} note: adapted for variety."
                )
            problems.append(
                self._normalise(
                    [base],
                    demo=True,
                    duration=duration,
                    team_size=team_size,
                    technologies=technologies,
                )[0]
            )
        return problems

    def _normalise(
        self,
        raw: List[Dict[str, Any]],
        theme: Optional[str] = None,
        demo: bool = False,
        duration: Optional[str] = None,
        team_size: Optional[str] = None,
        technologies: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        normalised: List[Dict[str, Any]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            normalised.append({
                "title": item.get("title", "Untitled Problem"),
                "category": item.get("category", "General"),
                "difficulty": item.get("difficulty", "Intermediate"),
                "theme": theme,
                "_duration": duration,
                "_team_size": team_size,
                "_technologies": technologies or [],
                "background": item.get("background", ""),
                "problem_statement": item.get("problem_statement", ""),
                "target_audience": item.get("target_audience", ""),
                "why_it_matters": item.get("why_it_matters", ""),
                "existing_limitations": item.get("existing_limitations", ""),
                "proposed_solution": item.get("proposed_solution", ""),
                "core_features": item.get("core_features", []),
                "innovative_elements": item.get("innovative_elements", []),
                "recommended_tech_stack": item.get("recommended_tech_stack", []),
                "mvp_roadmap": item.get("mvp_roadmap", []),
                "expected_impact": item.get("expected_impact", ""),
                "potential_challenges": item.get("potential_challenges", []),
                "future_scope": item.get("future_scope", []),
                "scores": item.get("scores", {
                    "Innovation Score": 5,
                    "Feasibility Score": 5,
                    "Impact Score": 5,
                    "Hackathon Suitability": 5,
                }),
                "score_explanations": item.get("score_explanations", {}),
                "is_demo": demo,
            })
        return normalised

    def save(self, problem: Dict[str, Any]) -> int:
        scores = problem.get("scores", {})
        return self.db.save_problem(
            title=problem["title"],
            category=problem["category"],
            difficulty=problem["difficulty"],
            content=problem,
            scores=scores,
            theme=problem.get("theme"),
            is_demo=problem.get("is_demo", False),
        )

    def generate_async(
        self,
        root: Any,
        on_success: Callable[[List[Dict[str, Any]]], None],
        on_error: Callable[[str], None],
        **kwargs,
    ) -> threading.Thread:
        """Run generate() in a background thread and deliver via root.after."""

        def task() -> List[Dict[str, Any]]:
            return self.generate(**kwargs)

        return self.local.generate_async(root, on_success, on_error, **kwargs)
