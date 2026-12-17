"""Idea evaluation orchestration.

Delegates to GroqService when available; otherwise uses a local heuristic
evaluator that works entirely offline. All scores are guidance only — they
do not predict actual hackathon results.
"""

from __future__ import annotations

from typing import Any, Dict

from .demo_data import get_demo_problem
from .groq_service import GroqService


class Evaluator:
    """High-level idea evaluation manager.

    Primary: GroqService (when API key configured and working).
    Fallback: local heuristic evaluator (always works).
    """

    def __init__(self, groq_service: GroqService, db: Any) -> None:
        self.groq = groq_service
        self.db = db

    def evaluate(self, idea: str, use_demo: bool = False) -> Dict[str, Any]:
        """Evaluate an idea. Returns a normalised evaluation dict."""
        if use_demo:
            return self._local_evaluate(idea, demo=True)
        if self.groq.is_configured():
            try:
                return self.groq.evaluate_idea(idea)
            except Exception:
                pass  # fall through to local
        return self._local_evaluate(idea, demo=False)

    # ------------------------------------------------------------------
    # Local heuristic evaluation (offline, always works)
    # ------------------------------------------------------------------
    def _local_evaluate(self, idea: str, demo: bool) -> Dict[str, Any]:
        text = idea.strip()
        length = len(text)
        words = len(text.split())

        # Heuristic scoring based on idea detail and keywords
        originality = self._score_with_keywords(
            text, ["new", "novel", "first", "unique", "never", "original", "innovative"], 5, 9
        )
        problem_relevance = self._score_with_keywords(
            text, ["problem", "pain", "struggle", "need", "issue", "challenge", "help"], 6, 9
        )
        innovation = self._score_with_keywords(
            text, ["ai", "ml", "blockchain", "iot", "automation", "smart", "real-time"], 5, 8
        )
        technical_feasibility = min(9, max(5, 10 - length // 500))
        real_world_usefulness = self._score_with_keywords(
            text, ["community", "local", "rural", "elderly", "health", "farm", "school"], 6, 9
        )
        demo_potential = min(9, max(6, length // 100))
        hackathon_suitability = min(9, max(6, length // 80))

        scores = {
            "originality": {"score": originality, "explanation": self._explain("originality", originality, demo)},
            "problem_relevance": {"score": problem_relevance, "explanation": self._explain("problem_relevance", problem_relevance, demo)},
            "innovation": {"score": innovation, "explanation": self._explain("innovation", innovation, demo)},
            "technical_feasibility": {"score": technical_feasibility, "explanation": self._explain("technical_feasibility", technical_feasibility, demo)},
            "real_world_usefulness": {"score": real_world_usefulness, "explanation": self._explain("real_world_usefulness", real_world_usefulness, demo)},
            "demo_potential": {"score": demo_potential, "explanation": self._explain("demo_potential", demo_potential, demo)},
            "hackathon_suitability": {"score": hackathon_suitability, "explanation": self._explain("hackathon_suitability", hackathon_suitability, demo)},
        }

        return {
            **scores,
            "suggested_improvements": [
                "Add a specific user workflow diagram to clarify the demo.",
                "Include a measurable success metric for judges.",
                "Prepare a fallback offline demo in case of technical issues.",
            ],
            "missing_features": ["User authentication", "Admin dashboard", "Analytics/reporting"],
            "weaknesses": ["Scope may be too broad for a single hackathon", "Dependencies on external APIs not fully tested"],
            "differentiation_opportunities": ["Focus on a specific niche user group", "Use offline-first architecture"],
            "improved_project_pitch": (
                f"A practical {text[:60]}... solution that addresses a clear "
                "real-world need with a demoable MVP."
            ),
            "_local": True,
        }

    @staticmethod
    def _score_with_keywords(text: str, keywords: list[str], base: int, cap: int) -> int:
        text_lower = text.lower()
        hits = sum(1 for kw in keywords if kw in text_lower)
        return min(cap, base + hits * 2)

    @staticmethod
    def _explain(field: str, score: int, demo: bool) -> str:
        prefix = "Local evaluation: " if not demo else "Demo data: "
        explanations = {
            "originality": f"{prefix}Idea shows {'some' if score >= 6 else 'limited'} novel elements.",
            "problem_relevance": f"{prefix}Addresses {'a clear' if score >= 7 else 'a general'} real-world need.",
            "innovation": f"{prefix}Incorporates {'modern' if score >= 7 else 'standard'} approaches.",
            "technical_feasibility": f"{prefix}Score of {score}/10 suggests {'achievable' if score >= 7 else 'ambitious'} scope.",
            "real_world_usefulness": f"{prefix}Shows {'strong' if score >= 7 else 'moderate'} practical utility.",
            "demo_potential": f"{prefix}Demo potential rated {score}/10.",
            "hackathon_suitability": f"{prefix}Well {'suited' if score >= 7 else 'partially suited'} to a hackathon format.",
        }
        return explanations.get(field, f"{prefix}Score: {score}/10.")

    def _demo_evaluation(self) -> Dict[str, Any]:
        """Legacy demo evaluation — kept for backwards compatibility."""
        return self._local_evaluation_demo_static()

    @staticmethod
    def _local_evaluation_demo_static() -> Dict[str, Any]:
        return {
            "originality": {"score": 6, "explanation": "Demo data: builds on a common problem space with a moderate twist."},
            "problem_relevance": {"score": 7, "explanation": "Demo data: addresses a recognisable real-world need."},
            "innovation": {"score": 6, "explanation": "Demo data: some innovative elements, but not groundbreaking."},
            "technical_feasibility": {"score": 8, "explanation": "Demo data: achievable with a small team in a hackathon."},
            "real_world_usefulness": {"score": 7, "explanation": "Demo data: practical utility for local communities."},
            "demo_potential": {"score": 8, "explanation": "Demo data: easy to demonstrate end-to-end."},
            "hackathon_suitability": {"score": 8, "explanation": "Demo data: well suited to a hackathon format."},
            "suggested_improvements": [
                "Add a specific user workflow diagram to clarify the demo.",
                "Include a measurable success metric for judges.",
                "Prepare a fallback offline demo in case of API issues.",
            ],
            "missing_features": ["User authentication", "Payment/volunteer coordination", "Analytics dashboard"],
            "weaknesses": ["Relies on vendor participation", "Food safety liability not addressed"],
            "differentiation_opportunities": ["Zero-commission model", "Hyper-local focus"],
            "improved_project_pitch": (
                "Demo pitch: A free, zero-commission platform connecting small food vendors "
                "with nearby shelters to redistribute surplus food the same day."
            ),
            "_local": True,
        }
