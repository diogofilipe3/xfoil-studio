# Third-party programs and libraries

## Calculation programs

None is in this repository. The app runs them as separate programs.

| Program | Authors | License | How it gets to your computer |
|---|---|---|---|
| [XFOIL 6.99](https://web.mit.edu/drela/Public/web/xfoil/) | Mark Drela and Harold Youngren | GPL 2 or later | Downloaded separately, unmodified |

## Included in this repository

- `app/docs/xfoil_doc.txt` and `app/docs/sessions.txt`: XFOIL manual and examples, © Mark Drela and Harold Youngren, GPL 2 or later, unmodified. The license is in `app/docs/GPL-2.txt`.
- `app/docs/GPL-library.txt`: license of the XFOIL graphics library (plotlib), LGPL 2.

## Python libraries

Installed by `pip`; they are not in this repository.

| Library | License |
|---|---|
| PySide6 (Qt) | LGPL 3 |
| pyqtgraph | MIT |
| NumPy | 3-clause BSD |
| pywinpty | MIT |
| PyInstaller, only to build the `.exe` | GPL 2 or later, with an exception for the generated apps |

## If you want to distribute an `.exe`

The `.exe` carries programs by other authors, and their licenses ask for more than this repository has:

- **XFOIL** (GPL): include the complete source code and the license text.
- **Qt and PySide6** (LGPL 3): include the LGPL 3 and GPL 3 texts and keep the libraries in separate files, as `build.sh` already does.
