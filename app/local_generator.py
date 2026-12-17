"""Offline local problem statement generator for HackForge AI.

Generates realistic, varied hackathon problem statements entirely on the
local machine using curated templates and deterministic randomization. No
API key, no internet, no external service required. This is the primary
generator; Groq is used only as an optional enhancement when configured.
"""

from __future__ import annotations

import random
from typing import Any, Callable, Dict, List, Optional

# ---------------------------------------------------------------------------
# Curated problem templates by theme
# ---------------------------------------------------------------------------
# Each template produces a complete, detailed problem statement. Fields are
# filled in based on difficulty, duration, team size, and technologies.
_TEMPLATES: dict[str, list[dict[str, Any]]] = {
    "Artificial Intelligence": [
        {
            "title": "AI-Powered Local Waste Sorting Assistant",
            "category": "Sustainability",
            "background": (
                "Households and small businesses struggle to correctly sort "
                "recyclables, compost, and landfill waste. Contamination rates "
                "in municipal recycling streams remain high, causing entire "
                "batches to be rejected. Existing smart-bin solutions are "
                "expensive and require proprietary hardware."
            ),
            "problem_statement": (
                "Build an offline-first mobile app that uses on-device image "
                "classification to help users identify which bin an item goes "
                "into, tracks personal waste-reduction progress, and suggests "
                "local drop-off locations without sending images to the cloud."
            ),
            "target_audience": (
                "Eco-conscious households, small cafes, schools, and municipal "
                "waste education programs."
            ),
            "why_it_matters": (
                "Reducing contamination improves recycling efficiency and keeps "
                "usable materials out of landfills. An on-device solution "
                "protects privacy and works without internet access."
            ),
            "existing_limitations": (
                "Smart bins cost thousands of dollars; cloud-based image apps "
                "raise privacy concerns and require constant connectivity."
            ),
            "proposed_solution": (
                "A Flutter or React Native app with a lightweight TensorFlow "
                "Lite or ONNX model trained on common waste items. Users "
                "photograph an item, get instant bin guidance, and earn "
                "badges for correct sorting."
            ),
            "core_features": [
                "On-device photo classification (recycle / compost / landfill)",
                "Personal waste log with weekly reduction stats",
                "Local drop-off location finder (offline database)",
                "Educational tips per material type",
                "Offline-first with optional cloud sync",
            ],
            "innovative_elements": [
                "Fully on-device AI — no images leave the phone",
                "Gamified waste reduction with streaks and badges",
                "Works in areas with poor connectivity",
            ],
            "recommended_tech_stack": [
                "Flutter / React Native",
                "TensorFlow Lite or ONNX Runtime",
                "SQLite (local)",
                "Python (model training, offline)",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Collect and label waste image dataset",
                "Hours 7–12: Train and export lightweight classification model",
                "Hours 13–20: Build mobile capture and classification UI",
                "Hours 21–24: Add stats dashboard and local drop-off map",
            ],
            "expected_impact": (
                "Reduces household waste contamination and builds better "
                "recycling habits through instant, private feedback."
            ),
            "potential_challenges": [
                "Model accuracy on varied lighting and item angles",
                "Keeping app size small with embedded ML model",
            ],
            "future_scope": [
                "Barcode scanning for packaged goods",
                "Community leaderboards for waste reduction",
                "Municipal waste analytics dashboard",
            ],
            "scores": {
                "Innovation Score": 7,
                "Feasibility Score": 8,
                "Impact Score": 7,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "On-device waste classification is practical but builds on "
                    "existing image-classification concepts."
                ),
                "Feasibility Score": (
                    "A lightweight model and mobile UI can be built in a "
                    "single hackathon weekend."
                ),
                "Impact Score": (
                    "Directly reduces recycling contamination with measurable "
                    "user behavior change."
                ),
                "Hackathon Suitability": (
                    "Clear demo: photograph an item, get instant bin guidance. "
                    "Easy to explain to judges."
                ),
            },
        },
        {
            "title": "AI Resume-Job Matcher for Career Changers",
            "category": "Education",
            "background": (
                "People switching careers struggle to translate their existing "
                "skills into new-industry language. Job boards use keyword "
                "filters that filter out qualified candidates whose resumes "
                "don't mirror exact job descriptions. Existing tools are "
                "expensive subscription services aimed at tech workers."
            ),
            "problem_statement": (
                "Create a free, privacy-respecting web tool that analyzes a "
                "user's resume and a target job description, identifies skill "
                "gaps, suggests rewritten bullet points in industry language, "
                "and recommends free learning resources to bridge gaps."
            ),
            "target_audience": (
                "Career changers, recent graduates, and workers in industries "
                "facing automation."
            ),
            "why_it_matters": (
                "Economic mobility depends on the ability to pivot careers. "
                "Keyword-based filters unfairly exclude capable candidates who "
                "just need help framing their experience."
            ),
            "existing_limitations": (
                "Premium resume tools cost $20+/month; most don't offer "
                "industry translation or free learning-path recommendations."
            ),
            "proposed_solution": (
                "A Python/Flask web app that parses PDF/DOCX resumes, uses "
                "local NLP (spaCy or sentence-transformers) to extract skills, "
                "compares against job descriptions, and outputs a match report "
                "with rewritten phrasing and curated free courses."
            ),
            "core_features": [
                "Resume upload and text extraction (PDF/DOCX/TXT)",
                "Skill extraction and normalization",
                "Job description keyword and competency matching",
                "AI-style rewrite suggestions for bullet points",
                "Free learning resource recommendations per gap",
                "Downloadable match report (PDF)",
            ],
            "innovative_elements": [
                "Focus on career changers, not just tech workers",
                "Completely free with no subscription model",
                "Local processing option for privacy-conscious users",
            ],
            "recommended_tech_stack": [
                "Python (Flask or FastAPI)",
                "spaCy / sentence-transformers",
                "pdfminer.six / python-docx",
                "HTML/Tailwind CSS frontend",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Resume parser and skill extractor",
                "Hours 7–12: Job description matcher and gap analyzer",
                "Hours 13–20: Rewrite suggestions and resource recommender",
                "Hours 21–24: Web UI and PDF report export",
            ],
            "expected_impact": (
                "Helps career changers present transferable skills effectively "
                "and reduces time spent tailoring applications manually."
            ),
            "potential_challenges": [
                "Accurate skill extraction from unstructured resumes",
                "Avoiding generic rewrite suggestions",
            ],
            "future_scope": [
                "LinkedIn profile import",
                "Cover letter generation",
                "Interview question prep based on gaps",
            ],
            "scores": {
                "Innovation Score": 8,
                "Feasibility Score": 8,
                "Impact Score": 8,
                "Hackathon Suitability": 9,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Career-change focus with free local processing is a "
                    "meaningful niche in a crowded resume-tool market."
                ),
                "Feasibility Score": (
                    "NLP skill extraction and text matching are well-understood "
                    "and achievable in 24 hours."
                ),
                "Impact Score": (
                    "Addresses economic mobility and job-access barriers "
                    "directly."
                ),
                "Hackathon Suitability": (
                    "Instant demo value: upload resume, paste job ad, see match "
                    "score and suggestions."
                ),
            },
        },
    ],
    "Healthcare": [
        {
            "title": "Medication Adherence Checker for Elderly Patients",
            "category": "Healthcare",
            "background": (
                "Elderly patients managing multiple medications often miss "
                "doses or take incorrect pills, leading to hospitalizations. "
                "Existing pill organizers and reminder apps require "
                "smartphone literacy that many seniors lack."
            ),
            "problem_statement": (
                "Build a simple, voice-first medication reminder system using a "
                "low-cost Raspberry Pi or old Android tablet that announces "
                "dose times, confirms intake via a physical button press, and "
                "alerts a family caregiver if a dose is missed."
            ),
            "target_audience": (
                "Elderly patients with multiple prescriptions and their family "
                "caregivers."
            ),
            "why_it_matters": (
                "Medication non-adherence causes preventable hospital visits. "
                "A simple, non-smartphone solution reaches seniors who are "
                "excluded by app-based reminders."
            ),
            "existing_limitations": (
                "Smart pillboxes cost $100+; reminder apps assume smartphone "
                "ownership and digital literacy."
            ),
            "proposed_solution": (
                "A Raspberry Pi with a speaker and large physical buttons. It "
                "speaks reminders aloud, waits for button confirmation, logs "
                "adherence, and sends an SMS to a caregiver if a dose is "
                "missed for more than 30 minutes."
            ),
            "core_features": [
                "Voice announcements for dose times",
                "Physical button press to confirm intake",
                "Adherence log stored locally",
                "SMS alert to caregiver on missed doses",
                "Simple setup with large, labeled buttons",
            ],
            "innovative_elements": [
                "Voice-first interface for non-smartphone users",
                "Low-cost hardware using repurposed devices",
                "Caregiver alert loop without requiring senior to use an app",
            ],
            "recommended_tech_stack": [
                "Python (Raspberry Pi)",
                "gTTS or espeak (text-to-speech)",
                "Twilio API (SMS alerts)",
                "SQLite (adherence log)",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Voice reminder scheduler with button confirmation",
                "Hours 7–12: Local adherence logging and missed-dose detection",
                "Hours 13–20: Caregiver SMS alert integration",
                "Hours 21–24: Hardware enclosure and voice tuning",
            ],
            "expected_impact": (
                "Improves medication adherence for seniors and gives caregivers "
                "peace of mind without complex technology."
            ),
            "potential_challenges": [
                "Reliable voice recognition vs. simple button press",
                "SMS cost for caregiver alerts",
            ],
            "future_scope": [
                "Multiple medication schedules per day",
                "Refill reminders based on pill count",
                "Doctor portal for adherence reports",
            ],
            "scores": {
                "Innovation Score": 8,
                "Feasibility Score": 7,
                "Impact Score": 9,
                "Hackathon Suitability": 7,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Voice-first hardware for seniors is under-served compared "
                    "to app-based solutions."
                ),
                "Feasibility Score": (
                    "Requires hardware (Raspberry Pi) which may not be available "
                    "at all hackathons."
                ),
                "Impact Score": (
                    "Directly prevents hospitalizations from missed medications."
                ),
                "Hackathon Suitability": (
                    "Demoable with a laptop simulating the Pi; hardware adds "
                    "logistics but impressive visual."
                ),
            },
        },
    ],
    "Education": [
        {
            "title": "Offline Peer-Tutoring Marketplace for Rural Schools",
            "category": "Education",
            "background": (
                "Rural schools often lack access to qualified tutors in "
                "specialized subjects. Students have internet intermittently "
                "but cannot rely on live video tutoring platforms."
            ),
            "problem_statement": (
                "Create an offline-first peer-tutoring platform where students "
                "can post subject questions, earn credits by answering peers' "
                "questions, and sync with a central server when connectivity "
                "returns. Works on low-end Android devices via local Wi-Fi."
            ),
            "target_audience": (
                "Rural high-school students, teachers facilitating peer "
                "learning, and NGOs running education programs."
            ),
            "why_it_matters": (
                "Peer instruction improves learning outcomes and builds "
                "confidence. An offline-capable platform reaches students "
                "excluded by always-online tutoring apps."
            ),
            "existing_limitations": (
                "Most tutoring platforms require stable high-speed internet "
                "and payment, which rural students often lack."
            ),
            "proposed_solution": (
                "A Flutter or React Native app with a local SQLite database. "
                "Students post text/photo questions, peers answer, and a "
                "reputation system rewards helpful answers. Data syncs to a "
                "central server when the device connects to school Wi-Fi."
            ),
            "core_features": [
                "Post questions with text or photo",
                "Peer answers with upvote ranking",
                "Credit/reputation system for helpers",
                "Local-first database with sync-on-connect",
                "Teacher moderation dashboard",
            ],
            "innovative_elements": [
                "Offline-first tutoring for intermittent connectivity",
                "Student-to-student credit economy instead of payments",
                "Works on low-end Android devices",
            ],
            "recommended_tech_stack": [
                "Flutter / React Native",
                "SQLite (local)",
                "Python (Flask sync server)",
                "Local Wi-Fi hotspot mode",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Question/answer data model and local UI",
                "Hours 7–12: Reputation system and upvoting",
                "Hours 13–20: Offline-first sync logic",
                "Hours 21–24: Teacher moderation view and testing",
            ],
            "expected_impact": (
                "Expands academic support in rural areas and encourages "
                "collaborative learning without internet dependency."
            ),
            "potential_challenges": [
                "Preventing low-quality answers without moderation",
                "Sync conflict resolution when multiple devices update",
            ],
            "future_scope": [
                "Audio questions for low-literacy students",
                "Offline content library (Khan Academy lite)",
                "School-wide leaderboards",
            ],
            "scores": {
                "Innovation Score": 8,
                "Feasibility Score": 8,
                "Impact Score": 9,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Offline-first peer-to-peer education is a novel approach "
                    "to the digital-divide problem."
                ),
                "Feasibility Score": (
                    "Local database and sync logic are achievable in 24 hours "
                    "with familiar mobile tools."
                ),
                "Impact Score": (
                    "Directly addresses educational inequality in rural areas."
                ),
                "Hackathon Suitability": (
                    "Strong social-impact narrative; demo works without "
                    "internet which impresses judges."
                ),
            },
        },
    ],
    "FinTech": [
        {
            "title": "Subscription Tracker for Shared Households",
            "category": "Finance",
            "background": (
                "Roommates and shared households often forget who pays for "
                "which streaming, utility, or grocery subscription. Money "
                "goes uncollected, causing tension and wasted spend."
            ),
            "problem_statement": (
                "Build a lightweight shared-subscription manager where "
                "household members can add recurring bills, split costs "
                "equally or by custom shares, track payments, and get "
                "reminders before renewal dates."
            ),
            "target_audience": (
                "College roommates, shared apartments, co-living spaces, and "
                "families managing shared expenses."
            ),
            "why_it_matters": (
                "Shared expenses cause friction in households. A transparent "
                "tracker prevents missed payments and unused subscriptions "
                "from draining budgets."
            ),
            "existing_limitations": (
                "Expense-splitting apps focus on one-off bills, not recurring "
                "subscriptions with renewal reminders and multi-member splits."
            ),
            "proposed_solution": (
                "A PWA (Progressive Web App) where members join a household "
                "via invite code, add subscriptions with cost and frequency, "
                "mark payments as settled, and receive email reminders before "
                "each renewal."
            ),
            "core_features": [
                "Household creation with invite codes",
                "Add recurring subscriptions (amount, frequency, renewal date)",
                "Equal or custom-amount cost splitting",
                "Payment settlement tracking",
                "Email reminders before renewals",
                "Dashboard showing total household spend",
            ],
            "innovative_elements": [
                "Focus on recurring subscriptions, not just one-off expenses",
                "Household-level view with per-member balance",
                "Lightweight PWA — no app store needed",
            ],
            "recommended_tech_stack": [
                "Python (Flask/FastAPI backend)",
                "HTML/Tailwind CSS (PWA frontend)",
                "PostgreSQL or SQLite",
                "SendGrid/SMTP (email reminders)",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Household model and subscription CRUD",
                "Hours 7–12: Member joins, cost splitting, payment tracking",
                "Hours 13–20: Renewal reminders and dashboard",
                "Hours 21–24: PWA manifest, testing, pitch prep",
            ],
            "expected_impact": (
                "Reduces household financial friction and uncovers unused "
                "subscriptions that waste money."
            ),
            "potential_challenges": [
                "Handling members who don't pay on time",
                "Currency and timezone differences",
            ],
            "future_scope": [
                "Bank API integration for automatic detection",
                "Group purchase voting",
                "Settlement via PayPal/Venmo links",
            ],
            "scores": {
                "Innovation Score": 6,
                "Feasibility Score": 9,
                "Impact Score": 6,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Subscription tracking is a known concept; the household "
                    "recurring focus is a modest twist."
                ),
                "Feasibility Score": (
                    "CRUD app with email reminders is straightforward and fast "
                    "to build."
                ),
                "Impact Score": (
                    "Saves money for households but addresses a relatively "
                    "minor pain point."
                ),
                "Hackathon Suitability": (
                    "Easy to demo and explain; relatable to judges who have "
                    "roommates."
                ),
            },
        },
    ],
    "Cybersecurity": [
        {
            "title": "Phishing Email Detector for Non-Profits",
            "category": "Cybersecurity",
            "background": (
                "Small non-profits and community organizations are frequent "
                "phishing targets but cannot afford enterprise email security "
                "gateways. Staff often lack security training."
            ),
            "problem_statement": (
                "Build a desktop or browser extension tool that lets users "
                "paste suspicious email content and receive an instant risk "
                "score with highlighted red flags (urgency, sender mismatch, "
                "suspicious links) and recommended next steps."
            ),
            "target_audience": (
                "Non-profit staff, volunteers, small-business owners, and "
                "senior citizens unfamiliar with phishing tactics."
            ),
            "why_it_matters": (
                "Phishing causes data breaches and financial loss. A free, "
                "easy-to-use checker empowers under-resourced organizations "
                "to protect themselves."
            ),
            "existing_limitations": (
                "Enterprise phishing filters are expensive; consumer tools "
                "assume technical knowledge to interpret results."
            ),
            "proposed_solution": (
                "A Python desktop app (CustomTkinter or PyWebView) that "
                "analyzes pasted email headers and body using heuristic rules "
                "(suspicious links, urgency keywords, mismatched sender "
                "domains) and displays a visual risk report."
            ),
            "core_features": [
                "Paste email content for analysis",
                "Risk score (low/medium/high)",
                "Highlighted red flags in the original text",
                "Recommended actions (delete, report, verify)",
                "Local history of checked emails",
                "No data sent to external servers",
            ],
            "innovative_elements": [
                "Privacy-first — email content never leaves the machine",
                "Plain-language explanations for non-technical users",
                "Desktop tool for organizations without IT staff",
            ],
            "recommended_tech_stack": [
                "Python (CustomTkinter or Tkinter)",
                "Regex/heuristic rule engine",
                "Local JSON history store",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Heuristic detection rules and risk scoring",
                "Hours 7–12: UI with highlighted red flags",
                "Hours 13–20: Local history and recommended actions",
                "Hours 21–24: Packaging and non-profit user testing",
            ],
            "expected_impact": (
                "Reduces successful phishing attacks on vulnerable "
                "organizations through accessible education and detection."
            ),
            "potential_challenges": [
                "False positives on legitimate urgent emails",
                "Keeping heuristic rules updated for new phishing patterns",
            ],
            "future_scope": [
                "Integration with common email clients",
                "Community-submitted phishing example database",
                "Mini security-training module",
            ],
            "scores": {
                "Innovation Score": 7,
                "Feasibility Score": 9,
                "Impact Score": 8,
                "Hackathon Suitability": 9,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Privacy-first desktop phishing checker is a practical "
                    "niche not well served by enterprise tools."
                ),
                "Feasibility Score": (
                    "Heuristic email analysis is simple to implement and test "
                    "quickly."
                ),
                "Impact Score": (
                    "Directly protects under-resourced organizations from a "
                    "common attack vector."
                ),
                "Hackathon Suitability": (
                    "Instant demo: paste suspicious email, get risk score and "
                    "explanation. Very judge-friendly."
                ),
            },
        },
    ],
    "Agriculture": [
        {
            "title": "Crop Disease Photo Diagnostic for Small Farmers",
            "category": "Agriculture",
            "background": (
                "Smallholder farmers often cannot identify crop diseases early "
                "enough, losing harvests. Agronomists are scarce and mobile "
                "data is expensive in rural areas."
            ),
            "problem_statement": (
                "Create an offline-capable mobile tool where farmers photograph "
                "crop leaves and receive likely disease identification plus "
                "low-cost, locally available treatment suggestions, all "
                "without using mobile data."
            ),
            "target_audience": (
                "Smallholder farmers, agricultural extension workers, and "
                "rural farming cooperatives."
            ),
            "why_it_matters": (
                "Early disease detection saves harvests and income. Offline "
                "capability ensures the tool works where connectivity is "
                "poor or expensive."
            ),
            "existing_limitations": (
                "Plant-ID apps require constant internet and often don't "
                "cover local crop varieties or regional diseases."
            ),
            "proposed_solution": (
                "A Flutter or React Native app with a bundled lightweight "
                "image model (TensorFlow Lite). Farmers photograph affected "
                "leaves, get instant likely-disease results, and see organic "
                "or low-cost treatment options stored locally."
            ),
            "core_features": [
                "Offline photo capture and disease classification",
                "Crop-specific disease library",
                "Low-cost treatment suggestions",
                "Local history of diagnoses",
                "Works without mobile data",
            ],
            "innovative_elements": [
                "Fully offline agricultural diagnostics",
                "Focus on locally available, low-cost treatments",
                "Designed for low-end smartphones",
            ],
            "recommended_tech_stack": [
                "Flutter / React Native",
                "TensorFlow Lite (leaf disease model)",
                "SQLite (local disease/treatment database)",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Curate crop disease image dataset",
                "Hours 7–12: Train and export lightweight model",
                "Hours 13–20: Build photo capture and result UI",
                "Hours 21–24: Add treatment library and offline testing",
            ],
            "expected_impact": (
                "Reduces crop loss through early disease detection and "
                "accessible treatment guidance."
            ),
            "potential_challenges": [
                "Model accuracy across lighting conditions and crop varieties",
                "App size with embedded model",
            ],
            "future_scope": [
                "Weather-based disease risk alerts",
                "Extension-worker dashboard",
                "Regional crop variety expansion",
            ],
            "scores": {
                "Innovation Score": 8,
                "Feasibility Score": 7,
                "Impact Score": 9,
                "Hackathon Suitability": 7,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Offline agricultural AI addresses a real gap for "
                    "smallholder farmers."
                ),
                "Feasibility Score": (
                    "Requires model training and mobile integration, which is "
                    "doable but tight for 24 hours."
                ),
                "Impact Score": (
                    "Directly protects farmer income and food security."
                ),
                "Hackathon Suitability": (
                    "Strong social impact; hardware/offline demo needs "
                    "preparation but is compelling."
                ),
            },
        },
    ],
    "Climate Change": [
        {
            "title": "Community Carbon Footprint Tracker",
            "category": "Sustainability",
            "background": (
                "Individuals want to reduce their carbon footprint but lack "
                "simple tools to track emissions from daily activities like "
                "transport, energy, and food."
            ),
            "problem_statement": (
                "Build a web app where users log daily activities (commute "
                "mode, meals, energy use) and get a visualized carbon "
                "footprint with personalized reduction suggestions."
            ),
            "target_audience": (
                "Environmentally conscious individuals, eco-clubs, and "
                "sustainability-focused workplaces."
            ),
            "why_it_matters": (
                "Behavior change starts with measurement. Making emissions "
                "visible helps people reduce their personal carbon footprint."
            ),
            "existing_limitations": (
                "Many carbon calculators are one-time surveys, not ongoing "
                "trackers with actionable suggestions."
            ),
            "proposed_solution": (
                "A React or Vue web app with activity logging, emission "
                "factor calculations, charts, and weekly reduction tips "
                "tailored to the user's highest-impact activities."
            ),
            "core_features": [
                "Daily activity logging (transport, energy, food, purchases)",
                "Carbon footprint calculation with emission factors",
                "Visual charts (weekly/monthly trends)",
                "Personalized reduction suggestions",
                "Goal setting and progress badges",
            ],
            "innovative_elements": [
                "Ongoing tracker rather than one-time calculator",
                "Actionable suggestions tied to user's actual data",
                "Simple, non-judgmental interface",
            ],
            "recommended_tech_stack": [
                "React or Vue.js",
                "Python (Flask/FastAPI) or Node.js backend",
                "Chart.js or Recharts",
                "SQLite/PostgreSQL",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Activity logging and emission calculation",
                "Hours 7–12: Charts and footprint visualization",
                "Hours 13–20: Personalized suggestions and goals",
                "Hours 21–24: Badges, polish, and pitch prep",
            ],
            "expected_impact": (
                "Helps users reduce personal emissions through awareness and "
                "tracked progress."
            ),
            "potential_challenges": [
                "Accurate emission factors for diverse activities",
                "User motivation to log daily",
            ],
            "future_scope": [
                "Household or team footprint aggregation",
                "Integration with utility APIs",
                "Carbon-offset marketplace",
            ],
            "scores": {
                "Innovation Score": 6,
                "Feasibility Score": 9,
                "Impact Score": 7,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Carbon trackers exist; the ongoing tracker angle is a "
                    "moderate improvement."
                ),
                "Feasibility Score": (
                    "Straightforward web app with charts; easy to build fast."
                ),
                "Impact Score": (
                    "Individual behavior change has measurable but limited "
                    "scale."
                ),
                "Hackathon Suitability": (
                    "Clean demo: log activities, see footprint and tips."
                ),
            },
        },
    ],
    "Smart Cities": [
        {
            "title": "Accessible-Route Planner for Wheelchair Users",
            "category": "Smart Cities",
            "background": (
                "Wheelchair users and people with mobility challenges cannot "
                "rely on standard mapping apps, which don't account for curb "
                "cuts, elevator outages, or steep inclines."
            ),
            "problem_statement": (
                "Create a community-driven route planner that lets users "
                "report and view accessibility barriers (missing curb cuts, "
                "broken elevators, steep ramps) and generates wheelchair-"
                "friendly routes."
            ),
            "target_audience": (
                "Wheelchair users, people with mobility impairments, parents "
                "with strollers, and accessibility advocates."
            ),
            "why_it_matters": (
                "Independent mobility is a basic right. Crowdsourced "
                "accessibility data fills gaps that official maps miss."
            ),
            "existing_limitations": (
                "Mainstream map apps lack granular accessibility data; "
                "existing accessibility apps have sparse coverage."
            ),
            "proposed_solution": (
                "A web or mobile app with a map interface where users drop "
                "pins for accessibility issues, vote on severity, and request "
                "wheelchair-friendly routes between two points."
            ),
            "core_features": [
                "Map-based barrier reporting (photo + description)",
                "Community voting on barrier severity",
                "Wheelchair-friendly route generation",
                "Accessibility heatmap view",
                "Municipal export for city planners",
            ],
            "innovative_elements": [
                "Community-driven accessibility data",
                "Route optimization for mobility needs (not just distance)",
                "Export for city planning action",
            ],
            "recommended_tech_stack": [
                "React Native or Flutter",
                "Leaflet.js or Mapbox (offline tiles option)",
                "Python (Flask/FastAPI backend)",
                "PostgreSQL with PostGIS",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Map interface and barrier reporting",
                "Hours 7–12: Community voting and severity scoring",
                "Hours 13–20: Accessible route generation",
                "Hours 21–24: Heatmap and municipal export",
            ],
            "expected_impact": (
                "Improves independent mobility and pressures cities to fix "
                "accessibility barriers."
            ),
            "potential_challenges": [
                "Getting enough initial barrier reports for useful coverage",
                "Route algorithm complexity with accessibility constraints",
            ],
            "future_scope": [
                "Integration with public-transit accessibility",
                "Real-time elevator status from building managers",
                "Navigation voice guidance",
            ],
            "scores": {
                "Innovation Score": 8,
                "Feasibility Score": 7,
                "Impact Score": 8,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Community accessibility mapping with route generation is "
                    "meaningfully different from standard map apps."
                ),
                "Feasibility Score": (
                    "Map integration and routing add complexity but are "
                    "achievable with existing libraries."
                ),
                "Impact Score": (
                    "Directly improves daily life for people with mobility "
                    "challenges."
                ),
                "Hackathon Suitability": (
                    "Strong social-impact story; map demo is visually "
                    "impressive to judges."
                ),
            },
        },
    ],
    "Social Impact": [
        {
            "title": "Community Food Surplus Redistribution Platform",
            "category": "Social Impact",
            "background": (
                "Small restaurants and bakeries discard edible food daily "
                "while local shelters face food shortages. Existing apps "
                "target large chains and charge commissions."
            ),
            "problem_statement": (
                "Build a zero-commission platform connecting small food "
                "vendors with nearby shelters for same-day surplus food "
                "pickup."
            ),
            "target_audience": (
                "Independent food vendors, shelters, food banks, and "
                "volunteer coordinators."
            ),
            "why_it_matters": (
                "Reduces food waste and feeds people in need without cost "
                "barriers for small vendors."
            ),
            "existing_limitations": (
                "Current apps focus on chains, charge commissions, and have "
                "complex onboarding for small vendors."
            ),
            "proposed_solution": (
                "A simple web app where vendors post surplus listings with "
                "expiry time, shelters claim them, and volunteers coordinate "
                "pickups."
            ),
            "core_features": [
                "Vendor surplus listings with photos and expiry",
                "Shelter feed to browse and claim food",
                "Pickup scheduling and confirmation",
                "Expiry notifications",
                "Impact tracker (meals saved)",
            ],
            "innovative_elements": [
                "Zero-commission model for small vendors",
                "Hyper-local same-day matching",
                "Simple enough to build and demo in 24 hours",
            ],
            "recommended_tech_stack": [
                "Python (Flask/FastAPI)",
                "JavaScript (Vanilla or React)",
                "SQLite",
                "Leaflet.js (optional map)",
            ],
            "mvp_roadmap": [
                "Hours 1–4: Vendor listing and shelter claim feed",
                "Hours 5–12: Pickup scheduling and confirmation",
                "Hours 13–20: Expiry notifications and impact tracker",
                "Hours 21–24: UI polish and demo prep",
            ],
            "expected_impact": (
                "Reduces food waste from small vendors and provides meals to "
                "local shelters."
            ),
            "potential_challenges": [
                "Food-safety liability concerns",
                "Timely pickup coordination",
            ],
            "future_scope": [
                "Delivery volunteer network",
                "Multi-city expansion",
            ],
            "scores": {
                "Innovation Score": 7,
                "Feasibility Score": 9,
                "Impact Score": 8,
                "Hackathon Suitability": 9,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Food redistribution is known; zero-commission small-vendor "
                    "focus differentiates it."
                ),
                "Feasibility Score": (
                    "Simple CRUD with scheduling fits easily in 24 hours."
                ),
                "Impact Score": (
                    "Directly reduces waste and feeds people with measurable "
                    "outcomes."
                ),
                "Hackathon Suitability": (
                    "Clear problem, working demo, easy pitch to judges."
                ),
            },
        },
    ],
    "Open Innovation": [
        {
            "title": "Local Skill-Share Time Bank",
            "category": "Community",
            "background": (
                "People have skills to offer but no money to pay for services. "
                "A time bank lets neighbors exchange services hour-for-hour "
                "without cash."
            ),
            "problem_statement": (
                "Build a neighborhood time-bank platform where members offer "
                "skills (tutoring, repairs, cooking), earn time credits for "
                "helping, and spend credits on services from others."
            ),
            "target_audience": (
                "Neighborhood communities, retirees, students, and "
                "cash-constrained families."
            ),
            "why_it_matters": (
                "Builds community resilience and helps people access services "
                "they cannot afford."
            ),
            "existing_limitations": (
                "Existing time-bank platforms are outdated, hard to use, or "
                "require organizational setup."
            ),
            "proposed_solution": (
                "A simple PWA where members create skill listings, log hours "
                "helped, browse available services, and request help using "
                "time credits."
            ),
            "core_features": [
                "Member profiles with skill offerings",
                "Time-credit earning and spending",
                "Service request and matching",
                "Hour logging and verification",
                "Community feed",
            ],
            "innovative_elements": [
                "Cash-free local economy",
                "Simple PWA for low-tech users",
                "Builds neighborhood trust",
            ],
            "recommended_tech_stack": [
                "PWA (HTML/Tailwind CSS)",
                "Python (Flask/FastAPI)",
                "SQLite",
            ],
            "mvp_roadmap": [
                "Hours 1–6: Member profiles and skill listings",
                "Hours 7–12: Time-credit logic and service requests",
                "Hours 13–20: Hour logging and verification",
                "Hours 21–24: Community feed and polish",
            ],
            "expected_impact": (
                "Strengthens community ties and provides service access "
                "without money."
            ),
            "potential_challenges": [
                "Preventing credit abuse or fake hours",
                "Getting initial community adoption",
            ],
            "future_scope": [
                "Mobile app with push notifications",
                "Organization/school time banks",
                "Local business partnerships",
            ],
            "scores": {
                "Innovation Score": 7,
                "Feasibility Score": 9,
                "Impact Score": 7,
                "Hackathon Suitability": 8,
            },
            "score_explanations": {
                "Innovation Score": (
                    "Time banks are a known concept; a simple modern PWA makes "
                    "them accessible again."
                ),
                "Feasibility Score": (
                    "CRUD app with credit logic is fast to build."
                ),
                "Impact Score": (
                    "Builds community resilience and service access."
                ),
                "Hackathon Suitability": (
                    "Easy to demo and explain; strong community narrative."
                ),
            },
        },
    ],
}

