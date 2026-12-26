XFOIL Studio 1.3
================

Graphical interface for XFOIL 6.99, in English and Portuguese.

HOW TO OPEN IT
  1. Extract the whole folder from the .zip wherever you like.
  2. Open "XFOIL Studio.exe". It needs no installation and no Internet.

  The app is not digitally signed, so Windows may show a warning the first
  time: "More info" and then "Run anyway".
  The "_internal" folder must stay next to the .exe.

LANGUAGE
  View > Language (Língua) switches between English and Portuguese. The app
  reopens with the same project.

FIRST STEPS
  Press F1 inside the app for the quick guide.

WHERE THE NUMBERS COME FROM
  Every calculation is done by the original, unmodified xfoil.exe, included in
  _internal\engine. View > Commands sent to XFOIL (Ctrl+K) shows the exact
  script of each calculation and the full reply.

FILES IT CREATES
  Projects (.xfs), airfoils and polars stay where you save them.
  The XFOIL console works in Documents\XFOIL Studio.

LICENCES
  XFOIL Studio (c) 2026 diogofilipe3, GNU GPL v3 or later, with no warranty.
  The text is in _internal\docs\GPL-3.txt.
  XFOIL (c) Mark Drela and Harold Youngren, GNU GPL v2 or later.
  The licence text is in _internal\docs\GPL-2.txt and the source code in
  "xfoil-6.99-codigo-fonte.zip", in this folder.
  https://web.mit.edu/drela/Public/web/xfoil/
  The interface uses Python, Qt/PySide6 (LGPL v3), pyqtgraph (MIT), NumPy (BSD)
  and pywinpty (MIT).
