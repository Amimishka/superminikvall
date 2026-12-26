#!/bin/bash
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
    if ! command -v python3.11 >/dev/null 2>&1; then
        echo "Для этого сервера нужен Python 3.11."
        exit 1
    fi
    python3.11 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
fi
exec .venv/bin/python main.py