# Add remaining themes by reusing/transforming existing templates for variety
_FALLBACK_THEMES = [
    "Machine Learning", "FinTech", "Cybersecurity", "Agriculture",
    "Smart Cities", "Social Impact", "Open Innovation",
]


def _variants_for_theme(theme: str) -> list[dict[str, Any]]:
    """Return templates for a theme, generating variants if theme has few."""
    base = _TEMPLATES.get(theme)
    if base:
        return base
    # For themes not explicitly defined, create a reasonable variant from
    # the closest existing theme or generate a generic high-quality template.
    source_theme = "Social Impact" if theme in ("Open Innovation",) else "Education"
    source = _TEMPLATES[source_theme][0]
    variant = dict(source)
    variant["title"] = f"{theme} Community Assistance Platform"
    variant["category"] = theme
    variant["background"] = (
        f"Communities working in {theme} often lack accessible, "
        "affordable digital tools tailored to their specific workflows."
    )
    variant["problem_statement"] = (
        f"Create a practical {theme.lower()} tool that helps local "
        "organizations manage their core activities, track progress, and "
        "demonstrate impact to stakeholders."
    )
    variant["target_audience"] = f"Local {theme} organizations and volunteers"
    variant["why_it_matters"] = (
        f"Affordable {theme.lower()} tools strengthen community organizations "
        "and improve service delivery."
    )
    variant["existing_limitations"] = (
        "Enterprise software is expensive; free tools are often generic and "
        "hard to adopt."
    )
    variant["proposed_solution"] = (
        f"A lightweight web app for {theme.lower()} workflow management with "
        "task tracking, progress reporting, and stakeholder dashboards."
    )
    variant["core_features"] = [
        "Task and project management",
        "Progress tracking and reporting",
        "Stakeholder dashboard",
        "Local data storage",
        "Simple onboarding",
    ]
    variant["innovative_elements"] = [
        "Tailored to a specific community sector",
        "Free and easy to adopt",
        "Works offline-first",
    ]
    variant["recommended_tech_stack"] = [
        "Python (Flask)",
        "HTML/Tailwind CSS",
        "SQLite",
    ]
    variant["mvp_roadmap"] = [
        "Hours 1–6: Core data model and task UI",
        "Hours 7–12: Progress tracking and reporting",
        "Hours 13–20: Stakeholder dashboard",
        "Hours 21–24: Polish and demo prep",
    ]
    variant["expected_impact"] = (
        f"Helps {theme.lower()} organizations operate more efficiently."
    )
    variant["potential_challenges"] = [
        "Domain-specific feature prioritization",
        "User adoption",
    ]
    variant["future_scope"] = [
        "Mobile app",
        "Advanced analytics",
    ]
    variant["scores"] = {
        "Innovation Score": 6,
        "Feasibility Score": 8,
        "Impact Score": 7,
        "Hackathon Suitability": 8,
    }
    variant["score_explanations"] = {
        "Innovation Score": "A practical sector-specific tool.",
        "Feasibility Score": "Standard web app, easy to build.",
        "Impact Score": "Direct community benefit.",
        "Hackathon Suitability": "Clear demo and pitch.",
    }
    return [variant]


