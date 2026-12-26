#!/bin/bash
# Gera a pasta "XFOIL Studio" com o PyInstaller.
# Antes: uv venv --python 3.12 .venv && uv pip install -r requirements.txt
# Uso: bash build.sh <pasta de trabalho com caminho curto>   (o Windows limita os caminhos a 260 caracteres)
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; cp -r app "$1"/; [ -d "$1/.venv" ] || cp -r .venv "$1"/; cd "$1"; R="$(pwd -W)"
.venv/Scripts/python -m PyInstaller --noconfirm --clean --windowed --onedir --name "XFOIL Studio" --icon "$R/app/docs/icon.ico" --paths app \
 --add-data "$R/app/engine;engine" --add-data "$R/app/docs;docs" --collect-all winpty \
 --exclude-module tkinter --exclude-module OpenGL --exclude-module matplotlib \
 --distpath dist --workpath build --specpath build app/run.py
rm -rf "dist/XFOIL Studio/_internal/pyqtgraph/colors" "dist/XFOIL Studio/_internal/pyqtgraph/examples"
cp "$R/app/LEIA-ME.txt" "dist/XFOIL Studio/"
