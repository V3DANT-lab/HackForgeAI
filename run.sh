#!/usr/bin/env bash
#
# HackForge AI — one-command setup and launcher
#
# What this script does:
#   1. Verifies Python 3 is available
#   2. Creates a Python virtual environment (venv/) if missing
#   3. Installs/upgrades pip and installs requirements.txt
#   4. Creates .env from .env.example if .env is missing
#   5. Prompts for a Groq API key (optional — app works in demo mode)
#   6. Launches the application: python main.py
#
# Usage:
#   chmod +x run.sh
#   ./run.sh
#
set -euo pipefail

# Resolve the directory this script lives in so it works from anywhere.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PYTHON_BIN="python3"
VENV_DIR="venv"
REQUIREMENTS="requirements.txt"
ENV_FILE=".env"
ENV_EXAMPLE=".env.example"

echo "=============================================="
echo "  HackForge AI — Setup & Launcher"
echo "=============================================="
echo

# ---------------------------------------------------------------- 1. Python check
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "ERROR: $PYTHON_BIN is not installed or not on PATH."
    echo "Please install Python 3 first (e.g. sudo apt install python3 python3-venv python3-pip)."
    exit 1
fi

PY_VERSION=$("$PYTHON_BIN" --version 2>&1)
echo "Using: $PY_VERSION"

# ---------------------------------------------------------------- 2. Virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment at $VENV_DIR ..."
    "$PYTHON_BIN" -m venv "$VENV_DIR"
else
    echo "Virtual environment already exists at $VENV_DIR."
fi

VENV_PYTHON="$VENV_DIR/bin/python"
VENV_PIP="$VENV_DIR/bin/pip"

# ---------------------------------------------------------------- 3. Install dependencies
echo "Upgrading pip and installing dependencies (this may take a minute) ..."

# Ensure pip exists in the venv (python3 -m venv does not always bundle it).
if [ ! -x "$VENV_PIP" ]; then
    echo "Bootstrapping pip into the virtual environment ..."
    "$VENV_PYTHON" -m ensurepip --upgrade >/dev/null 2>&1 || true
fi

# If pip is still missing, try the system ensurepip module.
if [ ! -x "$VENV_PIP" ]; then
    "$PYTHON_BIN" -m ensurepip --upgrade --default-pip >/dev/null 2>&1 || true
    # Symlink into venv if ensurepip placed it elsewhere.
    if [ ! -x "$VENV_PIP" ] && [ -x "$VENV_DIR/bin/pip3" ]; then
        ln -s pip3 "$VENV_PIP"
    fi
fi

# Upgrade pip to a known-good version, then install requirements.
"$VENV_PYTHON" -m pip install --upgrade pip >/dev/null 2>&1
"$VENV_PYTHON" -m pip install -r "$REQUIREMENTS"

# ---------------------------------------------------------------- Verify dependencies
echo "Verifying dependencies ..."
"$VENV_PYTHON" -c "
import customtkinter, groq, dotenv, sqlite3
print('  All dependencies installed correctly.')
" || {
    echo "ERROR: Failed to verify dependencies. Try running: $VENV_PYTHON -m pip install -r $REQUIREMENTS"
    exit 1
}

# ---------------------------------------------------------------- 4. Environment file
if [ ! -f "$ENV_FILE" ]; then
    if [ -f "$ENV_EXAMPLE" ]; then
        echo "Creating .env from .env.example ..."
        cp "$ENV_EXAMPLE" "$ENV_FILE"
    else
        echo "Creating empty .env ..."
        printf 'GROQ_API_KEY=\nGROQ_MODEL=llama-3.1-8b-instant\n' > "$ENV_FILE"
    fi
else
    echo ".env already exists."
fi

# ---------------------------------------------------------------- 5. Optional API key prompt
echo
echo "Groq API Key Configuration (Optional)"
echo "-------------------------------------"
echo "The app works fully offline WITHOUT an API key using the local generator."
echo "Get a free key at: https://console.groq.com only if you want Groq AI."
echo "Leave blank to skip — Demo/Local Mode is fully functional."

CURRENT_KEY=$(grep -E '^GROQ_API_KEY=' "$ENV_FILE" 2>/dev/null | cut -d'=' -f2- || true)
if [ -n "$CURRENT_KEY" ] && [ "$CURRENT_KEY" != "your_groq_api_key_here" ]; then
    echo "An API key is already configured in .env."
else
    read -r -p "Enter your Groq API key (or press Enter to skip): " USER_KEY || true
    if [ -n "$USER_KEY" ]; then
        # Replace the placeholder line in .env
        if grep -q '^GROQ_API_KEY=' "$ENV_FILE"; then
            sed -i "s#^GROQ_API_KEY=.*#GROQ_API_KEY=$USER_KEY#" "$ENV_FILE"
        else
            printf '\nGROQ_API_KEY=%s\n' "$USER_KEY" >> "$ENV_FILE"
        fi
        echo "API key saved to .env. Groq will be used when available."
    else
        echo "Skipping — running in offline/local mode (fully functional)."
    fi
fi

# ---------------------------------------------------------------- 6. Launch
echo
echo "Launching HackForge AI ..."
echo "------------------------------------------------------------------------"
"$VENV_PYTHON" main.py

echo
echo "HackForge AI has closed."
