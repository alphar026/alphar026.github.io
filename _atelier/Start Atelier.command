#!/bin/bash
cd "$(dirname "$0")"
python3 -m venv "$HOME/.cartography-atelier-venv" || exit 1
source "$HOME/.cartography-atelier-venv/bin/activate"
python -c 'import yaml, PIL, pillow_heif' || pip install -r requirements.txt || exit 1
python server.py
