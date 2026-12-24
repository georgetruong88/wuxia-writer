#!/usr/bin/env bash
# Launcher cho Kali Linux / macOS
cd "$(dirname "$0")"
python3 -m pip install rich --quiet 2>/dev/null
python3 game.py
