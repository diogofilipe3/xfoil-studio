# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Biblioteca de perfis, calculadora de Reynolds e guia."""
import math
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton,
                               QTextBrowser, QVBoxLayout)

from . import engine as E
from .plots import Plot
from .widgets import Num, fmt_re, ok_cancel
from .idioma import _t


def default_library():
    p = os.path.join(os.path.expanduser("~"), "Desktop", "my work", "airfoils")
    return p if os.path.isdir(p) else ""


class LibraryDialog(QDialog):
    def __init__(self, parent, folder, title=_t("Biblioteca de perfis"), ok=_t("Usar este perfil")):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(860, 540)
        self.folder, self.result_airfoil, self.names = folder, None, []
        self.path_lb = QLabel()
        self.path_lb.setObjectName("muted")
        b = QPushButton(_t("Escolher pasta…"))
        b.clicked.connect(self.pick)
        self.search = QLineEdit(placeholderText=_t("Procurar por nome de ficheiro, p. ex. e387 ou naca"))
        self.search.textChanged.connect(self.refill)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.preview)
        self.list.itemDoubleClicked.connect(lambda *_: self.result_airfoil and self.accept())
        self.plot = Plot("x/c", "y/c", aspect=True, legend=False)
        self.info = QLabel()
        self.bb = ok_cancel(self, ok)
        self.okb = self.bb.buttons()[0]
        top = QHBoxLayout()
        top.addWidget(self.path_lb, 1)
        top.addWidget(b)
        right = QVBoxLayout()
        right.addWidget(self.plot, 1)
        right.addWidget(self.info)
        mid = QHBoxLayout()
        mid.addWidget(self.list, 2)
        mid.addLayout(right, 3)
        lay = QVBoxLayout(self)
        lay.addLayout(top)
        lay.addWidget(self.search)
        lay.addLayout(mid, 1)
        lay.addWidget(self.bb)
        self.scan()

    def pick(self):
        d = QFileDialog.getExistingDirectory(self, _t("Pasta com ficheiros .dat"), self.folder)
        if d:
            self.folder = d
            self.scan()

    def scan(self):
        self.names = []
        if self.folder and os.path.isdir(self.folder):
            self.names = sorted((n for n in os.listdir(self.folder)
                                 if n.lower().endswith((".dat", ".txt", ".cor"))), key=str.lower)
        self.path_lb.setText(_t("{0}  ({1} perfis)").format(self.folder, len(self.names)) if self.folder else
                             _t("Escolhe uma pasta com ficheiros de coordenadas (.dat)."))
        self.refill()

    def refill(self):
        q = self.search.text().lower().split()
        self.list.clear()
        for n in self.names:
            if all(w in n.lower() for w in q):
                self.list.addItem(QListWidgetItem(n))
        if self.list.count():
            self.list.setCurrentRow(0)
        else:
            self.result_airfoil = None
            self.plot.set_data([], empty=_t("Nenhum perfil encontrado") if self.names else _t("Sem perfis nesta pasta"))
            self.info.setText("")

    def preview(self, it, _=None):
        if not it:
            return
        try:
            name, xy = E.read_airfoil(os.path.join(self.folder, it.text()))
            p = E.geometry_params(xy)
        except Exception as ex:
            self.result_airfoil = None
            self.plot.set_data([], empty=_t("Ficheiro ilegível"))
            self.info.setText(str(ex))
            return
        self.result_airfoil = (name, xy)
        self.plot.set_data([dict(x=xy[:, 0], y=xy[:, 1], slot=0, fill=True)])
        self.info.setText(_t("{0}\nEspessura {1:.2f} % em x/c = {2:.2f}.  Flecha {3:.2f} %.  {4} pontos.").format(name, p['thickness']*100, p['x_thickness'], p['camber']*100, len(xy)))


