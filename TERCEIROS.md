# Programas e bibliotecas de terceiros

## Programas de cálculo

Nenhum está neste repositório. A aplicação corre-os como programas separados.

| Programa | Autores | Licença | Como chega ao teu computador |
|---|---|---|---|
| [XFOIL 6.99](https://web.mit.edu/drela/Public/web/xfoil/) | Mark Drela e Harold Youngren | GPL 2 ou posterior | Descarregado à parte, sem alterações |

## Incluído neste repositório

- `app/docs/xfoil_doc.txt` e `app/docs/sessions.txt`: manual e exemplos do XFOIL, © Mark Drela e Harold Youngren, GPL 2 ou posterior, sem alterações. A licença está em `app/docs/GPL-2.txt`.
- `app/docs/GPL-library.txt`: licença da biblioteca gráfica do XFOIL (plotlib), LGPL 2.

## Bibliotecas de Python

Instaladas pelo `pip`; não estão neste repositório.

| Biblioteca | Licença |
|---|---|
| PySide6 (Qt) | LGPL 3 |
| pyqtgraph | MIT |
| NumPy | BSD de 3 cláusulas |
| pywinpty | MIT |
| PyInstaller, só para fazer o `.exe` | GPL 2 ou posterior, com exceção para as aplicações geradas |

## Se quiseres distribuir um `.exe`

O `.exe` leva programas de outros autores, e as licenças pedem mais do que este repositório:

- **XFOIL** (GPL): junta o código-fonte completo e o texto da licença.
- **Qt e PySide6** (LGPL 3): junta os textos da LGPL 3 e da GPL 3 e mantém as bibliotecas em ficheiros separados, como o `build.sh` já faz.