# ---------------------------------------------------------------------------
# Generator
# ---------------------------------------------------------------------------


class LocalGenerator:
    """Generates hackathon problems locally without any API."""

    def __init__(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)

    def generate(
        self,
        theme: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
        count: int,
        extra_instructions: str = "",
    ) -> List[Dict[str, Any]]:
        """Return `count` problem dicts, fully offline."""
        templates = _variants_for_theme(theme)
        problems: List[Dict[str, Any]] = []

        for i in range(count):
            base = self._rng.choice(templates) if len(templates) > 1 else templates[0]
            problem = self._build_problem(
                base, theme, difficulty, duration, team_size, technologies, i + 1
            )
            problems.append(problem)
        return problems

    def _build_problem(
        self,
        base: dict[str, Any],
        theme: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
        variant_index: int,
    ) -> Dict[str, Any]:
        # Customize based on constraints
        title = base["title"]
        if variant_index > 1:
            title = f"{title} (Variant {variant_index})"

        difficulty_note = self._difficulty_note(difficulty)
        duration_note = self._duration_note(duration)
        team_note = self._team_note(team_size)
        tech_note = self._tech_note(technologies)

        scores = dict(base.get("scores", {}))
        # Slightly adjust scores by difficulty
        if difficulty == "Beginner":
            for k in scores:
                scores[k] = min(10, scores.get(k, 5) + 1)
        elif difficulty == "Advanced":
            for k in scores:
                scores[k] = max(1, scores.get(k, 5) - 1)

        problem: Dict[str, Any] = {
            "title": title,
            "category": base.get("category", theme),
            "difficulty": difficulty,
            "theme": theme,
            "background": base.get("background", ""),
            "problem_statement": base.get("problem_statement", ""),
            "target_audience": base.get("target_audience", ""),
            "why_it_matters": base.get("why_it_matters", ""),
            "existing_limitations": base.get("existing_limitations", ""),
            "proposed_solution": base.get("proposed_solution", ""),
            "core_features": list(base.get("core_features", [])),
            "innovative_elements": list(base.get("innovative_elements", [])),
            "recommended_tech_stack": list(base.get("recommended_tech_stack", [])),
            "mvp_roadmap": list(base.get("mvp_roadmap", [])),
            "expected_impact": base.get("expected_impact", ""),
            "potential_challenges": list(base.get("potential_challenges", [])),
            "future_scope": list(base.get("future_scope", [])),
            "scores": scores,
            "score_explanations": dict(base.get("score_explanations", {})),
            "is_demo": False,
            "_duration": duration,
            "_team_size": team_size,
            "_technologies": technologies,
        }

        # Append constraint notes to relevant fields
        problem["proposed_solution"] += f"\n\n{tech_note}"
        problem["mvp_roadmap"].append(
            f"Constraint check: {difficulty_note} {duration_note} {team_note}"
        )

        return problem

    @staticmethod
    def _difficulty_note(difficulty: str) -> str:
        return {
            "Beginner": "Beginner: uses familiar tools and simple architecture.",
            "Intermediate": "Intermediate: moderate scope with one or two integrations.",
            "Advanced": "Advanced: broader scope, suitable for strong technical teams.",
        }.get(difficulty, "")

    @staticmethod
    def _duration_note(duration: str) -> str:
        return {
            "6 hours": "6-hour hackathon: MVP focuses on the single core feature.",
            "12 hours": "12-hour hackathon: core feature plus basic polish.",
            "24 hours": "24-hour hackathon: full MVP with core features working.",
            "48 hours": "48-hour hackathon: MVP plus edge-case handling.",
            "72 hours": "72-hour hackathon: polished MVP with extra features.",
        }.get(duration, "")

    @staticmethod
    def _team_note(team_size: str) -> str:
        return {
            "Solo": "Solo: scoped for one person to complete end-to-end.",
            "2 members": "2 members: split between frontend and backend.",
            "3 members": "3 members: frontend, backend, and design/QA.",
            "4 members": "4 members: dedicated roles for UI, API, data, and testing.",
            "5+ members": "5+ members: parallel workstreams with integration point.",
        }.get(team_size, "")

    @staticmethod
    def _tech_note(technologies: List[str]) -> str:
        if not technologies or "No Preference" in technologies:
            return "Tech stack: use whatever the team knows best."
        return "Tech stack: prioritize " + ", ".join(technologies) + " where applicable."

    # ------------------------------------------------------------------
    # Async-compatible wrapper (mirrors GroqService.run_async signature)
    # ------------------------------------------------------------------
    def generate_async(
        self,
        root: Any,
        on_success: Callable[[List[Dict[str, Any]]], None],
        on_error: Callable[[str], None],
        **kwargs,
    ) -> Any:
        """Run generation synchronously but deliver via root.after for UI safety."""
        import threading

        def target() -> None:
            try:
                result = self.generate(**kwargs)
            except Exception as exc:  # noqa: BLE001
                root.after(0, lambda: on_error(str(exc)))
                return
            root.after(0, lambda: on_success(result))

        thread = threading.Thread(target=target, daemon=True)
        thread.start()
        return thread

    def generate_blueprint(
        self,
        title: str,
        category: str,
        problem_statement: str,
        difficulty: str,
        duration: str,
        team_size: str,
        technologies: List[str],
    ) -> Dict[str, Any]:
        """Produce a local solution blueprint without any external API."""
        techs = ", ".join(technologies) if technologies else "No preference"
        return {
            "architecture": (
                f"Simple layered architecture suitable for {duration} by {team_size}. "
                f"Frontend: lightweight UI (web or mobile). Backend: minimal API "
                f"using Python. Data: SQLite stored locally. Avoids microservices "
                f"and unnecessary complexity."
            ),
            "frontend_components": [
                "Home/dashboard view",
                "Problem submission form",
                "Results/detail view",
                "Navigation bar",
            ],
            "backend_architecture": (
                f"Single Python service ({techs}) handling core logic, "
                f"data validation, and local storage. REST endpoints for "
                f"CRUD operations. No external API dependencies."
            ),
            "database_schema": [
                "problems (id, title, category, difficulty, content, scores, created_at)",
                "users (id, name, role) — optional for multi-user",
                "submissions (id, problem_id, user_id, status, created_at)",
            ],
            "api_requirements": [
                "GET /problems — list all problems",
                "GET /problems/:id — get a single problem",
                "POST /problems — create a new problem",
                "POST /submissions — record a submission attempt",
            ],
            "ai_integration": (
                "No external AI. All logic is local and template-based, so "
                "there are no API costs, rate limits, or network dependencies."
            ),
            "main_features": [
                "Core problem statement features",
                "Save/delete/search problems",
                "Export Markdown and TXT",
                "Clipboard copy",
            ],
            "development_milestones": [
                f"Hour 1-{max(2, int(duration.split()[0]) // 4)}: Setup and data model",
                f"Hour {max(2, int(duration.split()[0]) // 4) + 1}-{max(4, int(duration.split()[0]) // 2)}: Core features",
                f"Hour {max(4, int(duration.split()[0]) // 2) + 1}-{int(duration.split()[0]) - 2}: Polish and testing",
                f"Hour {int(duration.split()[0]) - 1}-{duration.split()[0]}: Demo prep",
            ],
            "mvp_scope": [
                "Generate problem statement",
                "Save to SQLite",
                "Export to Markdown/TXT",
                "Copy to clipboard",
            ],
            "deployment_strategy": (
                "Run locally on a laptop or deploy as a single-container "
                "Docker app. No cloud services required."
            ),
        }

    def test_connection(self, timeout: int = 10) -> Dict[str, Any]:
        """Always succeeds — local generator needs no external service."""
        return {
            "ok": True,
            "message": "Local generator ready (offline mode)",
            "model": "local-template-engine",
        }

    def is_configured(self) -> bool:
        return True

    def configure(self, api_key: Optional[str], model: Optional[str]) -> None:
        """No-op: local generator has no external config."""
        return None
