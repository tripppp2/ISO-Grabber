#!/usr/bin/env bash
# Builds ISO Grabber for macOS (dist/ISOGrabber.app) or Linux (dist/ISOGrabber). Run: bash build_unix.sh
cd "$(dirname "$0")"
PY=$(command -v python3 || command -v python) || { echo "Python 3 not found. Install it first."; exit 1; }
$PY -m venv .buildenv || { echo "Could not create a venv (on Debian/Ubuntu: sudo apt install python3-venv)"; exit 1; }
. .buildenv/bin/activate
pip install --upgrade pyinstaller || exit 1
DATA=""; [ -f music.mp3 ] && DATA="--add-data music.mp3:."
if [ "$(uname)" = "Darwin" ]; then
  pyinstaller --windowed --icon icon.icns $DATA --name ISOGrabber iso_grabber.py && echo "Done: $(pwd)/dist/ISOGrabber.app"
else
  pyinstaller --onefile $DATA --name ISOGrabber iso_grabber.py && echo "Done: $(pwd)/dist/ISOGrabber"
fi
