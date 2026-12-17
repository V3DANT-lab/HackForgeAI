# HackForge AI

<p align="center">
  <b>AI-powered hackathon problem statement generator — a premium, lightweight desktop
  application for students, developers and hackathon participants.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/CustomTkinter-GUI-purple?logo=tkinter" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/Groq-Optional%20AI-orange?logo=groq" alt="Groq" />
  <img src="https://img.shields.io/badge/SQLite-Database-lightgrey?logo=sqlite" alt="SQLite" />
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License" />
  <img src="https://img.shields.io/badge/Status-Stable-brightgreen" alt="Status" />
</p>

---

## 🚀 About HackForge AI

**HackForge AI** is an offline-first desktop application that generates structured hackathon problem statements, evaluates ideas, and exports challenge blueprints — built for students, developers, and hackathon participants who need fast, high-quality problem statements without the setup overhead.

Designed to run on low-spec Linux laptops (4 GB RAM), it requires no browser, no heavy rendering engine, and no unnecessary animations. The app works entirely offline by default — Groq cloud AI is optional and only used when you explicitly configure an API key.

### What it does
- **Generates** structured hackathon problem statements from theme, difficulty, duration, team size, and technologies
- **Evaluates** pasted ideas with scores, improvements, and a pitch
- **Saves** problems persistently to a local SQLite database with search, delete, and details
- **Exports** results to Markdown or TXT, copies to clipboard, and generates solution blueprints
- **Works offline** using a built-in local problem generator — no API key or internet required

---

## ✨ Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | **Dashboard** | SQLite statistics, quick generate action, recent problems, connection status |
| 2 | **Generate Problems** | Theme, difficulty, duration, team size, technologies, count, and optional instructions — works offline by default |
| 3 | **Results** | Save, copy, export Markdown/TXT, solution blueprint, full details view |
| 4 | **Idea Evaluator** | Paste an idea → scores, improvements, pitch — works offline |
| 5 | **Saved Problems** | Persistent SQLite storage with search, delete, and details |
| 6 | **Winning Tips** | Before/during/after hackathon advice, stand-out guide, suggested timeline |
| 7 | **Settings** | Optional API key, model selection, connection test, offline/local mode |
| 8 | **Demo Mode** | Fully works without a Groq API key using labelled demo data |

---

## 🛠 Technology Stack

<table>
  <tr>
    <td><b>Layer</b></td>
    <td><b>Technology</b></td>
    <td><b>Purpose</b></td>
  </tr>
  <tr>
    <td>GUI</td>
    <td>CustomTkinter</td>
    <td>Modern desktop interface</td>
  </tr>
  <tr>
    <td>Language</td>
    <td>Python 3</td>
    <td>Application logic</td>
  </tr>
  <tr>
    <td>AI Inference (optional)</td>
    <td>Groq Python SDK</td>
    <td>Cloud-generated problems & evaluations</td>
  </tr>
  <tr>
    <td>Database</td>
    <td>SQLite</td>
    <td>Local problem storage</td>
  </tr>
  <tr>
    <td>Config</td>
    <td>python-dotenv</td>
    <td>Environment variables</td>
  </tr>
  <tr>
    <td>Concurrency</td>
    <td>threading</td>
    <td>Background tasks (UI never freezes)</td>
  </tr>
</table>

---

## 📦 Project Structure

```
HackForgeAI/
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── run.sh                      # One-click setup & launcher
├── README.md
├── .env.example                # Environment variable template (copy to .env)
├── .gitignore
├── app/
│   ├── __init__.py
│   ├── database.py             # SQLite data layer
│   ├── demo_data.py            # Demo mode data
│   ├── evaluator.py            # Idea evaluation logic
│   ├── exporter.py             # Markdown/TXT export
│   ├── generator.py            # Problem generation orchestration
│   ├── groq_service.py         # Groq API client (optional)
│   ├── local_generator.py      # Offline problem generator
│   └── settings.py             # App settings
├── ui/
│   ├── __init__.py
│   ├── dashboard.py            # Dashboard page
│   ├── evaluator_page.py       # Idea evaluator page
│   ├── generator_page.py       # Problem generator page
│   ├── icons.py                # UI icons
│   ├── results_page.py         # Results page
│   ├── saved_page.py           # Saved problems page
│   ├── settings_page.py        # Settings page
│   ├── sidebar.py              # Navigation sidebar
│   ├── theme.py                # UI theming
│   └── tips_page.py            # Winning tips page
├── tests/
│   ├── test_app.py
│   └── test_gui_functional.py
└── data/
    └── .gitkeep                # SQLite DB created at runtime
```

---

## 💻 Installation (Linux)

### One-click setup

```bash
# 1. Enter the project directory
cd HackForgeAI

# 2. Run the one-click setup and launcher
chmod +x run.sh
./run.sh
```

The script creates a virtual environment, installs dependencies, and launches the app. No Groq API key is required — the app works fully offline.

### Manual setup

```bash
# 1. Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python main.py
```

---

## 🔧 Groq API Configuration (Optional)

The app works completely offline without any API key. Groq is only needed if you want AI-generated problem statements and evaluations from the cloud.

1. Create an account at https://console.groq.com and generate an API key.
2. Copy `.env.example` to `.env` and paste your key:

```
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

3. Or enter the key in the app's **Settings** page.
4. The full API key is never displayed back in the UI or written to logs.

---

## 🎮 Usage

1. **Launch** the app with `./run.sh` or `python main.py`.
2. **Dashboard** — view stats and quick-generate a problem.
3. **Generate Problems** — pick theme, difficulty, duration, team size, technologies, and how many problems to generate.
4. **Results** — save, copy, export to Markdown/TXT, or get a solution blueprint.
5. **Idea Evaluator** — paste your own idea and get scores, improvements, and a pitch.
6. **Saved Problems** — browse, search, and manage your saved challenges.
7. **Settings** — configure Groq API key (optional), model, and offline mode.

---

## 🧪 Running Tests

A test script is provided under `tests/`. It uses mocked API responses so no live Groq key is required:

```bash
source venv/bin/activate
python -m pytest tests/ -v
```

---

## 🗺 Roadmap

- [ ] Web export to shareable problem links
- [ ] Team collaboration mode
- [ ] Additional AI model providers
- [ ] Dark/light theme toggle
- [ ] Problem templates for specific hackathon tracks

---

## 🤝 Contributing

Contributions are welcome! Here's how to get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

Please read the existing code style and follow it. Do not commit `.env` or any file containing real API keys.

---

## 📄 License & Acknowledgements

This project is licensed under the **MIT License**.

Built with:
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- [Groq](https://groq.com/) (optional)
- [SQLite](https://www.sqlite.org/)
- [python-dotenv](https://github.com/theskumar/python-dotenv)

---

## Footer

<p align="center">
  <b>HackForge AI</b> — build faster, hack smarter.<br>
  Made with ⚡ for hackathon participants everywhere.
</p>

---

<details>
<summary>🔍 Security & Privacy Notes</summary>

- Do not commit `.env` or any file containing real API keys.
- SQLite database is created automatically on first launch at `data/hackforge.db`.
- Demo output is never presented as real Groq-generated content.
- The full API key is never displayed back in the UI or written to logs.

</details>
