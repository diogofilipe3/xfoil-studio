# XFOIL Studio

Graphical interface for XFOIL 6.99. Version 1.3, for Windows.

![NACA 4412 at 4°: pressure, boundary layer and angle of attack](docs/point.png)

![Polars of an airfoil, upright and inverted](docs/polars.png)

## What it does

- **Point:** lift, drag, pressure and boundary layer at one angle or one CL.
- **Polars:** many angles and several Reynolds numbers in one go, to compare airfoils.
- **Geometry:** flap, thickness, camber, invert the airfoil, or drag the contour with the mouse.
- **Inverse design:** draw the surface velocity you want and XFOIL finds the shape.
- **XFOIL console:** the original program, for any command.

All results come from the original, unmodified `xfoil.exe`.

The app is in English and Portuguese: **View > Language**. The code comments are in Portuguese.

## How to run it

Requires [Python 3.12](https://www.python.org/downloads/) on 64-bit Windows.

```
git clone https://github.com/diogofilipe3/xfoil-studio.git
cd xfoil-studio
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python get_programs.py
python app/run.py
```

`get_programs.py` downloads XFOIL from the official sites and checks each file before using it. The calculation programs are **not in this repository**.

To build an `.exe`, run `bash build.sh <work folder>` (Git Bash).

## Limits

- It is a 2D calculation of a single airfoil: no wing tips, ground or other airfoils.
- XFOIL does not converge at some angles, mostly near stall. The app tells you.
- Only tested on one computer, with Windows 11.

## Tests

```
python tests/t_engine.py
python tests/t_ui.py project
python tests/t_ingles.py
```

`t_pacote.py` tests the final `.zip`.

## License

Copyright (C) 2026 diogofilipe3

Free software: you can use, change and share it under the terms of the [GNU GPL 3 or later](LICENSE). It comes with no warranty.

The calculation programs and libraries belong to other authors and keep their own licenses: see [THIRD_PARTY.md](THIRD_PARTY.md). This is an independent project, not made or endorsed by the authors of XFOIL.

Made with the help of Claude, by Anthropic.
