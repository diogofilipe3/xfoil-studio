#!/bin/bash
# Builds the "XFOIL Studio" folder with PyInstaller.
# First: uv venv --python 3.12 .venv && uv pip install -r requirements.txt   (or PY=<python with the packages>)
# Usage: bash build.sh <work folder with a short path>   (Windows limits paths to 260 characters)
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; cp -r app "$1"/; PY="${PY:-$PWD/.venv/Scripts/python}"; cd "$1"; R="$(pwd -W)"
"$PY" -m PyInstaller --noconfirm --clean --windowed --onedir --name "XFOIL Studio" --icon "$R/app/docs/icon.ico" --paths app \
 --add-data "$R/app/engine;engine" --add-data "$R/app/docs;docs" --collect-all winpty \
 --exclude-module tkinter --exclude-module OpenGL --exclude-module matplotlib \
 --distpath dist --workpath build --specpath build app/run.py
rm -rf "dist/XFOIL Studio/_internal/pyqtgraph/colors" "dist/XFOIL Studio/_internal/pyqtgraph/examples"
cp "$R/app/LEIA-ME.txt" "$R/app/README.txt" "dist/XFOIL Studio/"
