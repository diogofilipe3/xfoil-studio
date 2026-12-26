# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""English interface texts. The key is the Portuguese text used in the code."""
EN = {
    "Biblioteca de perfis":
        "Airfoil library",
    "Usar este perfil":
        "Use this airfoil",
    "Escolher pasta…":
        "Choose folder…",
    "Procurar por nome de ficheiro, p. ex. e387 ou naca":
        "Search by file name, e.g. e387 or naca",
    "Pasta com ficheiros .dat":
        "Folder with .dat files",
    "{0}  ({1} perfis)":
        "{0}  ({1} airfoils)",
    "Escolhe uma pasta com ficheiros de coordenadas (.dat).":
        "Choose a folder with coordinate files (.dat).",
    "Nenhum perfil encontrado":
        "No airfoils found",
    "Sem perfis nesta pasta":
        "No airfoils in this folder",
    "Ficheiro ilegível":
        "Unreadable file",
    "{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.  {4} pontos.":
        "{0}\nThickness {1:.2f} % at x/c = {2:.2f}.  Camber {3:.2f} %.  {4} points.",
    "Calcular Reynolds e Mach":
        "Calculate Reynolds and Mach",
    "Tipo 1: velocidade e corda fixas":
        "Type 1: fixed speed and chord",
    "Tipo 2: voo nivelado, sustentação fixa":
        "Type 2: level flight, fixed lift",
    "Tipo 3: sustentação e velocidade fixas, corda variável":
        "Type 3: fixed lift and speed, variable chord",
    "Atmosfera padrão ISA até 11 km":
        "ISA standard atmosphere up to 11 km",
    "Diferença em relação à temperatura ISA":
        "Difference from the ISA temperature",
    "Tipo de polar":
        "Polar type",
    "Velocidade":
        "Speed",
    "Corda":
        "Chord",
    "Massa":
        "Mass",
    "Área da asa":
        "Wing area",
    "Alongamento":
        "Aspect ratio",
    "Altitude":
        "Altitude",
    "Desvio de temperatura":
        "Temperature offset",
    "Usar estes valores":
        "Use these values",
    "Ar: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  velocidade do som = {2:.1f} m/s":
        "Air: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  speed of sound = {2:.1f} m/s",
    "\n"
    "<h3>Percurso habitual</h3>\n"
    "<ol>\n"
    "<li><b>Perfil.</b> Escreve um código NACA, abre um ficheiro .dat ou escolhe na Biblioteca.</li>\n"
    "<li><b>Condições.</b> Indica o Reynolds e o Ncrit. Se só sabes a velocidade e a corda, usa «Calcular "
    "Re…».</li>\n"
    "<li><b>Ponto.</b> Vê a pressão e a camada limite para um ângulo de ataque.</li>\n"
    "<li><b>Polares.</b> Varre os ângulos e compara Reynolds ou perfis diferentes no mesmo gráfico.</li>\n"
    "</ol>\n"
    "<h3>Asa de carro (força para baixo)</h3>\n"
    "<p>Na Geometria, carrega em «Inverter perfil». A força para baixo é o CL negativo e cresce com ângulos "
    "negativos:\n"
    "nas Polares, varre por exemplo de -16 a 6 e lê as colunas «Força para baixo». O XFOIL não inclui o efeito do "
    "solo,\n"
    "a asa finita nem flaps com fenda.</p>\n"
    "<h3>Gráficos</h3>\n"
    "<p>No Ponto, a linha vermelha sobre o perfil é a direção do vento, inclinada do ângulo α:\n"
    "positivo, o vento vem de baixo; negativo, vem de cima.</p>\n"
    "<p>Roda do rato para ampliar, arrastar para mover, duplo clique para repor. Passa o rato sobre uma curva para "
    "ler valores.</p>\n"
    "<h3>Quando um ponto não converge</h3>\n"
    "<ul>\n"
    "<li>É normal depois da perda: o escoamento muito separado sai do âmbito do XFOIL.</li>\n"
    "<li>Aumenta o número de iterações ou de painéis (secções à esquerda).</li>\n"
    "<li>Com Reynolds abaixo de 100 000, põe a aceleração viscosa a 0.</li>\n"
    "<li>Em perfis com poucos pontos no bordo de ataque (Eppler, Selig), aplica «Suavizar cantos» na "
    "Geometria.</li>\n"
    "</ul>\n"
    "<h3>Limites do método</h3>\n"
    "<p>O XFOIL calcula perfis isolados em regime subsónico. Perto da perda e em regime transónico a exatidão\n"
    "degrada-se: confirma esses casos com outro método.</p>\n"
    "<h3>De onde vêm os números</h3>\n"
    "<p>Todos os coeficientes são calculados pelo xfoil.exe original. Em Ver › Comandos enviados ao XFOIL podes "
    "ler\n"
    "o guião exato de cada cálculo e a resposta completa. A Consola XFOIL dá acesso direto a todos os comandos,\n"
    "incluindo os que precisam da janela gráfica original (QDES, MODI, ANNO, HARD).</p>\n"
    "<h3>Onde está cada comando do XFOIL</h3>\n"
    '<table cellpadding="3">\n'
    "<tr><td><b>NACA, LOAD</b></td><td>Perfil</td></tr>\n"
    "<tr><td><b>PPAR, PANE, PCOP</b></td><td>Painéis</td></tr>\n"
    "<tr><td><b>VISC, RE, MACH, TYPE, ITER, VPAR (N, XTR, VACC), DAMP, XYCM</b></td><td>Condições</td></tr>\n"
    "<tr><td><b>ALFA, CL, CLI, CPWR, DUMP, VPLO, CPMN, VELS, FMOM, CREF</b></td><td>Ponto</td></tr>\n"
    "<tr><td><b>ASEQ, CSEQ, PACC, PWRT, PGET, RGET, PREM, CINC, HINC</b></td><td>Polares</td></tr>\n"
    "<tr><td><b>GDES: TSET, TFAC, HIGH, LERA, TGAP, FLAP, SCAL, TRAN, ADEG, DERO, UNIT, LINS, CADD, CAMB, MODI; "
    "INTE, BEND</b></td><td>Geometria</td></tr>\n"
    "<tr><td><b>MDES: QSET, MODI, FILT, SYMM, EXEC</b></td><td>Projeto inverso</td></tr>\n"
    "<tr><td><b>SAVE, PSAV, ISAV</b></td><td>Ficheiro › Exportar perfil</td></tr>\n"
    "<tr><td><b>QDES e tudo o resto</b></td><td>Consola XFOIL</td></tr>\n"
    "</table>\n":
        "\n"
        "<h3>Usual workflow</h3>\n"
        "<ol>\n"
        "<li><b>Airfoil.</b> Type a NACA code, open a .dat file or pick one from the Library.</li>\n"
        "<li><b>Conditions.</b> Set the Reynolds number and Ncrit. If you only know the speed and chord, use "
        "“Calculate Re…”.</li>\n"
        "<li><b>Point.</b> See the pressure and boundary layer at one angle of attack.</li>\n"
        "<li><b>Polars.</b> Sweep the angles and compare Reynolds numbers or airfoils on the same chart.</li>\n"
        "</ol>\n"
        "<h3>Inverted airfoil (downforce)</h3>\n"
        "<p>In Geometry, press “Invert airfoil”. Downforce is negative CL and grows with negative angles:\n"
        "in Polars, sweep from -16 to 6 for example and read the “Downforce” columns. XFOIL does not include ground "
        "effect,\n"
        "finite wings or slotted flaps.</p>\n"
        "<h3>Charts</h3>\n"
        "<p>In Point, the red line over the airfoil is the wind direction, tilted by the angle α:\n"
        "positive means the wind comes from below, negative means it comes from above.</p>\n"
        "<p>Mouse wheel to zoom, drag to pan, double-click to reset. Move the mouse over a curve to read values.</p>\n"
        "<h3>When a point does not converge</h3>\n"
        "<ul>\n"
        "<li>This is normal after stall: heavily separated flow is outside what XFOIL can handle.</li>\n"
        "<li>Increase the number of iterations or panels (sections on the left).</li>\n"
        "<li>With Reynolds below 100,000, set the viscous acceleration to 0.</li>\n"
        "<li>For airfoils with few points at the leading edge (Eppler, Selig), apply “Smooth corners” in "
        "Geometry.</li>\n"
        "</ul>\n"
        "<h3>Limits of the method</h3>\n"
        "<p>XFOIL computes isolated airfoils in subsonic flow. Accuracy drops near stall and in transonic flow:\n"
        "check those cases with another method.</p>\n"
        "<h3>Where the numbers come from</h3>\n"
        "<p>All coefficients are computed by the original xfoil.exe. In View › Commands sent to XFOIL you can read\n"
        "the exact script of each calculation and the full reply. The XFOIL console gives direct access to every "
        "command,\n"
        "including those that need the original graphics window (QDES, MODI, ANNO, HARD).</p>\n"
        "<h3>Where each XFOIL command is</h3>\n"
        '<table cellpadding="3">\n'
        "<tr><td><b>NACA, LOAD</b></td><td>Airfoil</td></tr>\n"
        "<tr><td><b>PPAR, PANE, PCOP</b></td><td>Panels</td></tr>\n"
        "<tr><td><b>VISC, RE, MACH, TYPE, ITER, VPAR (N, XTR, VACC), DAMP, XYCM</b></td><td>Conditions</td></tr>\n"
        "<tr><td><b>ALFA, CL, CLI, CPWR, DUMP, VPLO, CPMN, VELS, FMOM, CREF</b></td><td>Point</td></tr>\n"
        "<tr><td><b>ASEQ, CSEQ, PACC, PWRT, PGET, RGET, PREM, CINC, HINC</b></td><td>Polars</td></tr>\n"
        "<tr><td><b>GDES: TSET, TFAC, HIGH, LERA, TGAP, FLAP, SCAL, TRAN, ADEG, DERO, UNIT, LINS, CADD, CAMB, MODI; "
        "INTE, BEND</b></td><td>Geometry</td></tr>\n"
        "<tr><td><b>MDES: QSET, MODI, FILT, SYMM, EXEC</b></td><td>Inverse design</td></tr>\n"
        "<tr><td><b>SAVE, PSAV, ISAV</b></td><td>File › Export airfoil</td></tr>\n"
        "<tr><td><b>QDES and everything else</b></td><td>XFOIL console</td></tr>\n"
        "</table>\n",
    "Procurar no texto e premir Enter":
        "Search the text and press Enter",
    "Perfil":
        "Airfoil",
    "O ficheiro está vazio.":
        "The file is empty.",
    "Não encontrei coordenadas suficientes neste ficheiro.":
        "I could not find enough coordinates in this file.",
    "Não consegui iniciar o XFOIL em:\n{0}\n\n{1}":
        "Could not start XFOIL at:\n{0}\n\n{1}",
    "Cancelado.":
        "Cancelled.",
    "Este ficheiro não parece ser uma polar do XFOIL.":
        "This file does not look like an XFOIL polar.",
    "Geometria":
        "Geometry",
    "O XFOIL não conseguiu gerar este perfil. Verifica o código NACA, o ficheiro ou a última modificação.":
        "XFOIL could not generate this airfoil. Check the NACA code, the file or the last modification.",
    "A geometria resultante não é válida.":
        "The resulting geometry is not valid.",
    "Exportar perfil":
        "Export airfoil",
    "O XFOIL não gravou o ficheiro.":
        "XFOIL did not write the file.",
    "Ponto de análise":
        "Analysis point",
    "O XFOIL ficou bloqueado neste ponto e foi interrompido. Costuma acontecer com formas irregulares: revê a "
    "última modificação do perfil ou aplica «Suavizar cantos» na Geometria.":
        "XFOIL got stuck at this point and was stopped. This usually happens with irregular shapes: review the last "
        "airfoil modification or apply “Smooth corners” in Geometry.",
    "Demasiados pontos: aumenta o passo ou reduz o intervalo.":
        "Too many points: increase the step or reduce the range.",
    "Ler distribuição de velocidade":
        "Read velocity distribution",
    "O MDES não devolveu a distribuição de velocidade.":
        "MDES did not return the velocity distribution.",
    "Ponto":
        "Point",
    "Polares":
        "Polars",
    "Projeto inverso":
        "Inverse design",
    "Consola XFOIL":
        "XFOIL console",
    "Pronto":
        "Ready",
    "4 ou 5 dígitos":
        "4 or 5 digits",
    "Gerar":
        "Generate",
    "Biblioteca…":
        "Library…",
    "Abrir ficheiro…":
        "Open file…",
    "Condições":
        "Conditions",
    "Escoamento viscoso":
        "Viscous flow",
    "Desligado: só escoamento potencial, sem resistência nem camada limite":
        "Off: potential flow only, with no drag or boundary layer",
    "Aceita 1e6, 500k ou 200 000. Referido a uma corda unitária.":
        "Accepts 1e6, 500k or 200 000. Based on a unit chord.",
    "Correção de Kármán-Tsien. Só fiável em regime subsónico.":
        "Kármán-Tsien correction. Only reliable in subsonic flow.",
    "Calcular Re…":
        "Calculate Re…",
    "Expoente do método eⁿ: quanto maior, mais limpo o escoamento e mais tarde a transição":
        "Exponent of the eⁿ method: the higher it is, the cleaner the flow and the later the transition",
    "Ambiente típico…":
        "Typical environment…",
    "Planador (13)":
        "Sailplane (13)",
    "Motoplanador (12)":
        "Motor glider (12)",
    "Túnel de vento limpo (11)":
        "Clean wind tunnel (11)",
    "Túnel de vento médio (9)":
        "Average wind tunnel (9)",
    "Túnel de vento turbulento (6)":
        "Turbulent wind tunnel (6)",
    "Transição sup.":
        "Upper transition",
    "x/c da transição forçada no extradorso. 1 = transição livre. Negativo = s/c.":
        "x/c of forced transition on the upper surface. 1 = free transition. Negative = s/c.",
    "Transição inf.":
        "Lower transition",
    "x/c da transição forçada no intradorso. 1 = transição livre. Negativo = s/c.":
        "x/c of forced transition on the lower surface. 1 = free transition. Negative = s/c.",
    "Opções de cálculo":
        "Calculation options",
    "1: Re e Mach fixos":
        "1: Fixed Re and Mach",
    "2: Re·√CL e Mach·√CL fixos":
        "2: Fixed Re·√CL and Mach·√CL",
    "3: Re·CL fixo":
        "3: Fixed Re·CL",
    "Tipo":
        "Type",
    "Tipo 1: velocidade e corda fixas. Tipo 2: voo nivelado, sustentação fixa. Tipo 3: corda variável.":
        "Type 1: fixed speed and chord. Type 2: level flight, fixed lift. Type 3: variable chord.",
    "Iterações":
        "Iterations",
    "Limite de iterações de Newton por ponto (ITER)":
        "Limit of Newton iterations per point (ITER)",
    "Aceleração":
        "Acceleration",
    "VACCEL. Com Re abaixo de 100 000 experimenta 0. Não altera a solução convergida.":
        "VACCEL. With Re below 100,000 try 0. It does not change the converged solution.",
    "Amplificação modificada (DAMP)":
        "Modified amplification (DAMP)",
    "Variante da equação de amplificação incluída no XFOIL 6.99. Altera os resultados.":
        "Variant of the amplification equation included in XFOIL 6.99. It changes the results.",
    "CM em x":
        "CM at x",
    "Ponto de referência do momento (XYCM)":
        "Moment reference point (XYCM)",
    "CM em y":
        "CM at y",
    "Painéis":
        "Panels",
    "Número de nós":
        "Number of nodes",
    "Máximo {0}. Mais painéis resolvem melhor bolhas de separação.":
        "Maximum {0}. More panels resolve separation bubbles better.",
    "Concentração":
        "Bunching",
    "Concentração de painéis onde há curvatura (P)":
        "Panel bunching where there is curvature (P)",
    "Razão BF/BA":
        "TE/LE ratio",
    "Densidade no bordo de fuga face ao bordo de ataque (T)":
        "Trailing edge density relative to the leading edge (T)",
    "Razão refinada":
        "Refined ratio",
    "Densidade na zona refinada face ao bordo de ataque (R)":
        "Density in the refined area relative to the leading edge (R)",
    "Refinar sup.":
        "Refine upper",
    "Refinar inf.":
        "Refine lower",
    "Intervalo x/c com painéis mais finos, por exemplo 0.4 a 0.6 sobre uma bolha":
        "x/c range with finer panels, for example 0.4 to 0.6 over a bubble",
    "Usar os pontos do ficheiro":
        "Use the points in the file",
    "Não redistribui os painéis (PCOP em vez de PANE)":
        "Does not redistribute the panels (PCOP instead of PANE)",
    "Não percebi o número de Reynolds. Exemplos válidos: 1e6, 500k, 200000.":
        "I did not understand the Reynolds number. Valid examples: 1e6, 500k, 200000.",
    "&Ficheiro":
        "&File",
    "Novo projeto":
        "New project",
    "Abrir projeto…":
        "Open project…",
    "Guardar projeto":
        "Save project",
    "Guardar projeto como…":
        "Save project as…",
    "Abrir perfil (.dat)…":
        "Open airfoil (.dat)…",
    "Biblioteca de perfis…":
        "Airfoil library…",
    "Com nome (SAVE)…":
        "With name (SAVE)…",
    "Só coordenadas (PSAV)…":
        "Coordinates only (PSAV)…",
    "Guardar gráficos do separador…":
        "Save charts from this tab…",
    "Sair":
        "Quit",
    "&Editar":
        "&Edit",
    "Desfazer alteração ao perfil":
        "Undo airfoil change",
    "Refazer":
        "Redo",
    "Mudar nome do perfil…":
        "Rename airfoil…",
    "&Ver":
        "&View",
    "Tema claro ou escuro":
        "Light or dark theme",
    "Comandos enviados ao XFOIL…":
        "Commands sent to XFOIL…",
    "Ferra&mentas":
        "&Tools",
    "Calcular Reynolds e Mach…":
        "Calculate Reynolds and Mach…",
    "Usar outro xfoil.exe…":
        "Use another xfoil.exe…",
    "Usar o xfoil.exe incluído":
        "Use the included xfoil.exe",
    "A&juda":
        "&Help",
    "Guia rápido":
        "Quick guide",
    "Manual do XFOIL (inglês)":
        "XFOIL manual",
    "Manual do XFOIL":
        "XFOIL manual",
    "Exemplos de sessões XFOIL":
        "Example XFOIL sessions",
    "Exemplos de sessões":
        "Example sessions",
    "Acerca":
        "About",
    "<b>{0} {1}</b><br>Interface gráfica para o XFOIL 6.99.<br><br>© 2026 diogofilipe3. Software livre, licença GNU GPL 3 ou posterior, sem qualquer garantia.<br><br>XFOIL © Mark Drela e Harold Youngren, "
    "distribuído sob a licença GNU GPL. O executável original é usado sem alterações e o código-fonte está em "
    "web.mit.edu/drela/Public/web/xfoil.<br><br>Motor em uso:<br>{2}":
        "<b>{0} {1}</b><br>Graphical interface for XFOIL 6.99.<br><br>© 2026 diogofilipe3. Free software, GNU GPL 3 or later license, with no warranty.<br><br>XFOIL © Mark Drela and Harold Youngren, "
        "distributed under the GNU GPL. The original executable is used unchanged and the source code is at "
        "web.mit.edu/drela/Public/web/xfoil.<br><br>Engine in use:<br>{2}",
    "{0:.2f} % de espessura, {1:.2f} % de flecha":
        "{0:.2f} % thick, {1:.2f} % camber",
    "\n{0} modificação(ões)":
        "\n{0} modification(s)",
    "\n\nO perfil anterior foi reposto.":
        "\n\nThe previous airfoil was restored.",
    "Sem título":
        "Untitled",
    "O gerador do XFOIL aceita códigos NACA de 4 ou 5 dígitos, por exemplo 2412 ou 23012.\n"
    "Para a série 6, usa a Biblioteca.":
        "The XFOIL generator accepts 4 or 5 digit NACA codes, for example 2412 or 23012.\n"
        "For the 6-series, use the Library.",
    "Nos códigos de 5 dígitos, o XFOIL só gera as séries 210, 220, 230, 240 e 250 (por exemplo 23012).":
        "For 5-digit codes, XFOIL only generates the 210, 220, 230, 240 and 250 series (for example 23012).",
    "Abrir perfil":
        "Open airfoil",
    "Coordenadas (*.dat *.txt *.cor);;Todos (*)":
        "Coordinates (*.dat *.txt *.cor);;All (*)",
    "Não consegui ler {0}.\n{1}":
        "Could not read {0}.\n{1}",
    "Coordenadas (*.dat)":
        "Coordinates (*.dat)",
    "Perfil gravado em {0}":
        "Airfoil saved to {0}",
    "Guardar gráficos":
        "Save charts",
    "Imagem PNG (*.png)":
        "PNG image (*.png)",
    "Não consegui gravar {0}":
        "Could not save {0}",
    "{0} imagem(ns) gravada(s).":
        "{0} image(s) saved.",
    "Este separador não tem gráficos.":
        "This tab has no charts.",
    "Mudar nome":
        "Rename",
    "Nome do perfil":
        "Airfoil name",
    "Escolher xfoil.exe":
        "Choose xfoil.exe",
    "Este executável não respondeu como o XFOIL. Mantive o anterior.\n\n{0}":
        "This executable did not reply like XFOIL. I kept the previous one.\n\n{0}",
    "A usar o xfoil.exe incluído na aplicação.":
        "Using the xfoil.exe included with the app.",
    "Guardar as alterações deste projeto?":
        "Save the changes to this project?",
    "Guardar":
        "Save",
    "Não guardar":
        "Don't save",
    "Cancelar":
        "Cancel",
    "Projeto XFOIL Studio (*.xfs)":
        "XFOIL Studio project (*.xfs)",
    "Não consegui guardar.\n{0}":
        "Could not save.\n{0}",
    "Projeto guardado.":
        "Project saved.",
    "Abrir projeto":
        "Open project",
    "Este ficheiro não é um projeto válido.\n{0}":
        "This file is not a valid project.\n{0}",
    "Ainda não foi enviado nenhum comando.":
        "No commands have been sent yet.",
    "{0}\n{1}\n{2}\n\nCOMANDOS\n--------\n{3}\n\nRESPOSTA\n--------\n{4}\n":
        "{0}\n{1}\n{2}\n\nCOMMANDS\n--------\n{3}\n\nREPLY\n-----\n{4}\n",
    "Comandos enviados ao XFOIL (mais recentes primeiro)":
        "Commands sent to XFOIL (newest first)",
    "Espessura e flecha máximas":
        "Maximum thickness and camber",
    "Define os novos máximos, em % da corda.":
        "Sets the new maximums, in % of chord.",
    "Espessura":
        "Thickness",
    "Flecha":
        "Camber",
    "Escalar espessura e flecha":
        "Scale thickness and camber",
    "Multiplica os valores atuais.":
        "Multiplies the current values.",
    "Fator de espessura":
        "Thickness factor",
    "Fator de flecha":
        "Camber factor",
    "Posição dos máximos":
        "Position of the maximums",
    "Desloca os pontos de espessura e flecha máximas ao longo da corda.":
        "Moves the points of maximum thickness and camber along the chord.",
    "x/c da espessura":
        "x/c of thickness",
    "x/c da flecha":
        "x/c of camber",
    "Raio do bordo de ataque":
        "Leading edge radius",
    "Fator aproximado entre o raio novo e o atual.":
        "Approximate factor between the new and current radius.",
    "Raio novo / atual":
        "New / current radius",
    "Distância de transição":
        "Blending distance",
    "Espessura do bordo de fuga":
        "Trailing edge thickness",
    "Abre ou fecha o bordo de fuga.":
        "Opens or closes the trailing edge.",
    "Abertura":
        "Gap",
    "Deflexão positiva para baixo. O momento de charneira aparece em Ponto e Polares.":
        "Positive deflection is down. The hinge moment appears in Point and Polars.",
    "Charneira x/c":
        "Hinge x/c",
    "Altura na espessura (0 a 1)":
        "Height within thickness (0 to 1)",
    "Deflexão":
        "Deflection",
    "Suavizar cantos":
        "Smooth corners",
    "Acrescenta pontos onde o contorno faz ângulos grandes. Recomendado para perfis Eppler e Selig.":
        "Adds points where the contour makes sharp angles. Recommended for Eppler and Selig airfoils.",
    "Ângulo limite":
        "Angle limit",
    "Spline (1 uniforme, 2 arco)":
        "Spline (1 uniform, 2 arc)",
    "Somar linha de flecha":
        "Add camber line",
    "Um par x/c  y/c por linha, de 0 a 1.":
        "One x/c  y/c pair per line, from 0 to 1.",
    "Somar carga ΔCp":
        "Add ΔCp load",
    "Um par x/c  ΔCp por linha. Repete um x/c para criar uma quebra.":
        "One x/c  ΔCp pair per line. Repeat an x/c to create a break.",
    "Misturar com outro perfil":
        "Blend with another airfoil",
    "0 mantém o atual, 1 passa a ser o outro. Fora de 0 a 1 extrapola.":
        "0 keeps the current one, 1 becomes the other. Outside 0 to 1 it extrapolates.",
    "Fração":
        "Fraction",
    "Escala vertical linear":
        "Linear vertical scale",
    "Escala y que varia linearmente entre duas posições.":
        "y scale that varies linearly between two positions.",
    "Escala 1":
        "Scale 1",
    "Escala 2":
        "Scale 2",
    "Escalar x e y":
        "Scale x and y",
    "Atenção: Re e os coeficientes do XFOIL referem-se a uma corda unitária.":
        "Note: Re and the XFOIL coefficients refer to a unit chord.",
    "Fator x":
        "x factor",
    "Fator y":
        "y factor",
    "Transladar":
        "Translate",
    "Rodar":
        "Rotate",
    "Roda em torno da origem.":
        "Rotates about the origin.",
    "Ângulo":
        "Angle",
    "Nivelar a corda":
        "Level the chord",
    "Roda o perfil até a corda ficar horizontal.":
        "Rotates the airfoil until the chord is horizontal.",
    "Normalizar a corda":
        "Normalise the chord",
    "Corda unitária com o bordo de ataque na origem.":
        "Unit chord with the leading edge at the origin.",
    "Perfil invertido":
        "Inverted airfoil",
    "Contorno editado com o rato":
        "Contour edited with the mouse",
    "Projeto inverso (α = {0:g}°)":
        "Inverse design (α = {0:g}°)",
    "outro perfil":
        "other airfoil",
    "Mistura {0:g} com {1}":
        "Blend of {0:g} with {1}",
    "Mostrar painéis":
        "Show panels",
    "Linha média":
        "Mean line",
    "Perfil original":
        "Original airfoil",
    "Editar contorno com o rato":
        "Edit contour with the mouse",
    "Extensão da zona arrastada, em % da corda":
        "Size of the dragged area, in % of chord",
    "Zona 15 %":
        "Area 15 %",
    "Zona {0} %":
        "Area {0} %",
    "O XFOIL repete estas operações por ordem, a partir do perfil original":
        "XFOIL repeats these operations in order, starting from the original airfoil",
    "Modificar":
        "Modify",
    "Aplicar":
        "Apply",
    "Inverter perfil":
        "Invert airfoil",
    "Vira o perfil de cabeça para baixo, para força para baixo (asa de carro). Carrega outra vez para o repor":
        "Turns the airfoil upside down, for downforce. Press again to restore it",
    "Modificações aplicadas":
        "Applied modifications",
    "Remover":
        "Remove",
    "Remover todas":
        "Remove all",
    "Propriedades":
        "Properties",
    "Escolher perfil…":
        "Choose airfoil…",
    "Outro perfil":
        "Other airfoil",
    "Escolher o outro perfil":
        "Choose the other airfoil",
    "Escolher":
        "Choose",
    "Escreve um par de números por linha, por exemplo: 0.4 0.02":
        "Type one pair of numbers per line, for example: 0.4 0.02",
    "Escolhe primeiro o outro perfil.":
        "Choose the other airfoil first.",
    "Perfil invertido. A força para baixo é o CL negativo: nas Polares, varre por exemplo de -16 a 6.":
        "Airfoil inverted. Downforce is negative CL: in Polars, sweep from -16 to 6 for example.",
    "Arrasta o contorno para o deformar. Ctrl+Z desfaz.":
        "Drag the contour to deform it. Ctrl+Z undoes.",
    "Começa a arrastar mais perto do contorno.":
        "Start dragging closer to the contour.",
    "Perfil atual":
        "Current airfoil",
    "Nova forma":
        "New shape",
    "Ainda sem modificações":
        "No modifications yet",
    "Espessura máxima":
        "Maximum thickness",
    "{0:.3f} % em {1:.3f}":
        "{0:.3f} % at {1:.3f}",
    "Flecha máxima":
        "Maximum camber",
    "Bordo de fuga":
        "Trailing edge",
    "Nós de painel":
        "Panel nodes",
    "Área / c²":
        "Area / c²",
    "Perímetro / c":
        "Perimeter / c",
    "Centroide x":
        "Centroid x",
    "Centroide y":
        "Centroid y",
    "Ixx sólido / c⁴":
        "Solid Ixx / c⁴",
    "Iyy sólido / c⁴":
        "Solid Iyy / c⁴",
    "J sólido / c⁴":
        "Solid J / c⁴",
    "Módulo de flexão sólido / c³":
        "Solid section modulus / c³",
    "Ixx casca / (t c³)":
        "Shell Ixx / (t c³)",
    "Iyy casca / (t c³)":
        "Shell Iyy / (t c³)",
    "J casca / (t c³)":
        "Shell J / (t c³)",
    "Módulo de flexão casca / (t c²)":
        "Shell section modulus / (t c²)",
    "Fator de forma H":
        "Shape factor H",
    "Atrito superficial Cf":
        "Skin friction Cf",
    "Amplificação N (transição)":
        "Amplification N (transition)",
    "Espessura de deslocamento δ*":
        "Displacement thickness δ*",
    "Espessura de quantidade de movimento θ":
        "Momentum thickness θ",
    "Velocidade na fronteira Ue/V":
        "Edge velocity Ue/V",
    "Dissipação CD′":
        "Dissipation CD′",
    "Tensão de corte máxima √Cτ":
        "Maximum shear stress √Cτ",
    "Reynolds local Reθ":
        "Local Reynolds Reθ",
    "Ângulo α":
        "Angle α",
    "CL invíscido":
        "Inviscid CL",
    "Grandeza que queres impor":
        "Quantity you want to set",
    "Recalcular ao mudar":
        "Recalculate on change",
    "Calcular":
        "Calculate",
    "Fixar curva":
        "Pin curve",
    "Mantém este resultado no gráfico para comparar com o próximo":
        "Keeps this result on the chart to compare with the next one",
    "Limpar fixadas":
        "Clear pinned",
    "Cp de referência…":
        "Reference Cp…",
    "Ficheiro de texto com duas colunas: x/c e Cp":
        "Text file with two columns: x/c and Cp",
    "Tabela…":
        "Table…",
    "Ângulo de ataque":
        "Angle of attack",
    "Coeficiente de sustentação":
        "Lift coefficient",
    "Coeficiente de resistência total":
        "Total drag coefficient",
    "Eficiência aerodinâmica":
        "Aerodynamic efficiency",
    "Momento em torno do ponto definido em Condições (0,25 por omissão)":
        "Moment about the point set in Conditions (0.25 by default)",
    "CD atrito":
        "Friction CD",
    "Parcela de atrito":
        "Friction part",
    "CD pressão":
        "Pressure CD",
    "Parcela de pressão":
        "Pressure part",
    "x/c onde o extradorso passa a turbulento":
        "x/c where the upper surface becomes turbulent",
    "x/c onde o intradorso passa a turbulento":
        "x/c where the lower surface becomes turbulent",
    "Cp mínimo":
        "Minimum Cp",
    "Pico de sucção":
        "Suction peak",
    "Charneira":
        "Hinge",
    "Momento de charneira / (½ρV²c²)":
        "Hinge moment / (½ρV²c²)",
    "Distribuição de pressão":
        "Pressure distribution",
    "Perfil e camada limite (δ*)":
        "Airfoil and boundary layer (δ*)",
    "Incluir esteira":
        "Include wake",
    "Escala log":
        "Log scale",
    "Velocidade no ponto  x":
        "Velocity at point  x",
    "Ler":
        "Read",
    "Comando VELS":
        "VELS command",
    "O perfil ou as condições mudaram desde este cálculo. Carrega em Calcular para atualizar.":
        "The airfoil or the conditions changed since this calculation. Press Calculate to update it.",
    "A calcular…":
        "Calculating…",
    "Não convergiu para {0}, nem com aproximação gradual. Costuma indicar perda ou muita separação. Experimenta um "
    "ângulo menor, mais iterações ou mais painéis.":
        "Did not converge for {0}, even with a gradual approach. This usually means stall or heavy separation. Try a "
        "smaller angle, more iterations or more panels.",
    " O gráfico mostra o último resultado válido.":
        " The chart shows the last valid result.",
    "invíscido":
        "inviscid",
    "Este ponto só convergiu com aproximação gradual do ângulo.":
        "This point only converged by approaching the angle gradually.",
    "Há escoamento supersónico local (Cp abaixo do valor crítico). Se for extenso, o resultado deixa de ser fiável.":
        "There is local supersonic flow (Cp below the critical value). If it is extensive, the result is no longer "
        "reliable.",
    "Carrega em Calcular para ver a pressão":
        "Press Calculate to see the pressure",
    "Extradorso":
        "Upper surface",
    "Intradorso":
        "Lower surface",
    "Invíscido":
        "Inviscid",
    "Referência":
        "Reference",
    "Cp crítico {0:.2f}":
        "Critical Cp {0:.2f}",
    "Corpo efetivo (δ*)":
        "Effective body (δ*)",
    "A camada limite só existe no modo viscoso":
        "The boundary layer only exists in viscous mode",
    "sup.":
        "upper",
    "inf.":
        "lower",
    "Já há 6 curvas fixadas. Limpa-as para fixar outras.":
        "There are already 6 pinned curves. Clear them to pin others.",
    "Cp de referência (x, Cp)":
        "Reference Cp (x, Cp)",
    "Texto (*.txt *.dat *.csv *.cp);;Todos (*)":
        "Text (*.txt *.dat *.csv *.cp);;All (*)",
    "O ficheiro precisa de duas colunas de números: x/c e Cp.":
        "The file needs two columns of numbers: x/c and Cp.",
    "Transição extradorso (x/c)":
        "Upper surface transition (x/c)",
    "Transição intradorso (x/c)":
        "Lower surface transition (x/c)",
    "Momento de charneira":
        "Hinge moment",
    "CL máx (α)":
        "Max CL (α)",
    "CL/CD máx (α)":
        "Max CL/CD (α)",
    "CL mín (α)":
        "Min CL (α)",
    "CL/CD mín (α)":
        "Min CL/CD (α)",
    "CD mín":
        "Min CD",
    "Pontos":
        "Points",
    "Vazio usa o Re das Condições. Para uma família, separa por espaços: 100k 200k 500k":
        "Empty uses the Re from Conditions. For a family, separate with spaces: 100k 200k 500k",
    "o das Condições, ou p. ex. 100k 200k 500k":
        "the one in Conditions, or e.g. 100k 200k 500k",
    "Repetir pontos falhados":
        "Retry failed points",
    "Volta a tentar cada ponto não convergido a partir do vizinho mais próximo, com passos de um quarto":
        "Tries each unconverged point again from its nearest neighbour, in quarter steps",
    "Calcular polar":
        "Calculate polar",
    "Força para baixo máxima: o CL mais negativo da polar, e o seu ângulo":
        "Maximum downforce: the most negative CL of the polar, and its angle",
    "Melhor relação entre força para baixo e resistência, e o seu ângulo":
        "Best ratio between downforce and drag, and its angle",
    "Força para baixo\n":
        "Downforce\n",
    "Ainda não há polares. Define o intervalo em cima e carrega em Calcular polar.":
        "There are no polars yet. Set the range above and press Calculate polar.",
    "Ver pontos…":
        "View points…",
    "Mudar nome…":
        "Rename…",
    "Repõe o perfil e as condições desta polar":
        "Restores the airfoil and conditions of this polar",
    "Exportar…":
        "Export…",
    "Apagar":
        "Delete",
    "Importar polar…":
        "Import polar…",
    "Varrer":
        "Sweep",
    "de":
        "from",
    "a":
        "to",
    "passo":
        "step",
    "Não percebi a lista de Re. Exemplo: 100k 200k 500k":
        "I did not understand the Re list. Example: 100k 200k 500k",
    "O início e o fim do intervalo são iguais.":
        "The start and end of the range are the same.",
    " invertido":
        " inverted",
    " e mais {0}":
        " and {0} more",
    "Re {0}: nenhum ponto convergiu":
        "Re {0}: no point converged",
    "Pontos sem convergência, que ficaram fora da polar (habitual na perda). ":
        "Points that did not converge, left out of the polar (usual at stall). ",
    " (faltam {0})":
        " ({0} missing)",
    "O máximo está no fim do intervalo varrido: o CL máximo real pode ser maior":
        "The maximum is at the end of the swept range: the real maximum CL may be higher",
    "O mínimo está no fim do intervalo varrido: a força para baixo máxima real pode ser maior":
        "The minimum is at the end of the swept range: the real maximum downforce may be higher",
    "Esta grandeza não existe nestas polares":
        "This quantity does not exist in these polars",
    "Cp mín":
        "Min Cp",
    "x Cp mín":
        "x of min Cp",
    "C charneira":
        "Hinge C",
    "Nome da polar":
        "Polar name",
    "Exportar polar":
        "Export polar",
    "Polar XFOIL (*.pol *.txt);;CSV (*.csv)":
        "XFOIL polar (*.pol *.txt);;CSV (*.csv)",
    "Pasta para as polares":
        "Folder for the polars",
    "{0} polar(es) exportada(s).":
        "{0} polar(s) exported.",
    "Importar polares":
        "Import polars",
    "Polares (*.pol *.txt *.dat *.plr);;Todos (*)":
        "Polars (*.pol *.txt *.dat *.plr);;All (*)",
    "A polar não tem pontos.":
        "The polar has no points.",
    "Não é uma polar do XFOIL nem um ficheiro de referência do PPLOT.":
        "This is not an XFOIL polar or a PPLOT reference file.",
    "{0} (referência)":
        "{0} (reference)",
    "Ângulo a que a velocidade é especificada":
        "Angle at which the velocity is specified",
    "Zona 12 %":
        "Area 12 %",
    "Quantas vezes aplicar o filtro de Hanning (FILT) antes de gerar":
        "How many times to apply the Hanning filter (FILT) before generating",
    "Forçar simetria":
        "Force symmetry",
    "Comando SYMM: anula a flecha das alterações":
        "SYMM command: cancels the camber of the changes",
    "Velocidade na superfície: arrasta as curvas para a forma desejada":
        "Surface velocity: drag the curves to the shape you want",
    "Perfil resultante":
        "Resulting airfoil",
    "Aplicar ao perfil":
        "Apply to airfoil",
    "Desenhas a velocidade que queres sobre o perfil e o XFOIL (rotina MDES) encontra a geometria que a produz. O "
    "cálculo é invíscido e incompressível. O XFOIL ajusta ligeiramente a tua curva para o perfil poder fechar.":
        "You draw the velocity you want over the airfoil and XFOIL (MDES routine) finds the geometry that produces it. "
        "The calculation is inviscid and incompressible. XFOIL adjusts your curve slightly so the airfoil can close.",
    "Ler velocidade atual":
        "Read velocity",
    "Desfazer":
        "Undo",
    "Repor":
        "Reset",
    "Suavizar":
        "Smooth",
    "Gerar perfil":
        "Generate airfoil",
    "Extradorso pretendido":
        "Requested upper surface",
    "Intradorso pretendido":
        "Requested lower surface",
    "Obtido pelo XFOIL":
        "Obtained by XFOIL",
    "Atual":
        "Current",
    "Novo":
        "New",
    "Novo perfil: espessura {0:.2f} % em {1:.2f}, flecha {2:.2f} % em {3:.2f}. Ainda não foi aplicado.":
        "New airfoil: thickness {0:.2f} % at {1:.2f}, camber {2:.2f} % at {3:.2f}. Not applied yet.",
    "Perfil do projeto inverso aplicado. Ctrl+Z desfaz.":
        "Inverse design airfoil applied. Ctrl+Z undoes.",
    "Comando XFOIL. Enter vazio volta ao menu anterior, ? mostra o menu.":
        "XFOIL command. Empty Enter goes back to the previous menu, ? shows the menu.",
    "Ligação ao resto da aplicação":
        "Link to the rest of the app",
    "Enviar o perfil atual":
        "Send the current airfoil",
    "Carrega na consola o perfil que estás a editar":
        "Loads the airfoil you are editing into the console",
    "Trazer o perfil da consola":
        "Bring the airfoil from the console",
    "Grava o perfil da consola (SAVE) e usa-o na aplicação":
        "Saves the console airfoil (SAVE) and uses it in the app",
    "Reiniciar o XFOIL":
        "Restart XFOIL",
    "Abrir pasta de trabalho":
        "Open working folder",
    "Projeto inverso misto (QDES)":
        "Mixed inverse design (QDES)",
    "Altera só uma parte do perfil. Usa a janela gráfica original do XFOIL:\n"
    "\n"
    "1. Enviar o perfil atual\n"
    "2. OPER, depois ALFA 4 e Enter vazio\n"
    "3. QDES\n"
    "4. MARK e dois cliques na janela gráfica\n"
    "5. MODI: marca pontos, termina com Done\n"
    "6. EXEC 3\n"
    "7. Enter vazio\n"
    "8. Trazer o perfil da consola":
        "Changes only part of the airfoil. Uses the original XFOIL graphics window:\n"
        "\n"
        "1. Send the current airfoil\n"
        "2. OPER, then ALFA 4 and an empty Enter\n"
        "3. QDES\n"
        "4. MARK and two clicks in the graphics window\n"
        "5. MODI: mark points, finish with Done\n"
        "6. EXEC 3\n"
        "7. Empty Enter\n"
        "8. Bring the airfoil from the console",
    "Enviar":
        "Send",
    "Ficheiros gravados nesta consola: {0}":
        "Files saved in this console: {0}",
    "Não consegui abrir a consola: {0}\n":
        "Could not open the console: {0}\n",
    "\n[O XFOIL terminou. Usa «Reiniciar o XFOIL» para começar outra sessão.]\n":
        "\n[XFOIL has ended. Use “Restart XFOIL” to start another session.]\n",
    "A consola não está a correr.":
        "The console is not running.",
    "Perfil «{0}» trazido da consola.":
        "Airfoil “{0}” brought from the console.",
    "A consola não tem um perfil para gravar, ou está à espera de outra resposta.":
        "The console has no airfoil to save, or is waiting for another answer.",
    "Copiar tudo":
        "Copy all",
    "Guardar CSV…":
        "Save CSV…",
    "Remover linhas selecionadas":
        "Remove selected rows",
    "Fechar":
        "Close",
    "Guardar CSV":
        "Save CSV",
    "Língua (Language)":
        "Language (Língua)",
    "A aplicação tem de reiniciar para mudar de língua. Os cálculos a decorrer param.":
        "The app has to restart to change the language. Running calculations stop.",
    "Reiniciar agora":
        "Restart now",
}