class ReynoldsDialog(QDialog):
    """Re e Mach a partir das condições de voo, com as fórmulas do manual do XFOIL."""

    def __init__(self, parent, type_=1):
        super().__init__(parent)
        self.setWindowTitle(_t("Calcular Reynolds e Mach"))
        self.kind = QComboBox()
        self.kind.addItems([_t("Tipo 1: velocidade e corda fixas"), _t("Tipo 2: voo nivelado, sustentação fixa"),
                            _t("Tipo 3: sustentação e velocidade fixas, corda variável")])
        self.kind.setCurrentIndex(type_ - 1)
        self.v = Num(15, 0.01, 340, 1, 3, suffix=" m/s")
        self.c = Num(200, 0.1, 1e5, 10, 2, suffix=" mm")
        self.h = Num(0, 0, 11000, 100, 0, _t("Atmosfera padrão ISA até 11 km"), " m")
        self.dt = Num(0, -60, 60, 1, 1, _t("Diferença em relação à temperatura ISA"), " °C")
        self.w = Num(2, 0.001, 1e6, 0.1, 3, suffix=" kg")
        self.s = Num(0.3, 1e-4, 1e4, 0.05, 4, suffix=" m²")
        self.ar = Num(8, 0.1, 100, 0.5, 2)
        self.out = QLabel()
        self.out.setObjectName("value")
        self.note = QLabel()
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        self.f = QFormLayout()
        for lb, w in ((_t("Tipo de polar"), self.kind), (_t("Velocidade"), self.v), (_t("Corda"), self.c),
                      (_t("Massa"), self.w), (_t("Área da asa"), self.s), (_t("Alongamento"), self.ar),
                      (_t("Altitude"), self.h), (_t("Desvio de temperatura"), self.dt)):
            self.f.addRow(lb, w)
            (w.currentIndexChanged if w is self.kind else w.valueChanged).connect(self.calc)
        lay = QVBoxLayout(self)
        lay.addLayout(self.f)
        lay.addWidget(self.out)
        lay.addWidget(self.note)
        lay.addWidget(ok_cancel(self, _t("Usar estes valores")))
        self.calc()

    def calc(self):
        t = self.kind.currentIndex() + 1
        for w, on in ((self.v, t != 2), (self.c, t == 1), (self.w, t != 1), (self.s, t != 1), (self.ar, t != 1)):
            self.f.setRowVisible(w, on)
        T0 = 288.15 - 0.0065 * self.h.value()
        p = 101325 * (T0 / 288.15) ** 5.25588
        T = T0 + self.dt.value()
        rho = p / (287.053 * T)
        mu = 1.458e-6 * T ** 1.5 / (T + 110.4)
        a = math.sqrt(1.4 * 287.053 * T)
        W, S, AR, V = self.w.value() * 9.80665, self.s.value(), self.ar.value(), self.v.value()
        if t == 1:
            self.re, self.mach = rho * V * self.c.value() / 1000 / mu, V / a
            names = "Re", "Mach"
        elif t == 2:
            self.re = math.sqrt(2 * rho * W / AR) / mu
            self.mach = math.sqrt(2 / 1.4 * W / S / p)
            names = "Re·√CL", "Mach·√CL"
        else:
            self.re, self.mach = 2 * W / (mu * V * math.sqrt(S * AR)), V / a
            names = "Re·CL", "Mach"
        self.type = t
        self.out.setText(f"{names[0]} = {fmt_re(self.re)}     {names[1]} = {self.mach:.3f}")
        self.note.setText(_t("Ar: ρ = {0:.4f} kg/m³,  μ = {1:.3e} Pa·s,  velocidade do som = {2:.1f} m/s").format(rho, mu, a))


GUIDE = _t("\n"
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
           "</table>\n")


class TextDialog(QDialog):
    def __init__(self, parent, title, text="", html="", path=""):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(820, 640)
        lay = QVBoxLayout(self)
        if html:
            w = QTextBrowser()
            w.setHtml(html)
        else:
            if path:
                with open(path, encoding="latin-1") as f:
                    text = f.read()
            w = QPlainTextEdit(text)
            w.setReadOnly(True)
            w.setObjectName("mono")
            find = QLineEdit(placeholderText=_t("Procurar no texto e premir Enter"))
            find.returnPressed.connect(lambda: self._find(w, find.text()))
            lay.addWidget(find)
        lay.addWidget(w)
        self.w = w

    @staticmethod
    def _find(w, t):
        if t and not w.find(t):
            w.moveCursor(w.textCursor().MoveOperation.Start)
            w.find(t)
