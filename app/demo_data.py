"""Sample problem statements for demo mode.

Clearly labelled as DEMO DATA. Never presented as real Groq output.
"""

from typing import Any, Dict


DEMO_PROBLEM: Dict[str, Any] = {
    "title": "Community Food Surplus Redistribution Platform",
    "category": "Social Impact",
    "difficulty": "Intermediate",
    "background": (
        "Local restaurants, bakeries and grocery stores discard large amounts of "
        "perfectly edible food every day due to overproduction, while nearby "
        "families and community shelters struggle with food insecurity. Existing "
        "food-redistribution apps are often built for large chains and charge "
        "commission fees, leaving small independent vendors unable to participate."
    ),
    "problem_statement": (
        "Build a zero-commission, lightweight platform that connects small "
        "independent food vendors with nearby community shelters and food banks "
        "in real time, enabling same-day pickup of surplus edible food."
    ),
    "target_audience": (
        "Independent restaurants, bakeries and grocery stores; local shelters, "
        "food banks and community kitchens; volunteers coordinating pickups."
    ),
    "why_it_matters": (
        "Food waste is a major environmental and social problem. A simple, free "
        "tool for small vendors reduces landfill waste and feeds people in need "
        "without the cost barriers of existing platforms."
    ),
    "existing_limitations": (
        "Current apps focus on large supermarket chains, charge commissions, "
        "require complex onboarding and do not serve small independent vendors."
    ),
    "proposed_solution": (
        "A mobile-friendly web app where vendors post surplus food listings with "
        "expiry time and pickup window. Nearby shelters claim listings and "
        "arrange pickup. Includes basic matching, expiry alerts and pickup "
        "confirmation."
    ),
    "core_features": [
        "Vendor dashboard to post surplus food listings with photos and expiry",
        "Shelter feed to browse and claim nearby available food",
        "Real-time pickup scheduling and confirmation",
        "Expiry notifications for vendors and shelters",
        "Simple impact tracker (meals saved, CO2 equivalent)",
    ],
    "innovative_elements": [
        "Zero-commission model for small vendors",
        "Hyper-local, same-day matching optimised for walkable distances",
        "Lightweight tech stack that can be built and demoed in under 24 hours",
    ],
    "recommended_tech_stack": [
        "Python (Flask/FastAPI)",
        "JavaScript (Vanilla or React)",
        "SQLite",
        "Leaflet.js (optional map for pickup locations)",
    ],
    "mvp_roadmap": [
        "Hour 1-4: Vendor listing form and shelter claim feed",
        "Hour 5-12: Pickup scheduling and confirmation flow",
        "Hour 13-20: Expiry notifications and basic impact tracker",
        "Hour 21-24: Polish UI, test end-to-end demo, prepare pitch",
    ],
    "expected_impact": (
        "Reduces food waste from small vendors, provides meals to local shelters "
        "and creates a replicable community model."
    ),
    "potential_challenges": [
        "Food safety and liability concerns for donated food",
        "Timely pickup coordination between vendors and shelters",
        "Vendor adoption without financial incentive",
    ],
    "future_scope": [
        "Delivery volunteer network",
        "Food-safety certification checklists",
        "Multi-city expansion and impact analytics",
    ],
    "scores": {
        "Innovation Score": 7,
        "Feasibility Score": 9,
        "Impact Score": 8,
        "Hackathon Suitability": 9,
    },
    "score_explanations": {
        "Innovation Score": (
            "The zero-commission, small-vendor focus differentiates it from "
            "existing chain-oriented apps, though food redistribution itself is "
            "not a new concept."
        ),
        "Feasibility Score": (
            "A simple CRUD listing app with scheduling can be built and demoed "
            "within a single hackathon weekend using familiar tools."
        ),
        "Impact Score": (
            "Directly addresses food waste and local hunger with measurable "
            "outcomes like meals saved."
        ),
        "Hackathon Suitability": (
            "Clear problem, demonstrable MVP, easy to explain to judges and fits "
            "within a 24-hour timeline."
        ),
    },
}

DEMO_PROBLEMS = [DEMO_PROBLEM]

TIPS_SECTIONS = {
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


def get_demo_problem() -> Dict[str, Any]:
    """Return a deep-copy friendly demo problem dictionary."""
    import copy

    return copy.deepcopy(DEMO_PROBLEM)
