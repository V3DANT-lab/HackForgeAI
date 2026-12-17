"""Groq AI service for HackForge AI.

Provides threaded, fault-tolerant access to the Groq chat API. All network
calls happen off the UI thread; results are delivered to the caller through
a callback invoked with CustomTkinter's after() mechanism (thread-safe).
"""

from __future__ import annotations

import json
import logging
import os
import threading
from typing import Any, Callable, Dict, List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:  # pragma: no cover - dotenv optional at runtime
    pass

try:
    from groq import Groq
    from groq import APIError, APIConnectionError, RateLimitError, AuthenticationError
    GROQ_SDK_AVAILABLE = True
except Exception:  # pragma: no cover - allows import without groq installed
    Groq = None  # type: ignore[assignment]
    APIError = Exception  # type: ignore[assignment, misc]
    APIConnectionError = Exception  # type: ignore[assignment, misc]
    RateLimitError = Exception  # type: ignore[assignment, misc]
    AuthenticationError = Exception  # type: ignore[assignment, misc]
    GROQ_SDK_AVAILABLE = False

logger = logging.getLogger("hackforge.groq")

DEFAULT_MODEL = "llama-3.1-8b-instant"
FALLBACK_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.2-3b-preview",
    "gemma2-9b-it",
]


class GroqService:
    """Wrapper around the Groq SDK with retry, fallback and demo support."""

    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL) -> None:
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        self.model = model or DEFAULT_MODEL
        self.client: Optional[Any] = None
        self._initialise_client()
        self._lock = threading.Lock()

    def _initialise_client(self) -> None:
        if not GROQ_SDK_AVAILABLE:
            logger.warning("groq SDK not installed; demo mode only")
            return
        if not self.api_key:
            self.client = None
            return
        try:
            self.client = Groq(api_key=self.api_key)
        except Exception as exc:  # pragma: no cover - defensive
            logger.error("Failed to initialise Groq client: %s", exc)
            self.client = None

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------
    def configure(self, api_key: Optional[str], model: Optional[str]) -> None:
        with self._lock:
            self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
            self.model = model or DEFAULT_MODEL
            self._initialise_client()

    def is_configured(self) -> bool:
        return bool(self.api_key) and self.client is not None and GROQ_SDK_AVAILABLE

    # ------------------------------------------------------------------
    # Connection testing
    # ------------------------------------------------------------------
    def test_connection(self, timeout: int = 15) -> Dict[str, Any]:
        """Synchronous connection test. Returns a result dict (never raises)."""
        if not self.is_configured():
            return {
                "ok": False,
                "error": "not_configured",
                "message": "Groq API key not configured.",
            }
        assert self.client is not None
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Say OK if you are working."}],
                max_tokens=5,
                temperature=0,
                timeout=timeout,
            )
            text = completion.choices[0].message.content or ""
            return {"ok": True, "message": text.strip(), "model": self.model}
        except AuthenticationError:
            return {"ok": False, "error": "invalid_key", "message": "Invalid Groq API key."}
        except RateLimitError:
            return {"ok": False, "error": "rate_limit", "message": "Groq rate limit reached."}
        except APIConnectionError as exc:
            return {"ok": False, "error": "connection", "message": f"Connection error: {exc}"}
        except APIError as exc:
            return {"ok": False, "error": "api", "message": f"Groq API error: {exc}"}
        except Exception as exc:  # pragma: no cover - defensive
            return {"ok": False, "error": "unknown", "message": f"Unexpected error: {exc}"}

    # ------------------------------------------------------------------
    # Prompt building
    # ------------------------------------------------------------------
    @staticmethod
    def build_problem_prompt(
        theme: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
        count: int,
        extra_instructions: str = "",
    ) -> str:
        techs = ", ".join(technologies) if technologies else "No preference"
        return f"""You are an experienced hackathon mentor and product strategist.
Generate {count} original, practical, implementable hackathon problem statements.

Constraints:
- Theme: {theme}
- Difficulty: {difficulty}
- Hackathon duration: {duration}
- Team size: {team_size}
- Preferred technologies: {techs}
- Additional instructions: {extra_instructions or "None"}

AI rules:
- Avoid generic project ideas, basic chatbot clones and ordinary CRUD apps.
- Focus on real-world problems with measurable impact.
- Consider the hackathon duration, team size and technical preferences.
- Prioritise projects that can demonstrate a working MVP.
- Suggest meaningful innovation, not unnecessary complexity.
- Generate different, non-repetitive problem statements.
- Never claim an idea is completely unique without research.

Respond ONLY with valid JSON, no markdown fences, no extra text.
A JSON array of {count} objects, each with exactly these keys:
- title (string)
- category (string)
- background (string)
- problem_statement (string)
- target_audience (string)
- why_it_matters (string)
- existing_limitations (string)
- proposed_solution (string)
- core_features (array of strings)
- innovative_elements (array of strings)
- recommended_tech_stack (array of strings)
- mvp_roadmap (array of strings)
- expected_impact (string)
- potential_challenges (array of strings)
- future_scope (array of strings)
- scores (object with keys: Innovation Score, Feasibility Score, Impact Score, Hackathon Suitability; each integer 0-10)
- score_explanations (object with same keys; each a short string explanation)

Difficulty guide:
- Beginner: simple, single-feature MVP, familiar tools.
- Intermediate: moderate scope, one or two integrations, small team feasible.
- Advanced: complex scope, multiple integrations, requires strong technical skills.

Ensure all strings are non-empty and all arrays contain at least one item.
"""

    @staticmethod
    def build_solution_blueprint_prompt(
        title: str,
        category: str,
        problem_statement: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
    ) -> str:
        techs = ", ".join(technologies) if technologies else "No preference"
        return f"""You are an experienced hackathon mentor and product strategist.
Produce a realistic solution blueprint for the following hackathon project.

Project: {title}
Category: {category}
Problem: {problem_statement}
Difficulty: {difficulty}
Duration: {duration}
Team size: {team_size}
Preferred technologies: {techs}

Respond ONLY with valid JSON, no markdown fences, no extra text.
A single JSON object with these keys:
- architecture (string)
- frontend_components (array of strings)
- backend_architecture (string)
- database_schema (array of strings)
- api_requirements (array of strings)
- ai_integration (string)
- main_features (array of strings)
- development_milestones (array of strings)
- mvp_scope (array of strings)
- deployment_strategy (string)

Rules:
- Keep the architecture simple and achievable within {duration} by {team_size}.
- Avoid unnecessary complexity.
- All strings non-empty; all arrays at least one item.
"""

    @staticmethod
    def build_evaluate_idea_prompt(idea: str) -> str:
        return f"""You are an experienced hackathon mentor and product strategist.
Evaluate the following project idea honestly and constructively.

Idea:
{idea}

Respond ONLY with valid JSON, no markdown fences, no extra text.
A single JSON object with these keys:
- originality (object with score integer 0-10 and explanation string)
- problem_relevance (object with score and explanation)
- innovation (object with score and explanation)
- technical_feasibility (object with score and explanation)
- real_world_usefulness (object with score and explanation)
- demo_potential (object with score and explanation)
- hackathon_suitability (object with score and explanation)
- suggested_improvements (array of 3 strings)
- missing_features (array of strings)
- weaknesses (array of strings)
- differentiation_opportunities (array of strings)
- improved_project_pitch (string)

Important: Do not claim these scores predict actual hackathon results.
All scores out of 10 with short explanations. All arrays non-empty.
"""

    @staticmethod
    def build_hackathon_tips_prompt() -> str:
        return """You are an experienced hackathon mentor.
Provide practical, actionable hackathon winning tips.

Respond ONLY with valid JSON, no markdown fences, no extra text.
A single JSON object with keys:
- before_hackathon (array of strings)
- finding_problem (array of strings)
- team_management (array of strings)
- mvp_development (array of strings)
- ai_integration (array of strings)
- ui_ux (array of strings)
- presentation (array of strings)
- live_demonstration (array of strings)
- judging_strategy (array of strings)
- stand_out (array of strings)
- timeline (array of objects with phase and description)

All arrays non-empty; strings concise and actionable.
"""

    # ------------------------------------------------------------------
    # Low-level completion with retries and fallbacks
    # ------------------------------------------------------------------
    def _chat(
        self,
        messages: List[Dict[str, str]],
        max_tokens: int = 4000,
        temperature: float = 0.4,
        timeout: int = 60,
    ) -> str:
        if not self.is_configured():
            raise RuntimeError("Groq API key not configured")
        assert self.client is not None
        last_error: Optional[Exception] = None
        models_to_try = [self.model] + [m for m in FALLBACK_MODELS if m != self.model]
        for model in models_to_try:
            for attempt in range(3):
                try:
                    completion = self.client.chat.completions.create(
                        model=model,
                        messages=messages,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        timeout=timeout,
                    )
                    content = completion.choices[0].message.content or ""
                    return content
                except AuthenticationError as exc:
                    raise RuntimeError("Invalid Groq API key") from exc
                except RateLimitError as exc:
                    last_error = exc
                    if attempt < 2:
                        import time
                        time.sleep(2 ** attempt)
                    continue
                except APIConnectionError as exc:
                    last_error = exc
                    if attempt < 2:
                        import time
                        time.sleep(1)
                    continue
                except APIError as exc:
                    error_msg = str(exc).lower()
                    if "decommissioned" in error_msg or "model_decommissioned" in error_msg:
                        last_error = exc
                        break
                    last_error = exc
                    if attempt < 2:
                        import time
                        time.sleep(1)
                        continue
        if last_error and ("decommissioned" in str(last_error).lower()
                           or "model_decommissioned" in str(last_error).lower()):
            raise RuntimeError(
                "Your Groq model is no longer supported (decommissioned). "
                "Open Settings and choose a different model (e.g. llama-3.1-8b-instant), "
                "or switch to Demo Mode."
            )
        raise RuntimeError(f"Groq API failed after retries: {last_error}")

    @staticmethod
    def _parse_json_response(text: str) -> Any:
        """Parse a JSON response, stripping markdown fences and wrapping text.

        The AI is instructed to respond ONLY with valid JSON, but this parser
        defensively handles markdown code fences and extra surrounding text so
        the UI never crashes on a malformed or imperfect response.
        """
        cleaned = text.strip()

        # Strip markdown code fences if the response is wrapped in them.
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`").strip()
            first_newline = cleaned.find("\n")
            if first_newline != -1:
                cleaned = cleaned[first_newline + 1 :].strip()

        # Direct parse first (fast path for clean JSON).
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Defensive extraction: locate the outermost JSON array or object
        # embedded in surrounding text and parse just that substring.
        start_arr = cleaned.find("[")
        start_obj = cleaned.find("{")
        candidates = []
        if start_arr != -1:
            candidates.append(("[", start_arr, cleaned.rfind("]")))
        if start_obj != -1:
            candidates.append(("{", start_obj, cleaned.rfind("}")))
        for open_b, start, end in sorted(candidates, key=lambda c: c[1]):
            if end > start:
                snippet = cleaned[start : end + 1]
                try:
                    return json.loads(snippet)
                except json.JSONDecodeError:
                    continue

        raise ValueError(f"Malformed AI response: no parseable JSON found")

    # ------------------------------------------------------------------
    # Public generation methods (synchronous, for threading)
    # ------------------------------------------------------------------
    def generate_problems(
        self,
        theme: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
        count: int,
        extra_instructions: str = "",
    ) -> List[Dict[str, Any]]:
        prompt = self.build_problem_prompt(
            theme, difficulty, duration, team_size, technologies, count, extra_instructions
        )
        text = self._chat(
            [{"role": "system", "content": "You are a helpful hackathon mentor."},
             {"role": "user", "content": prompt}],
            max_tokens=4000,
            temperature=0.5,
        )
        data = self._parse_json_response(text)
        if isinstance(data, dict):
            data = [data]
        if not isinstance(data, list):
            raise ValueError("Expected a JSON array of problems")
        results: List[Dict[str, Any]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            # Normalise scores
            scores = item.get("scores", {})
            if not isinstance(scores, dict):
                scores = {}
            explanations = item.get("score_explanations", {})
            if not isinstance(explanations, dict):
                explanations = {}
            score_keys = ["Innovation Score", "Feasibility Score", "Impact Score", "Hackathon Suitability"]
            for key in score_keys:
                try:
                    scores[key] = int(scores.get(key, 5))
                except (TypeError, ValueError):
                    scores[key] = 5
                explanations.setdefault(key, "No explanation provided.")
            item["scores"] = scores
            item["score_explanations"] = explanations
            # Ensure arrays are lists of strings
            for arr_key in [
                "core_features", "innovative_elements", "recommended_tech_stack",
                "mvp_roadmap", "potential_challenges", "future_scope",
            ]:
                val = item.get(arr_key)
                if not isinstance(val, list):
                    item[arr_key] = [str(val)] if val else ["Not specified"]
                else:
                    item[arr_key] = [str(v) for v in val]
            results.append(item)
        return results

    def generate_solution_blueprint(
        self,
        title: str,
        category: str,
        problem_statement: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
    ) -> Dict[str, Any]:
        prompt = self.build_solution_blueprint_prompt(
            title, category, problem_statement, difficulty, duration, team_size, technologies
        )
        text = self._chat(
            [{"role": "system", "content": "You are a helpful hackathon mentor."},
             {"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.4,
        )
        data = self._parse_json_response(text)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object for the blueprint")
        return data

    def evaluate_idea(self, idea: str) -> Dict[str, Any]:
        prompt = self.build_evaluate_idea_prompt(idea)
        text = self._chat(
            [{"role": "system", "content": "You are a helpful hackathon mentor."},
             {"role": "user", "content": prompt}],
            max_tokens=3000,
            temperature=0.4,
        )
        data = self._parse_json_response(text)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object for the evaluation")
        # Normalise score objects
        score_keys = [
            "originality", "problem_relevance", "innovation",
            "technical_feasibility", "real_world_usefulness", "demo_potential",
            "hackathon_suitability",
        ]
        for key in score_keys:
            val = data.get(key)
            if not isinstance(val, dict):
                data[key] = {"score": 5, "explanation": "No explanation provided."}
            else:
                try:
                    val["score"] = int(val.get("score", 5))
                except (TypeError, ValueError):
                    val["score"] = 5
                val.setdefault("explanation", "No explanation provided.")
        for arr_key in ["suggested_improvements", "missing_features", "weaknesses", "differentiation_opportunities"]:
            val = data.get(arr_key)
            if not isinstance(val, list):
                data[arr_key] = [str(val)] if val else ["Not specified"]
            else:
                data[arr_key] = [str(v) for v in val]
        if not isinstance(data.get("improved_project_pitch"), str):
            data["improved_project_pitch"] = "No pitch generated."
        return data

    def generate_hackathon_tips(self) -> Dict[str, Any]:
        prompt = self.build_hackathon_tips_prompt()
        text = self._chat(
            [{"role": "system", "content": "You are a helpful hackathon mentor."},
             {"role": "user", "content": prompt}],
            max_tokens=2500,
            temperature=0.4,
        )
        data = self._parse_json_response(text)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object for tips")
        return data

    # ------------------------------------------------------------------
    # Async wrappers with UI-thread callbacks
    # ------------------------------------------------------------------
    def run_async(
        self,
        func: Callable[[], Any],
        on_success: Callable[[Any], None],
        on_error: Callable[[str], None],
        root: Any,
    ) -> threading.Thread:
        """Run func in a background thread, then deliver result via root.after."""

        def target() -> None:
            try:
                result = func()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Background task failed")
                msg = str(exc)
                if "Invalid Groq API key" in msg:
                    msg = "Invalid Groq API key. Please check your API key in Settings."
                elif "rate limit" in msg.lower():
                    msg = "Groq rate limit reached. Please wait a moment and try again."
                elif "not configured" in msg:
                    msg = "Groq API key not configured. Open Settings and add your API key, or use Demo Mode."
                root.after(0, lambda: on_error(msg))
                return
            root.after(0, lambda: on_success(result))

        thread = threading.Thread(target=target, daemon=True)
        thread.start()
        return thread
