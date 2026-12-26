# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""As cinco áreas de trabalho."""
import os
import re
import threading

import numpy as np
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QIcon, QPixmap, QTextCursor
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QFileDialog, QFormLayout, QGridLayout,
                               QHBoxLayout, QHeaderView, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QSlider,
                               QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from . import engine as E
from .dialogs import LibraryDialog
from .plots import Plot
from .widgets import Field, Num, Readout, TableDialog, Task, fmt_re, positive, re_list
from .idioma import _t


def button(text, slot, primary=False, tip=""):
    b = QPushButton(text)
    b.clicked.connect(lambda *_: slot())
    if primary:
        b.setObjectName("primary")
    b.setToolTip(tip)
    return b


def hrow(*ws, stretch=True):
    h = QHBoxLayout()
    h.setSpacing(8)
    for w in ws:
        h.addWidget(w) if isinstance(w, QWidget) else h.addSpacing(w)
    if stretch:
        h.addStretch()
    return h


def muted(text=""):
    l = QLabel(text)
    l.setObjectName("muted")
    l.setWordWrap(True)
    return l


# ==========================================================================
# Geometria
# ==========================================================================

# tipo: (nome, descrição, [(chave, rótulo, valor, mín, máx, passo, decimais, sufixo, fator)])
OPS = {
    "tset": (_t("Espessura e flecha máximas"), _t("Define os novos máximos, em % da corda."),
             [("t", _t("Espessura"), 12, 0.1, 60, .5, 3, " %", .01), ("c", _t("Flecha"), 0, -20, 20, .25, 3, " %", .01)]),
    "tfac": (_t("Escalar espessura e flecha"), _t("Multiplica os valores atuais."),
             [("t", _t("Fator de espessura"), 1, .01, 10, .05, 3, " ×", 1), ("c", _t("Fator de flecha"), 1, -10, 10, .05, 3, " ×", 1)]),
    "high": (_t("Posição dos máximos"), _t("Desloca os pontos de espessura e flecha máximas ao longo da corda."),
             [("t", _t("x/c da espessura"), .3, .01, .99, .01, 3, "", 1), ("c", _t("x/c da flecha"), .4, .01, .99, .01, 3, "", 1)]),
    "lera": (_t("Raio do bordo de ataque"), _t("Fator aproximado entre o raio novo e o atual."),
             [("f", _t("Raio novo / atual"), 1, .01, 20, .1, 3, " ×", 1), ("d", _t("Distância de transição"), 0.2, .001, 1, .05, 3, " c", 1)]),
    "tgap": (_t("Espessura do bordo de fuga"), _t("Abre ou fecha o bordo de fuga."),
             [("gap", _t("Abertura"), 0.2, 0, 20, .05, 3, " %", .01), ("d", _t("Distância de transição"), 0.5, 0, 1, .05, 3, " c", 1)]),
    "flap": ("Flap", _t("Deflexão positiva para baixo. O momento de charneira aparece em Ponto e Polares."),
             [("x", _t("Charneira x/c"), .75, .01, .99, .01, 3, "", 1), ("yt", _t("Altura na espessura (0 a 1)"), .5, -1, 2, .1, 3, "", 1),
              ("deg", _t("Deflexão"), 10, -60, 60, 1, 2, " °", 1)]),
    "cadd": (_t("Suavizar cantos"), _t("Acrescenta pontos onde o contorno faz ângulos grandes. Recomendado para perfis Eppler e Selig."),
             [("angle", _t("Ângulo limite"), 10, .5, 90, 1, 2, " °", 1), ("spline", _t("Spline (1 uniforme, 2 arco)"), 1, 1, 2, 1, 0, "", 1)]),
    "camber": (_t("Somar linha de flecha"), _t("Um par x/c  y/c por linha, de 0 a 1."), "0 0\n0.4 0.02\n1 0"),
    "loading": (_t("Somar carga ΔCp"), _t("Um par x/c  ΔCp por linha. Repete um x/c para criar uma quebra."), "0 0.5\n0.8 0.5\n0.8 0.5\n1 0"),
    "blend": (_t("Misturar com outro perfil"), _t("0 mantém o atual, 1 passa a ser o outro. Fora de 0 a 1 extrapola."),
              [("frac", _t("Fração"), .5, -2, 3, .05, 3, "", 1)]),
    "lins": (_t("Escala vertical linear"), _t("Escala y que varia linearmente entre duas posições."),
             [("x1", "x/c 1", 0, -1, 2, .05, 3, "", 1), ("f1", _t("Escala 1"), 1, -10, 10, .05, 3, " ×", 1),
              ("x2", "x/c 2", 1, -1, 2, .05, 3, "", 1), ("f2", _t("Escala 2"), 1, -10, 10, .05, 3, " ×", 1)]),
    "scal": (_t("Escalar x e y"), _t("Atenção: Re e os coeficientes do XFOIL referem-se a uma corda unitária."),
             [("x", _t("Fator x"), 1, -100, 100, .05, 4, " ×", 1), ("y", _t("Fator y"), 1, -100, 100, .05, 4, " ×", 1)]),
    "tran": (_t("Transladar"), "", [("dx", "Δx", 0, -10, 10, .01, 4, "", 1), ("dy", "Δy", 0, -10, 10, .01, 4, "", 1)]),
    "adeg": (_t("Rodar"), _t("Roda em torno da origem."), [("deg", _t("Ângulo"), 0, -180, 180, .5, 3, " °", 1)]),
    "dero": (_t("Nivelar a corda"), _t("Roda o perfil até a corda ficar horizontal."), []),
    "unit": (_t("Normalizar a corda"), _t("Corda unitária com o bordo de ataque na origem."), []),
}


INVERT = {"type": "scal", "x": 1.0, "y": -1.0}


def describe(op):
    t = op["type"]
    if op == INVERT:
        return _t("Perfil invertido")
    if t == "coords":
        return _t("Contorno editado com o rato")
    if t == "inverse":
        return _t("Projeto inverso (α = {0:g}°)").format(op['alpha'])
    name, _, fields = OPS[t]
    if t == "blend":
        return _t("Mistura {0:g} com {1}").format(op['frac'], op.get('name', _t("outro perfil")))
    if isinstance(fields, str) or not fields:
        return name
    vals = ", ".join(f"{op[k] / f:.4g}{suf}" for k, _, _, _, _, _, _, suf, f in fields)
    return f"{name}: {vals}"


class GeometryPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.plot = Plot("x/c", "y/c", aspect=True)
        self.plot.getViewBox().editor = None
        self.nodes = QCheckBox(_t("Mostrar painéis"))
        self.camb = QCheckBox(_t("Linha média"))
        self.camb.setChecked(True)
        self.orig = QCheckBox(_t("Perfil original"))
        self.orig.setChecked(True)
        for c in (self.nodes, self.camb, self.orig):
            c.toggled.connect(self.redraw)
        self.edit = QPushButton(_t("Editar contorno com o rato"), checkable=True)
        self.edit.toggled.connect(self._toggle_edit)
        self.radius = QSlider(Qt.Horizontal, minimum=2, maximum=50, value=15)
        self.radius.setFixedWidth(130)
        self.radius.setToolTip(_t("Extensão da zona arrastada, em % da corda"))
        self.rad_lb = muted(_t("Zona 15 %"))
        self.radius.valueChanged.connect(lambda v: self.rad_lb.setText(_t("Zona {0} %").format(v)))
        self.props = QTableWidget(0, 2)
        self.props.horizontalHeader().hide()
        self.props.verticalHeader().hide()
        self.props.setShowGrid(False)
        self.props.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.props.setSelectionMode(QAbstractItemView.NoSelection)
        self.props.setFocusPolicy(Qt.NoFocus)
        self.props.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.props.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.props.verticalHeader().setDefaultSectionSize(23)

        left = QWidget()
        l = QVBoxLayout(left)
        l.setContentsMargins(0, 0, 0, 0)
        l.addLayout(hrow(self.edit, self.radius, self.rad_lb, 12, self.nodes, self.camb, self.orig))
        l.addWidget(self.plot, 1)

        # Painel de modificações
        self.kind = QComboBox()
        self.kind.setMaxVisibleItems(20)
        for k, v in OPS.items():
            self.kind.addItem(v[0], k)
        self.kind.currentIndexChanged.connect(self._build_form)
        self.desc = muted()
        self.form_host = QWidget()
        self.form = QFormLayout(self.form_host)
        self.form.setContentsMargins(0, 0, 0, 0)
        self.hist = QListWidget()
        self.hist.setMinimumHeight(70)
        self.hist.setToolTip(_t("O XFOIL repete estas operações por ordem, a partir do perfil original"))
        right = QWidget()
        right.setFixedWidth(300)
        r = QVBoxLayout(right)
        r.setContentsMargins(12, 0, 0, 0)
        h1 = QLabel(_t("Modificar"))
        h1.setObjectName("h")
        r.addWidget(h1)
        r.addWidget(self.kind)
        r.addWidget(self.desc)
        r.addWidget(self.form_host)
        r.addWidget(button(_t("Aplicar"), self.apply, True))
        self.inv_b = button(_t("Inverter perfil"), self.invert,
                            tip=_t("Vira o perfil de cabeça para baixo, para força para baixo (asa de carro). Carrega outra vez para o repor"))
        r.addWidget(self.inv_b)
        h2 = QLabel(_t("Modificações aplicadas"))
        h2.setObjectName("h")
        r.addSpacing(10)
        r.addWidget(h2)
        r.addWidget(self.hist, 1)
        r.addLayout(hrow(button(_t("Remover"), self.remove_op), button(_t("Remover todas"), self.clear_ops)))
        h3 = QLabel(_t("Propriedades"))
        h3.setObjectName("h")
        r.addSpacing(10)
        r.addWidget(h3)
        r.addWidget(self.props, 3)
        lay = QHBoxLayout(self)
        lay.addWidget(left, 1)
        lay.addWidget(right)
        self.fields, self._other, self._drag = {}, None, None
        self._build_form()

    def _build_form(self):
        while self.form.rowCount():
            self.form.removeRow(0)
        self.fields = {}
        k = self.kind.currentData()
        name, desc, fields = OPS[k]
        self.desc.setText(desc)
        self.desc.setVisible(bool(desc))
        if isinstance(fields, str):
            t = QPlainTextEdit(fields)
            t.setObjectName("mono")
            t.setFixedHeight(96)
            self.form.addRow(t)
            self.fields["points"] = t
            return
        cur = {}
        if self.win.geo:
            p = self.win.geo["params"]
            cur = {"tset": dict(t=p["thickness"], c=p["camber"]), "tgap": dict(gap=p["te_gap"]),
                   "high": dict(t=p["x_thickness"], c=p["x_camber"])}.get(k, {})
        for key, lb, v, lo, hi, st, dec, suf, f in fields:
            w = Num(cur[key] / f if key in cur else v, lo, hi, st, dec, suffix=suf)
            self.fields[key] = (w, f)
            self.form.addRow(lb, w)
        if k == "blend":
            self._other = None
            self.other_btn = button(_t("Escolher perfil…"), self._pick_other)
            self.form.addRow(_t("Outro perfil"), self.other_btn)

    def _pick_other(self):
        d = LibraryDialog(self, self.win.library, _t("Escolher o outro perfil"), _t("Escolher"))
        if d.exec() and d.result_airfoil:
            self._other = d.result_airfoil
            self.win.set_library(d.folder)
            self.other_btn.setText(self._other[0][:26])

    def apply(self):
        k = self.kind.currentData()
        op = {"type": k}
        if "points" in self.fields:
            pts = [E._floats(l) for l in self.fields["points"].toPlainText().splitlines() if l.strip()]
            if len(pts) < 2 or any(p is None or len(p) != 2 for p in pts):
                return self.win.warn(_t("Escreve um par de números por linha, por exemplo: 0.4 0.02"))
            op["points"] = pts
        else:
            for key, (w, f) in self.fields.items():
                w.interpretText()
                op[key] = w.value() * f
        if k == "blend":
            if not self._other:
                return self.win.warn(_t("Escolhe primeiro o outro perfil."))
            op["name"], op["coords"] = self._other[0], self._other[1].tolist()
        self.win.push_op(op)

    def invert(self):
        ops = list(self.win.design.ops)
        if ops and ops[-1] == INVERT:
            self.win.set_ops(ops[:-1])
            return
        self.win.push_op(dict(INVERT))
        self.win.status(_t("Perfil invertido. A força para baixo é o CL negativo: nas Polares, varre por exemplo de -16 a 6."))

    def remove_op(self):
        i = self.hist.currentRow()
        if i >= 0:
            ops = list(self.win.design.ops)
            del ops[i]
            self.win.set_ops(ops)

    def clear_ops(self):
        if self.win.design.ops:
            self.win.set_ops([])

    # -- edição direta -------------------------------------------------------
    def _toggle_edit(self, on):
        self.plot.getViewBox().editor = self._on_drag if on else None
        self.plot.setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        if on:
            self.win.status(_t("Arrasta o contorno para o deformar. Ctrl+Z desfaz."))

    def _on_drag(self, stage, x0, y0, x, y):
        if not self.win.geo:
            return
        xy = self.win.geo["xy"]
        if stage == "start":
            d = np.hypot(*(xy - [x0, y0]).T)
            i = int(np.argmin(d))
            c = self.win.geo["params"]["chord"]
            if d[i] > 0.06 * c:
                self._drag = None
                return self.win.status(_t("Começa a arrastar mais perto do contorno."))
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            u = np.clip(np.abs(s - s[i]) / (self.radius.value() / 100 * c), 0, 1)
            self._drag = (np.cos(u * np.pi / 2) ** 2)[:, None]
        if self._drag is None:
            return
        new = xy + self._drag * [x - x0, y - y0]
        if stage == "end":
            self._drag = None
            self.win.push_op({"type": "coords", "coords": new.tolist()})
        else:
            self.redraw(preview=new)

    # -- desenho ---------------------------------------------------------------
    def redraw(self, *_, preview=None):
        g = self.win.geo
        if not g:
            return
        xy, p = g["xy"], g["params"]
        ser = []
        o = self.win.geo0
        if self.orig.isChecked() and o is not None and self.win.design.ops:
            ser.append(dict(name="Original", x=o[:, 0], y=o[:, 1], slot="muted", dash=1, width=1.2, hover=False))
        ser.append(dict(name=_t("Perfil atual"), x=xy[:, 0], y=xy[:, 1], slot=0, fill=True,
                        symbol=5 if self.nodes.isChecked() else None))
        if self.camb.isChecked():
            te = 0.5 * (xy[0] + xy[-1])
            e = (te - p["le"])
            n = np.array([-e[1], e[0]])
            pts = p["le"] + np.outer(p["xs"], e) + np.outer(p["camber_line"], n)
            ser.append(dict(name=_t("Linha média"), x=pts[:, 0], y=pts[:, 1], slot=1, width=1.5))
        if preview is not None:
            ser.append(dict(name=_t("Nova forma"), x=preview[:, 0], y=preview[:, 1], slot=1))
        self.plot.set_data(ser, keep_view=preview is not None or self.edit.isChecked())

    def refresh(self):
        self.redraw()
        self._build_form()
        self.hist.clear()
        for op in self.win.design.ops:
            self.hist.addItem(describe(op))
        if not self.win.design.ops:
            self.hist.setToolTip(_t("Ainda sem modificações"))
        g = self.win.geo
        if not g:
            return
        p, b = g["params"], g["bend"]
        rows = [(_t("Espessura máxima"), _t("{0:.3f} % em {1:.3f}").format(p['thickness']*100, p['x_thickness'])),
                (_t("Flecha máxima"), _t("{0:.3f} % em {1:.3f}").format(p['camber']*100, p['x_camber'])),
                (_t("Bordo de fuga"), f"{p['te_gap']*100:.3f} %"), (_t("Corda"), f"{p['chord']:.4f}"),
                (_t("Nós de painel"), f"{p['n']}")]
        for k, n in (("area", _t("Área / c²")), ("perimeter", _t("Perímetro / c")), ("xc", _t("Centroide x")), ("yc", _t("Centroide y")),
                     ("ixx", _t("Ixx sólido / c⁴")), ("iyy", _t("Iyy sólido / c⁴")), ("j", _t("J sólido / c⁴")),
                     ("wx", _t("Módulo de flexão sólido / c³")), ("ixx_t", _t("Ixx casca / (t c³)")),
                     ("iyy_t", _t("Iyy casca / (t c³)")), ("j_t", _t("J casca / (t c³)")),
                     ("wx_t", _t("Módulo de flexão casca / (t c²)"))):
            if k in b:
                rows.append((n, f"{b[k]:.5g}"))
        self.props.setRowCount(len(rows))
        for i, (a, v) in enumerate(rows):
            self.props.setItem(i, 0, QTableWidgetItem(a))
            it = QTableWidgetItem(v)
            it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.props.setItem(i, 1, it)


# ==========================================================================
# Ponto de análise
# ==========================================================================

BL_PLOTS = [("H", _t("Fator de forma H"), "H"), ("CF", _t("Atrito superficial Cf"), "Cf"),
            ("N", _t("Amplificação N (transição)"), "N"), ("DS", _t("Espessura de deslocamento δ*"), "δ*"),
            ("TH", _t("Espessura de quantidade de movimento θ"), "θ"), ("UE", _t("Velocidade na fronteira Ue/V"), "Ue/V"),
            ("CD", _t("Dissipação CD′"), "CD′"), ("CT", _t("Tensão de corte máxima √Cτ"), "√Cτ"), ("RT", _t("Reynolds local Reθ"), "Reθ")]


def sonic_cp(m):
    if m <= 0:
        return None
    return 2 / (1.4 * m * m) * (((1 + .2 * m * m) / 1.2) ** 3.5 - 1)


def alpha_line(le, alpha):
    """Direção do vento pelo bordo de ataque; o XFOIL mede α a partir do eixo x."""
    a = np.radians(alpha)
    p = le + np.outer([-.12, .7], [np.cos(a), np.sin(a)])
    return dict(x=p[:, 0], y=p[:, 1], slot=7, hover=False)


class PointPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.res, self.pins, self.ref = win, None, [], None
        self.task, self.stale = None, False
        self.mode = QComboBox()
        for t, k in ((_t("Ângulo α"), "ALFA"), ("CL", "CL"), (_t("CL invíscido"), "CLI")):
            self.mode.addItem(t, k)
        self.mode.setToolTip(_t("Grandeza que queres impor"))
        self.val = Num(4, -40, 40, .5, 3, suffix=" °")
        self.val.setFixedWidth(96)
        self.auto = QCheckBox(_t("Recalcular ao mudar"))
        self.auto.setChecked(True)
        self.go = button(_t("Calcular"), self.run, True)
        self.pin_b = button(_t("Fixar curva"), self.pin, tip=_t("Mantém este resultado no gráfico para comparar com o próximo"))
        self.unpin_b = button(_t("Limpar fixadas"), self.unpin)
        self.ref_b = button(_t("Cp de referência…"), self.load_ref, tip=_t("Ficheiro de texto com duas colunas: x/c e Cp"))
        self.tab_b = button(_t("Tabela…"), self.table)
        self.mode.currentIndexChanged.connect(self._mode)
        self.val.valueChanged.connect(lambda *_: self.auto.isChecked() and self.run())
        self.timer = QTimer(singleShot=True, interval=350)
        self.timer.timeout.connect(self.run)

        self.out = {}
        row = QHBoxLayout()
        for k, lb, tip in (("alpha", "α", _t("Ângulo de ataque")), ("cl", "CL", _t("Coeficiente de sustentação")),
                           ("cd", "CD", _t("Coeficiente de resistência total")), ("ld", "CL/CD", _t("Eficiência aerodinâmica")),
                           ("cm", "CM", _t("Momento em torno do ponto definido em Condições (0,25 por omissão)")),
                           ("cdf", _t("CD atrito"), _t("Parcela de atrito")), ("cdp", _t("CD pressão"), _t("Parcela de pressão")),
                           ("xtr_top", _t("Transição sup."), _t("x/c onde o extradorso passa a turbulento")),
                           ("xtr_bot", _t("Transição inf."), _t("x/c onde o intradorso passa a turbulento")),
                           ("cpmin", _t("Cp mínimo"), _t("Pico de sucção")), ("hinge_m", _t("Charneira"), _t("Momento de charneira / (½ρV²c²)"))):
            self.out[k] = Readout(lb, tip)
            row.addWidget(self.out[k])
        row.addStretch()
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()

        self.cp = Plot("x/c", "Cp", _t("Distribuição de pressão"), invert_y=True)
        self.body = Plot("x/c", "y/c", _t("Perfil e camada limite (δ*)"), aspect=True, legend=False)
        self.bl = Plot("x/c", "H")
        self.bl_kind = QComboBox()
        for k, t, _ in BL_PLOTS:
            self.bl_kind.addItem(t, k)
        self.bl_kind.currentIndexChanged.connect(self.draw_bl)
        self.wake = QCheckBox(_t("Incluir esteira"))
        self.wake.toggled.connect(self.draw_bl)
        self.logy = QCheckBox(_t("Escala log"))
        self.logy.toggled.connect(self.draw_bl)
        self.px, self.py = Num(.5, -10, 10, .05, 3), Num(.2, -10, 10, .05, 3)
        self.probe_lb = QLabel("")
        self.probe_lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
        rw = QWidget()
        rl = QVBoxLayout(rw)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.addLayout(hrow(self.bl_kind, self.wake, self.logy))
        rl.addWidget(self.bl, 1)
        rl.addLayout(hrow(QLabel(_t("Velocidade no ponto  x")), self.px, QLabel("y"), self.py,
                          button(_t("Ler"), self.probe, tip=_t("Comando VELS"))))
        rl.addWidget(self.probe_lb)
        lw = QSplitter(Qt.Vertical)
        lw.addWidget(self.cp)
        lw.addWidget(self.body)
        lw.setSizes([460, 190])
        sp = QSplitter()
        sp.addWidget(lw)
        sp.addWidget(rw)
        sp.setSizes([640, 440])
        lay = QVBoxLayout(self)
        lay.addLayout(hrow(self.mode, self.val, self.go, self.auto, 12, self.pin_b, self.unpin_b, self.ref_b, self.tab_b))
        lay.addLayout(row)
        lay.addWidget(self.msg)
        lay.addWidget(sp, 1)
        self._buttons()

    def _mode(self):
        a = self.mode.currentData() == "ALFA"
        self.val.blockSignals(True)
        self.val.setSuffix(" °" if a else "")
        self.val.setSingleStep(.5 if a else .1)
        if self.res and self.res["converged"]:
            self.val.setValue(self.res["alpha" if a else "cl"])
        self.val.blockSignals(False)

    def _buttons(self):
        ok = bool(self.res and self.res["converged"])
        self.pin_b.setEnabled(ok)
        self.tab_b.setEnabled(ok)
        self.unpin_b.setEnabled(bool(self.pins))

    def invalidate(self):
        """O perfil ou as condições mudaram."""
        self.stale = True
        if self.auto.isChecked() and self.win.tabs.currentWidget() is self:
            self.timer.start()
        elif self.res:
            self._note(_t("O perfil ou as condições mudaram desde este cálculo. Carrega em Calcular para atualizar."))

    def shown(self):
        if self.stale and self.auto.isChecked():
            self.timer.start(0)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def run(self, probes=()):
        self.timer.stop()
        c = self.win.conditions()
        if c is None or not self.win.design_ok:
            return
        self.val.interpretText()
        if self.task:
            self.task.cancel()
        d, mode, v = self.win.snapshot(), self.mode.currentData(), self.val.value()
        self.stale = False
        self.go.setText(_t("A calcular…"))
        self.cond = c

        def done(r):
            if self.task is not t:
                return
            self.task = None
            self.go.setText(_t("Calcular"))
            self.show_result(r, c, mode, v)

        def fail(m):
            if self.task is t:
                self.task = None
                self.go.setText(_t("Calcular"))
                if m:
                    self._note(m)

        t = self.task = Task(lambda job, _: self.win.engine.point(d, c, mode, v, probes, job), done, fail)

    def show_result(self, r, c, mode, v):
        lab = f"α = {v:g}°" if mode == "ALFA" else f"CL = {v:g}"
        if not r["converged"]:
            self._note(_t("Não convergiu para {0}, nem com aproximação gradual. Costuma indicar perda ou muita separação. Experimenta um "
                          "ângulo menor, mais iterações ou mais painéis.").format(lab) +
                       (_t(" O gráfico mostra o último resultado válido.") if self.res else ""))
            return
        self.res = r
        r["label"] = f"{self.win.design.source.name}, α = {r['alpha']:.2f}°, " + (f"Re = {fmt_re(c.re)}" if c.viscous else _t("invíscido"))
        r["mach"] = c.mach if c.type != 2 else 0
        notes = []
        if r["ramped"]:
            notes.append(_t("Este ponto só convergiu com aproximação gradual do ângulo."))
        cs = sonic_cp(r["mach"])
        if cs is not None and r["cpmin"] < cs:
            notes.append(_t("Há escoamento supersónico local (Cp abaixo do valor crítico). Se for extenso, o resultado deixa de ser fiável."))
        self._note(" ".join(notes))
        visc = r["viscous"]
        S = lambda k, f: self.out[k].set(f.format(r[k]) if k in r and r[k] is not None else "–")
        S("alpha", "{:.3f}°"), S("cl", "{:.4f}"), S("cm", "{:.4f}"), S("cpmin", "{:.3f}")
        for k, f in (("cd", "{:.5f}"), ("cdp", "{:.5f}"), ("xtr_top", "{:.3f}"), ("xtr_bot", "{:.3f}")):
            S(k, f) if visc else self.out[k].set("–")
        self.out["cdf"].set(f"{r['cd'] - r['cdp']:.5f}" if visc else "–")
        self.out["ld"].set(f"{r['cl'] / r['cd']:.1f}" if visc and r["cd"] > 0 else "–")
        self.out["hinge_m"].setVisible(r.get("hinge_m") is not None)
        S("hinge_m", "{:.6f}")
        if r.get("probes"):
            u, w, q, cp = r["probes"][0]
            self.probe_lb.setText(f"u/V = {u:.4f}    v/V = {w:.4f}    |q|/V = {q:.4f}    Cp = {cp:.4f}")
        else:
            self.probe_lb.setText("")
        self._buttons()
        self.draw()

    def draw(self):
        r = self.res
        if not r:
            self.cp.set_data([], empty=_t("Carrega em Calcular para ver a pressão"))
            return
        x, cp = r["cp"][:, 0], r["cp"][:, 2]
        i = int(np.argmin(x))
        ser = [dict(name=_t("Extradorso"), x=x[:i + 1], y=cp[:i + 1], slot=0), dict(name=_t("Intradorso"), x=x[i:], y=cp[i:], slot=1)]
        if r.get("cp_inv") is not None:
            ser.append(dict(name=_t("Invíscido"), x=r["cp_inv"][:, 0], y=r["cp_inv"][:, 2], slot="muted", dash=1, width=1.2))
        for k, p in enumerate(self.pins):
            ser.append(dict(name=p["label"], x=p["cp"][:, 0], y=p["cp"][:, 2], slot=2 + k % 6, width=1.5))
        if self.ref is not None:
            ser.append(dict(name=_t("Referência"), x=self.ref[:, 0], y=self.ref[:, 1], slot="ink", symbol=6, noline=True))
        cs = sonic_cp(r["mach"])
        lo = min(s["y"].min() for s in ser)
        self.cp.set_data(ser, hlines=[(cs, _t("Cp crítico {0:.2f}").format(cs))] if cs is not None and cs > 1.6 * lo else [])
        xy = r["cp"][:, :2]
        b = [dict(name=_t("Perfil"), x=xy[:, 0], y=xy[:, 1], slot=0, fill=True, hover=False)]
        if r["viscous"]:
            n = len(xy)
            t = np.gradient(xy, axis=0)
            t /= np.hypot(*t.T)[:, None]
            nrm = np.stack([t[:, 1], -t[:, 0]], 1)
            ds = r["bl"][:n, 4]
            e = xy + nrm * ds[:, None]
            b.append(dict(name=_t("Corpo efetivo (δ*)"), x=e[:, 0], y=e[:, 1], slot=1, width=1.5,
                          extra=[f"δ* = {v:.5f}" for v in ds]))
        self.body.set_data(b + [alpha_line(xy[i], r["alpha"])])
        self.draw_bl()

    def _bl_data(self, r, k):
        """[(x, y) extradorso, (x, y) intradorso]"""
        if k in ("DS", "TH"):
            n = len(r["cp"])
            j = {"DS": 4, "TH": 5}[k]
            t = r["bl"]
            ue = t[:n, 3]
            i = int(np.argmax(ue < 0)) if (ue < 0).any() else int(np.argmin(t[:n, 1]))
            w = t[n:]
            top = np.vstack([t[:i][::-1], w]) if self.wake.isChecked() else t[:i][::-1]
            bot = np.vstack([t[i:n], w]) if self.wake.isChecked() else t[i:n]
            return [(top[:, 1], top[:, j]), (bot[:, 1], bot[:, j])]
        secs = r.get("vplo", {}).get(k, [])[:2]
        out = []
        for s in secs:
            has_wake = s[-1, 0] > r["cp"][:, 0].max() + .3
            if has_wake and not self.wake.isChecked():
                s = s[:len(s) - (len(r["bl"]) - len(r["cp"]))]
            if len(s):
                out.append((s[:, 0], s[:, 1]))
        return out

    def draw_bl(self):
        k = self.bl_kind.currentData()
        _, title, yl = next(b for b in BL_PLOTS if b[0] == k)
        self.bl.set_labels("x/c", yl, title)
        r = self.res
        if not r or not r["viscous"]:
            self.bl.setLogMode(y=False)
            return self.bl.set_data([], empty=_t("A camada limite só existe no modo viscoso") if r else "")
        ser, hl = [], []
        for (x, y), n, sl in zip(self._bl_data(r, k), (_t("Extradorso"), _t("Intradorso")), (0, 1)):
            if self.logy.isChecked():
                y = np.log10(np.where(y > 0, y, np.nan))
            ser.append(dict(name=n, x=x, y=y, slot=sl))
        for p_i, p in enumerate(self.pins):
            if p["viscous"]:
                for (x, y), side, dash in zip(self._bl_data(p, k), (_t("sup."), _t("inf.")), (0, 1)):
                    if self.logy.isChecked():
                        y = np.log10(np.where(y > 0, y, np.nan))
                    ser.append(dict(name=f"{p['label']} {side}", x=x, y=y, slot=2 + p_i % 6, dash=dash, width=1.3))
        if self.logy.isChecked():
            self.bl.set_labels("x/c", f"log₁₀ {yl}")
        elif k == "N":
            hl = [(self.cond.ncrit, f"Ncrit {self.cond.ncrit:g}")]
        elif k == "CF":
            hl = [(0, "")]
        self.bl.set_data(ser, hlines=hl)

    def pin(self):
        if len(self.pins) >= 6:
            return self.win.warn(_t("Já há 6 curvas fixadas. Limpa-as para fixar outras."))
        self.pins.append(self.res)
        self._buttons()
        self.draw()

    def unpin(self):
        self.pins = []
        self.ref = None
        self._buttons()
        self.draw()

    def load_ref(self):
        p, _ = QFileDialog.getOpenFileName(self, _t("Cp de referência (x, Cp)"), "", _t("Texto (*.txt *.dat *.csv *.cp);;Todos (*)"))
        if not p:
            return
        rows = []
        with open(p, encoding="latin-1") as f:
            for l in f:
                v = E._floats(l)
                if v and len(v) >= 2:
                    rows.append((v[0], v[2] if len(v) >= 3 else v[1]))
        if len(rows) < 2:
            return self.win.warn(_t("O ficheiro precisa de duas colunas de números: x/c e Cp."))
        self.ref = np.array(rows)
        self.unpin_b.setEnabled(True)
        self.draw()

    def probe(self):
        self.px.interpretText(), self.py.interpretText()
        self.run(probes=[(self.px.value(), self.py.value())])

    def table(self):
        r = self.res
        heads, rows = ["x/c", "y/c", "Cp"], r["cp"]
        fm = ["{:.5f}"] * 3
        if r["viscous"]:
            n = len(rows)
            heads += ["Ue/V", "δ*", "θ", "Cf", "H"]
            rows = np.hstack([rows, r["bl"][:n, 3:8]])
            fm += ["{:.5f}", "{:.6f}", "{:.6f}", "{:.6f}", "{:.3f}"]
        TableDialog(self, r["label"], heads, rows, fm).exec()


# ==========================================================================
# Polares
# ==========================================================================

AXES = [("alpha", "cl", "α (°)", "CL"), ("cd", "cl", "CD", "CL"), ("alpha", "cm", "α (°)", "CM"),
        ("alpha", "ld", "α (°)", "CL/CD"), ("cl", "ld", "CL", "CL/CD"), ("alpha", "cd", "α (°)", "CD"),
        ("cl", "pf", "CL", "CL^1.5/CD"), ("xtr_top", "cl", _t("Transição extradorso (x/c)"), "CL"),
        ("xtr_bot", "cl", _t("Transição intradorso (x/c)"), "CL"), ("alpha", "cpmin", "α (°)", _t("Cp mínimo")),
        ("alpha", "chinge", "α (°)", _t("Momento de charneira")), ("cl", "cdp", "CL", _t("CD pressão"))]


def polar_col(p, k):
    c = p["cols"]
    if k in c:
        return np.asarray(c[k], float)
    cl, cd = np.asarray(c.get("cl", []), float), np.asarray(c.get("cd", []), float)
    if k in ("ld", "pf") and len(cd) and len(cd) == len(cl):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(cd > 0, cl / cd if k == "ld" else np.where(cl > 0, np.abs(cl) ** 1.5, np.nan) / cd, np.nan)
    return None


def polar_text(p):
    """Mesmo formato que o PWRT do XFOIL, para o PGET e o PPLOT o lerem."""
    h, c = p["head"], p["cols"]
    ty = {1: (1, 1), 2: (2, 2), 3: (3, 1)}[int(h.get("type", 1))]
    rl = {1: "Reynolds number fixed       ", 2: "Reynolds number ~ 1/sqrt(CL)", 3: "Reynolds number ~ 1/CL      "}[ty[0]]
    ml = {1: "Mach number fixed      ", 2: "Mach number ~ 1/sqrt(CL)"}[ty[1]]
    ex = [(k, n) for k, n in (("cpmin", "Cpmin"), ("xcpmin", "XCpmin"), ("chinge", "Chinge")) if k in c]
    out = ["  ", "       XFOIL         Version 6.99", "  ", f" Calculated polar for: {p['name'][:48]:<48}", "  ",
           f" {ty[0]} {ty[1]} {rl}  {ml}", "  ",
           f" xtrf ={h.get('xtr_top', 1):8.3f} (top)    {h.get('xtr_bot', 1):8.3f} (bottom)  ",
           f" Mach ={h.get('mach', 0):8.3f}     Re ={h.get('re', 0) / 1e6:10.3f} e 6     Ncrit ={h.get('ncrit', 9):8.3f}", "  ",
           "  alpha     CL        CD       CDp       CM   " + "".join(f"{n:>9}" for _, n in ex) + "  Top Xtr  Bot Xtr",
           " ------ -------- --------- --------- --------" + " --------" * len(ex) + " -------- --------"]
    for i in range(len(c["alpha"])):
        g = lambda k: float(c[k][i]) if k in c else 0.0
        out.append(f"{g('alpha'):7.3f} {g('cl'):8.4f} {g('cd'):9.5f} {g('cdp'):9.5f} {g('cm'):8.4f}" +
                   "".join(f" {g(k):8.{5 if k == 'chinge' else 4}f}" for k, _ in ex) + f" {g('xtr_top'):8.4f} {g('xtr_bot'):8.4f}")
    return "\n".join(out) + "\n"


class PolarPage(QWidget):
    HEADS = ["Polar", "Re", "Ncrit", _t("CL máx (α)"), _t("CL/CD máx (α)"), _t("CL mín (α)"), _t("CL/CD mín (α)"),
             _t("CD mín"), "α CL=0", "dCL/dα", _t("Pontos")]
    DOWN = 5, 6     # colunas da força para baixo

    def __init__(self, win):
        super().__init__()
        self.win, self.polars, self.tasks, self.live, self._seq = win, [], [], {}, 0
        self.var = QComboBox()
        self.var.addItem("α (°)", "ALFA")
        self.var.addItem("CL", "CL")
        self.var.currentIndexChanged.connect(self._var)
        self.a0, self.a1, self.da = Num(-6, -40, 40, 1, 3), Num(16, -40, 40, 1, 3), Num(.5, .01, 10, .1, 3)
        for w in (self.a0, self.a1, self.da):
            w.setFixedWidth(76)
        self.res_f = Field("", lambda t: [] if not t.strip() else re_list(t),
                           _t("Vazio usa o Re das Condições. Para uma família, separa por espaços: 100k 200k 500k"))
        self.res_f.setPlaceholderText(_t("o das Condições, ou p. ex. 100k 200k 500k"))
        self.res_f.setMinimumWidth(230)
        self.retry = QCheckBox(_t("Repetir pontos falhados"))
        self.retry.setChecked(True)
        self.retry.setToolTip(_t("Volta a tentar cada ponto não convergido a partir do vizinho mais próximo, com passos de um quarto"))
        self.go = button(_t("Calcular polar"), self.run, True)
        self.stop = button(_t("Cancelar"), self.cancel)
        self.bar = QProgressBar()
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        self.msg = QLabel()
        self.msg.setObjectName("warn")
        self.msg.setWordWrap(True)
        self.msg.hide()

        self.plots, self.axis = [], []
        grid = QGridLayout()
        grid.setSpacing(8)
        for i in range(4):
            pl = Plot(legend=i == 0)
            cb = QComboBox()
            for a in AXES:
                cb.addItem(f"{a[3].split(' (')[0]}  vs  {a[2].split(' (')[0]}")
            cb.setCurrentIndex(i)
            cb.currentIndexChanged.connect(self.draw)
            cell = QVBoxLayout()
            cell.setSpacing(2)
            cell.addWidget(cb)
            cell.addWidget(pl, 1)
            grid.addLayout(cell, i // 2, i % 2)
            self.plots.append(pl)
            self.axis.append(cb)
        gw = QWidget()
        gw.setLayout(grid)
        grid.setContentsMargins(0, 0, 0, 0)

        self.t = QTableWidget(0, len(self.HEADS))
        self.t.setHorizontalHeaderLabels(self.HEADS)
        for j, tip in zip(self.DOWN, (_t("Força para baixo máxima: o CL mais negativo da polar, e o seu ângulo"),
                                      _t("Melhor relação entre força para baixo e resistência, e o seu ângulo"))):
            self.t.horizontalHeaderItem(j).setText(_t("Força para baixo\n") + self.HEADS[j])
            self.t.horizontalHeaderItem(j).setToolTip(tip)
        self.t.verticalHeader().hide()
        self.t.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.t.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.t.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.t.itemChanged.connect(self._item)
        self.t.itemDoubleClicked.connect(lambda *_: self.points())
        self.empty = muted(_t("Ainda não há polares. Define o intervalo em cima e carrega em Calcular polar."))
        bw = QWidget()
        bl = QVBoxLayout(bw)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(self.empty)
        bl.addWidget(self.t, 1)
        self.sel_btns = [button(_t("Ver pontos…"), self.points), button(_t("Mudar nome…"), self.rename),
                         button(_t("Usar este perfil"), self.use_airfoil, tip=_t("Repõe o perfil e as condições desta polar")),
                         button(_t("Exportar…"), self.export), button(_t("Apagar"), self.delete)]
        bl.addLayout(hrow(*self.sel_btns, 16, button(_t("Importar polar…"), self.import_)))
        self.t.itemSelectionChanged.connect(self._sel)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(gw)
        sp.addWidget(bw)
        sp.setSizes([560, 190])
        lay = QVBoxLayout(self)
        lay.addLayout(hrow(QLabel(_t("Varrer")), self.var, QLabel(_t("de")), self.a0, QLabel(_t("a")), self.a1, QLabel(_t("passo")), self.da,
                           12, QLabel("Re"), self.res_f, self.go, self.stop, self.retry))
        lay.addWidget(self.bar)
        lay.addWidget(self.msg)
        lay.addWidget(sp, 1)
        self._busy()
        self.refresh()

    def _var(self):
        cl = self.var.currentData() == "CL"
        for w, v in zip((self.a0, self.a1, self.da), (0, 1.2, .05) if cl else (-6, 16, .5)):
            w.setValue(v)

    def _busy(self):
        b = bool(self.tasks)
        self.stop.setEnabled(b)
        self.go.setEnabled(not b)
        self.bar.setVisible(b)

    def _note(self, t):
        self.msg.setText(t)
        self.msg.setVisible(bool(t))

    def _slot(self):
        used = {p["slot"] for p in self.polars} | {l["slot"] for l in self.live.values()}
        return next(i for i in range(10 ** 6) if i not in used)

    def run(self):
        c0 = self.win.conditions()
        if c0 is None or not self.win.design_ok or self.tasks:
            return
        res = self.res_f.value()
        if res is None:
            return self._note(_t("Não percebi a lista de Re. Exemplo: 100k 200k 500k"))
        if not c0.viscous:
            res = [c0.re]
        for w in (self.a0, self.a1, self.da):
            w.interpretText()
        a0, a1, da, var, retry = self.a0.value(), self.a1.value(), self.da.value(), self.var.currentData(), self.retry.isChecked()
        if a0 == a1:
            return self._note(_t("O início e o fim do intervalo são iguais."))
        self._note("")
        self.fails = []
        d = self.win.snapshot()
        ddict = d.to_dict()
        self.total = len(E.Engine.sweep_values(min(a0, a1), max(a0, a1), da)) * len(res or [1])
        self.bar.setRange(0, self.total)
        self.bar.setValue(0)
        for re_ in res or [c0.re]:
            c = E.Conditions(**{**E.asdict(c0), "re": re_})
            self._seq += 1
            key = self._seq
            inv = d.ops.count(INVERT)
            mods = len(d.ops) - inv
            name = d.source.name + (_t(" invertido") if inv % 2 else "") + (f" +{mods} mod." if mods else "")
            self.live[key] = dict(name=name, slot=self._slot(), visible=True, cols={}, n=0,
                                  head=dict(name=name, re=c.re if c.viscous else 0, mach=c.mach, ncrit=c.ncrit, type=c.type,
                                            xtr_top=c.xtr_top, xtr_bot=c.xtr_bot), design=ddict, cond=E.asdict(c), missing=[])
            self._start(key, d, c, a0, a1, da, var, retry)
        self._busy()

    def _start(self, key, d, c, a0, a1, da, var, retry):
        def work(job, prog):
            return self.win.engine.polar(d, c, a0, a1, da, var, retry, lambda pts, n: prog((pts, n)), job)

        def progress(x):
            pts, _ = x
            if key in self.live and pts:
                ks = sorted(pts)
                self.live[key]["cols"] = {n: [pts[k][n] for k in ks] for n in pts[ks[0]]}
                self.live[key]["n"] = len(pts)
                self.bar.setValue(sum(l["n"] for l in self.live.values()))
                self.draw()

        def finish(cols, missing):
            p = self.live.pop(key)
            p.pop("n")
            if cols and len(cols.get("alpha", [])):
                p["cols"] = {k: [float(x) for x in v] for k, v in cols.items()}
                p["missing"] = missing
                self.polars.append(p)
                self.win.dirty = True
                if missing:
                    un = "°" if var == "ALFA" else ""
                    self.fails.append(f"Re {fmt_re(c.re)}: " + ", ".join(f"{m:g}{un}" for m in missing[:12]) +
                                      (_t(" e mais {0}").format(len(missing) - 12) if len(missing) > 12 else ""))
            else:
                self.fails.append(_t("Re {0}: nenhum ponto convergiu").format(fmt_re(c.re)))
            self.tasks.remove(t)
            if not self.tasks and self.fails:
                self._note(_t("Pontos sem convergência, que ficaram fora da polar (habitual na perda). ") + ";  ".join(self.fails) + ".")
            self._busy()
            self.refresh()

        def done(r):
            finish(r[1], r[2])

        def fail(m):
            if m:
                self.fails.append(m)
            finish(self.live[key]["cols"], [])        # cancelada: guarda o que já foi calculado

        t = Task(work, done, fail, progress)
        self.tasks.append(t)

    def cancel(self):
        for t in self.tasks:
            t.cancel()

    # -- tabela ------------------------------------------------------------
    def refresh(self):
        self.t.blockSignals(True)
        self.t.setRowCount(len(self.polars))
        for i, p in enumerate(self.polars):
            s = E.polar_summary({k: np.asarray(v, float) for k, v in p["cols"].items()})
            pm = QPixmap(14, 14)
            pm.fill(self.plots[0].color(p["slot"]))
            it = QTableWidgetItem(QIcon(pm), p["name"])
            it.setToolTip(p["name"])
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Checked if p["visible"] else Qt.Unchecked)
            self.t.setItem(i, 0, it)
            F = lambda k, f: f.format(s[k]) if k in s else "–"
            re_ = p["head"].get("re", 0)
            at = lambda t, k: f"{t} ({s[k]:.2f}°)" if k in s else t
            typ = {2: "/√CL", 3: "/CL"}.get(p["head"].get("type"), "")
            clm = F("clmax", "{:.4f}")
            if s.get("clmax_edge"):
                clm = "≥ " + clm
            cln = F("clmin", "{:.4f}")
            if s.get("clmin_edge"):
                cln = "≤ " + cln
            vals = [fmt_re(re_) + typ if re_ else _t("invíscido"), f"{p['head'].get('ncrit', 9):g}",
                    at(clm, "a_clmax"), at(F("ldmax", "{:.1f}"), "a_ldmax"),
                    at(cln, "a_clmin"), at(F("ldmin", "{:.1f}"), "a_ldmin"), F("cdmin", "{:.5f}"), F("alpha0", "{:.2f}°"),
                    F("cla", "{:.4f}/°"), str(len(p["cols"]["alpha"])) + (_t(" (faltam {0})").format(len(p['missing'])) if p["missing"] else "")]
            for j, v in enumerate(vals, 1):
                c = QTableWidgetItem(v)
                c.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if j == 3 and s.get("clmax_edge"):
                    c.setToolTip(_t("O máximo está no fim do intervalo varrido: o CL máximo real pode ser maior"))
                if j == self.DOWN[0] and s.get("clmin_edge"):
                    c.setToolTip(_t("O mínimo está no fim do intervalo varrido: a força para baixo máxima real pode ser maior"))
                self.t.setItem(i, j, c)
        self.t.blockSignals(False)
        self.empty.setVisible(not self.polars)
        self.t.setVisible(bool(self.polars))
        self._sel()
        self.draw()

    def _item(self, it):
        if it.column() == 0:
            self.polars[it.row()]["visible"] = it.checkState() == Qt.Checked
            self.draw()

    def sel(self):
        return sorted({i.row() for i in self.t.selectedIndexes()})

    def _sel(self):
        n = len(self.sel())
        for b, need in zip(self.sel_btns, (n == 1, n == 1, n == 1, n > 0, n > 0)):
            b.setEnabled(need)
        self.sel_btns[2].setEnabled(n == 1 and bool(self.polars[self.sel()[0]].get("design")))

    def draw(self):
        ps = [p for p in self.polars + list(self.live.values()) if p["visible"]]
        for pl, cb in zip(self.plots, self.axis):
            xk, yk, xl, yl = AXES[cb.currentIndex()]
            pl.set_labels(xl, yl)
            ser = []
            for p in ps:
                x, y = polar_col(p, xk), polar_col(p, yk)
                if x is None or y is None or not np.any(np.isfinite(x) & np.isfinite(y)):
                    continue
                re_ = p["head"].get("re", 0)
                al = polar_col(p, "alpha")
                ser.append(dict(name=f"{p['name']}, " + (f"Re {fmt_re(re_)}" if re_ else _t("invíscido")) +
                                     (f", N {p['head']['ncrit']:g}" if p["head"].get("ncrit", 9) != 9 else ""),
                                x=x, y=y, slot=p["slot"] % 8, dash=p["slot"] // 8, symbol=4,
                                extra=None if "alpha" in (xk, yk) or len(al) != len(x) else [f"α = {a:g}°" for a in al]))
            pl.set_data(ser, empty="" if not ps else _t("Esta grandeza não existe nestas polares"))

    # -- ações ---------------------------------------------------------------
    def points(self):
        s = self.sel()
        if len(s) != 1:
            return
        p = self.polars[s[0]]
        names = dict(alpha="α (°)", cl="CL", cd="CD", cdp="CDp", cm="CM", cpmin=_t("Cp mín"), xcpmin=_t("x Cp mín"),
                     chinge=_t("C charneira"), xtr_top=_t("Transição sup."), xtr_bot=_t("Transição inf."))
        ks = [k for k in names if k in p["cols"]]
        rows = list(zip(*[p["cols"][k] for k in ks]))
        fm = ["{:.5f}" if k in ("cd", "cdp", "chinge") else "{:.3f}" if k == "alpha" else "{:.4f}" for k in ks]
        rows = [list(r) + [l] for r, l in zip(rows, polar_col(p, "ld"))]

        def dele(idx):
            for k in p["cols"]:
                p["cols"][k] = [v for i, v in enumerate(p["cols"][k]) if i not in idx]
            self.win.dirty = True

        TableDialog(self, f"{p['name']}, Re {fmt_re(p['head'].get('re', 0))}", [names[k] for k in ks] + ["CL/CD"], rows,
                    fm + ["{:.2f}"], dele).exec()
        if not p["cols"]["alpha"]:
            self.polars.remove(p)
        self.refresh()

    def rename(self):
        p = self.polars[self.sel()[0]]
        n, ok = QInputDialog.getText(self, _t("Mudar nome"), _t("Nome da polar"), text=p["name"])
        if ok and n.strip():
            p["name"] = n.strip()
            self.win.dirty = True
            self.refresh()

    def use_airfoil(self):
        p = self.polars[self.sel()[0]]
        self.win.set_design(E.Design.from_dict(p["design"]), E.Conditions(**p["cond"]))

    def delete(self):
        for i in reversed(self.sel()):
            del self.polars[i]
        self.win.dirty = True
        self.refresh()

    def export(self):
        s = [self.polars[i] for i in self.sel()]
        if len(s) == 1:
            safe = re.sub(r'[\\/:*?"<>|]', "_", f"{s[0]['name']} Re{fmt_re(s[0]['head'].get('re', 0))}")
            path, flt = QFileDialog.getSaveFileName(self, _t("Exportar polar"), safe, _t("Polar XFOIL (*.pol *.txt);;CSV (*.csv)"))
            files = [(s[0], path)] if path else []
        else:
            fold = QFileDialog.getExistingDirectory(self, _t("Pasta para as polares"))
            files = []
            for k, p in enumerate(s if fold else []):
                safe = re.sub(r'[\\/:*?"<>|]', "_", f"{p['name']} Re{fmt_re(p['head'].get('re', 0))} N{p['head'].get('ncrit', 9):g}")
                path = os.path.join(fold, safe + ".pol")
                files.append((p, path if not os.path.exists(path) else os.path.join(fold, f"{safe} ({k + 1}).pol")))
        for p, path in files:
            if path.lower().endswith(".csv"):
                ks = list(p["cols"])
                txt = ",".join(ks) + "\n" + "\n".join(",".join(f"{v:g}" for v in r) for r in zip(*p["cols"].values())) + "\n"
            else:
                txt = polar_text(p)
            with open(path, "w", encoding="ascii", errors="replace") as f:
                f.write(txt)
        if files:
            self.win.status(_t("{0} polar(es) exportada(s).").format(len(files)))

    def import_(self):
        ps, _ = QFileDialog.getOpenFileNames(self, _t("Importar polares"), "", _t("Polares (*.pol *.txt *.dat *.plr);;Todos (*)"))
        for path in ps:
            try:
                self.add_file(path)
            except (ValueError, OSError) as ex:
                self.win.warn(f"{os.path.basename(path)}: {ex}")
        self.refresh()

    def add_file(self, path):
        with open(path, encoding="latin-1") as f:
            txt = f.read()
        base = os.path.splitext(os.path.basename(path))[0]
        try:
            h, cols = E.parse_polar(txt)
            if not len(cols.get("alpha", [])):
                raise ValueError(_t("A polar não tem pontos."))
            self.polars.append(dict(name=h.get("name") or base, slot=self._slot(), visible=True, head=h, missing=[],
                                    cols={k: [float(x) for x in v] for k, v in cols.items()}))
        except ValueError:
            # Referência no formato do PPLOT: blocos CD-CL, α-CL, α-CM, Xtr-CL separados por 999
            blocks, cur = [], []
            for l in txt.splitlines():
                v = E._floats(l)
                if v and len(v) >= 2:
                    if v[0] == 999.0:
                        blocks.append(np.array(cur).reshape(-1, 2))
                        cur = []
                    else:
                        cur.append(v[:2])
            if len(blocks) < 2 or len(blocks[1]) < 2:
                raise ValueError(_t("Não é uma polar do XFOIL nem um ficheiro de referência do PPLOT."))
            a = blocks[1][np.argsort(blocks[1][:, 0])]
            cols = dict(alpha=a[:, 0].tolist(), cl=a[:, 1].tolist())
            if len(blocks[0]) > 1:
                b = blocks[0][np.argsort(blocks[0][:, 1])]
                # CD medido em função de CL: interpola para os mesmos pontos, sem extrapolar
                cols["cd"] = np.interp(a[:, 1], b[:, 1], b[:, 0], left=np.nan, right=np.nan).tolist()
            if len(blocks) > 2 and len(blocks[2]) > 1:
                b = blocks[2][np.argsort(blocks[2][:, 0])]
                cols["cm"] = np.interp(a[:, 0], b[:, 0], b[:, 1], left=np.nan, right=np.nan).tolist()
            self.polars.append(dict(name=_t("{0} (referência)").format(base), slot=self._slot(), visible=True, head={}, missing=[], cols=cols))
        self.win.dirty = True


# ==========================================================================
# Projeto inverso
# ==========================================================================

class InversePage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        self.q0 = self.q = self.x = self.preview = None
        self.undo_, self._drag, self.task = [], None, None
        self.alpha = Num(4, -20, 20, .5, 2, _t("Ângulo a que a velocidade é especificada"), " °")
        self.sm = QSlider(Qt.Horizontal, minimum=2, maximum=50, value=12)
        self.sm.setFixedWidth(130)
        self.sm_lb = muted(_t("Zona 12 %"))
        self.sm.valueChanged.connect(lambda v: self.sm_lb.setText(_t("Zona {0} %").format(v)))
        self.filt = Num(0, 0, 20, 1, 0, _t("Quantas vezes aplicar o filtro de Hanning (FILT) antes de gerar"))
        self.symm = QCheckBox(_t("Forçar simetria"))
        self.symm.setToolTip(_t("Comando SYMM: anula a flecha das alterações"))
        self.plot = Plot("x/c", "|q|/V", _t("Velocidade na superfície: arrasta as curvas para a forma desejada"))
        self.plot.getViewBox().editor = self._on_drag
        self.plot.setCursor(Qt.CrossCursor)
        self.shape = Plot("x/c", "y/c", _t("Perfil resultante"), aspect=True)
        self.info = muted()
        self.apply_b = button(_t("Aplicar ao perfil"), self.apply)
        sp = QSplitter(Qt.Vertical)
        sp.addWidget(self.plot)
        sp.addWidget(self.shape)
        sp.setSizes([460, 260])
        lay = QVBoxLayout(self)
        lay.addWidget(muted(_t("Desenhas a velocidade que queres sobre o perfil e o XFOIL (rotina MDES) encontra a geometria que a produz. O "
                               "cálculo é invíscido e incompressível. O XFOIL ajusta ligeiramente a tua curva para o perfil poder fechar.")))
        lay.addLayout(hrow(QLabel("α"), self.alpha, button(_t("Ler velocidade atual"), self.load), 12, self.sm, self.sm_lb,
                           button(_t("Desfazer"), self.undo), button(_t("Repor"), self.reset), 12, QLabel(_t("Suavizar")), self.filt, self.symm,
                           button(_t("Gerar perfil"), self.generate, True), self.apply_b))
        lay.addWidget(self.info)
        lay.addWidget(sp, 1)
        self.alpha.valueChanged.connect(self.load)
        self.stale = True

    def shown(self):
        if self.stale:
            self.load()

    def invalidate(self):
        self.stale = True
        if self.win.tabs.currentWidget() is self:
            self.load()

    def load(self, *_):
        if not self.win.design_ok or not self.win.geo:
            return
        self.stale = False
        d, a, xy = self.win.snapshot(), self.alpha.value(), self.win.geo["xy"]
        if self.task:
            self.task.cancel()

        def done(q):
            if self.task is not t:
                return
            self.task = None
            self.q0, self.q, self.undo_, self.preview = q, q.copy(), [], None
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            self.x = np.interp(1 - q[:, 0], s / s[-1], xy[:, 0])
            self.draw()
            self.info.setText("")

        t = self.task = Task(lambda job, _: self.win.engine.qspec(d, a, job), done, self._fail)

    def _fail(self, m):
        if m:
            self.info.setText(m)

    def draw(self):
        sg = np.sign(self.q0[:, 1])
        sg[0], sg[-1] = sg[1], sg[-2]          # no bordo de fuga a velocidade pode ser zero
        up, lo = sg >= 0, sg < 0
        x, q = self.x, np.abs(self.q[:, 1])
        ser = [dict(name="Original", x=x, y=np.abs(self.q0[:, 1]), slot="muted", dash=1, width=1.2, hover=False),
               dict(name=_t("Extradorso pretendido"), x=x[up], y=q[up], slot=0), dict(name=_t("Intradorso pretendido"), x=x[lo], y=q[lo], slot=1)]
        if self.preview:
            p = self.preview["q"]
            ser.append(dict(name=_t("Obtido pelo XFOIL"), x=self.preview["x"], y=np.abs(p[:, 1]), slot=2, width=1.5))
        self.plot.set_data(ser, keep_view=self._drag is not None)
        g = self.win.geo["xy"]
        sh = [dict(name=_t("Atual"), x=g[:, 0], y=g[:, 1], slot="muted", dash=1, width=1.2)]
        if self.preview:
            n = self.preview["geo"]["xy"]
            sh.append(dict(name=_t("Novo"), x=n[:, 0], y=n[:, 1], slot=2, fill=True))
        self.shape.set_data(sh)
        self.apply_b.setEnabled(bool(self.preview))

    def _on_drag(self, stage, x0, y0, x, y):
        if self.q is None:
            return
        qa = np.abs(self.q[:, 1])
        if stage == "start":
            d = np.hypot(self.x - x0, (qa - y0) / 2)
            i = int(np.argmin(d))
            if d[i] > .08:
                self._drag = None
                return
            self.undo_.append(self.q.copy())
            s = self.q[:, 0]
            u = np.clip(np.abs(s - s[i]) / (self.sm.value() / 100 / 2), 0, 1)
            w = np.cos(u * np.pi / 2) ** 2 * (np.sign(self.q[:, 1]) == np.sign(self.q[i, 1]))
            self._drag = (w * np.sign(self.q[i, 1]), self.q.copy())
            self.preview = None
        if self._drag is None:
            return
        w, base = self._drag
        self.q = base.copy()
        new = base[:, 1] + w * (y - y0)
        # a velocidade não pode mudar de sinal, senão desloca-se o ponto de estagnação
        self.q[:, 1] = np.where(np.sign(new) == np.sign(base[:, 1]), new, base[:, 1] * 1e-3)
        self.draw()
        if stage == "end":
            self._drag = None

    def undo(self):
        if self.undo_:
            self.q, self.preview = self.undo_.pop(), None
            self.draw()

    def reset(self):
        if self.q0 is not None:
            self.q, self.undo_, self.preview = self.q0.copy(), [], None
            self.draw()

    def _op(self):
        return dict(type="inverse", alpha=self.alpha.value(), q=self.q.tolist(), filt=int(self.filt.value()), symm=self.symm.isChecked())

    def generate(self):
        if self.q is None:
            return
        d = self.win.snapshot()
        op = self._op()
        d.ops = d.ops + [op]
        self.info.setText(_t("A calcular…"))

        def work(job, _):
            geo = self.win.engine.geometry(d, job)
            return geo, self.win.engine.qspec(d, op["alpha"], job)

        def done(r):
            geo, q = r
            xy = geo["xy"]
            s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
            self.preview = dict(geo=geo, q=q, x=np.interp(1 - q[:, 0], s / s[-1], xy[:, 0]), op=op)
            p = geo["params"]
            self.info.setText(_t("Novo perfil: espessura {0:.2f} % em {1:.2f}, flecha {2:.2f} % em {3:.2f}. Ainda não foi aplicado.").format(p['thickness']*100, p['x_thickness'], p['camber']*100, p['x_camber']))
            self.draw()

        Task(work, done, self._fail)

    def apply(self):
        if self.preview:
            self.win.push_op(self.preview["op"])
            self.win.status(_t("Perfil do projeto inverso aplicado. Ctrl+Z desfaz."))


# ==========================================================================
# Consola
# ==========================================================================

ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[()][A-Z0-9]|\x1b[=>78]")


class ConsoleEntry(QLineEdit):
    def __init__(self):
        super().__init__()
        self.hist, self.pos = [], 0

    def keyPressEvent(self, ev):
        if ev.key() in (Qt.Key_Up, Qt.Key_Down) and self.hist:
            self.pos = max(0, min(len(self.hist), self.pos + (-1 if ev.key() == Qt.Key_Up else 1)))
            self.setText(self.hist[self.pos] if self.pos < len(self.hist) else "")
        else:
            super().keyPressEvent(ev)


class ConsolePage(QWidget):
    text = Signal(str)
    ended = Signal(object)

    def __init__(self, win):
        super().__init__()
        self.win, self.pty = win, None
        self.out = QPlainTextEdit(readOnly=True)
        self.out.setObjectName("mono")
        self.out.setMaximumBlockCount(8000)
        self.inp = ConsoleEntry()
        self.inp.setObjectName("mono")
        self.inp.setPlaceholderText(_t("Comando XFOIL. Enter vazio volta ao menu anterior, ? mostra o menu."))
        self.inp.returnPressed.connect(self.enter)
        self.dir_lb = muted()
        self.text.connect(self._append)
        self.ended.connect(self._ended)
        side = QWidget()
        side.setFixedWidth(270)
        s = QVBoxLayout(side)
        s.setContentsMargins(12, 0, 0, 0)
        h = QLabel(_t("Ligação ao resto da aplicação"))
        h.setObjectName("h")
        s.addWidget(h)
        s.addWidget(button(_t("Enviar o perfil atual"), self.send_airfoil, tip=_t("Carrega na consola o perfil que estás a editar")))
        s.addWidget(button(_t("Trazer o perfil da consola"), self.fetch_airfoil, tip=_t("Grava o perfil da consola (SAVE) e usa-o na aplicação")))
        s.addWidget(button(_t("Reiniciar o XFOIL"), self.restart))
        s.addWidget(button(_t("Abrir pasta de trabalho"), self.open_dir))
        s.addSpacing(12)
        h = QLabel(_t("Projeto inverso misto (QDES)"))
        h.setObjectName("h")
        s.addWidget(h)
        s.addWidget(muted(_t("Altera só uma parte do perfil. Usa a janela gráfica original do XFOIL:\n"
                             "\n"
                             "1. Enviar o perfil atual\n"
                             "2. OPER, depois ALFA 4 e Enter vazio\n"
                             "3. QDES\n"
                             "4. MARK e dois cliques na janela gráfica\n"
                             "5. MODI: marca pontos, termina com Done\n"
                             "6. EXEC 3\n"
                             "7. Enter vazio\n"
                             "8. Trazer o perfil da consola")))
        s.addStretch()
        l = QVBoxLayout()
        l.addWidget(self.out, 1)
        l.addLayout(hrow(self.inp, button(_t("Enviar"), self.enter), stretch=False))
        l.addWidget(self.dir_lb)
        lay = QHBoxLayout(self)
        lay.addLayout(l, 1)
        lay.addWidget(side)

    def shown(self):
        if not self.pty:
            self.restart()
        self.inp.setFocus()

    def workdir(self):
        d = os.path.join(os.path.expanduser("~"), "Documents", "XFOIL Studio")
        os.makedirs(d, exist_ok=True)
        return d

    def restart(self):
        self.close_pty()
        self.out.clear()
        try:
            from winpty import PtyProcess
            wd = self.workdir()
            self.dir_lb.setText(_t("Ficheiros gravados nesta consola: {0}").format(wd))
            pty = self.pty = PtyProcess.spawn([self.win.engine.exe], cwd=wd, dimensions=(50, 130))
        except Exception as ex:
            self.pty = None
            return self._append(_t("Não consegui abrir a consola: {0}\n").format(ex))

        def reader():
            try:
                while True:
                    s = pty.read(4096)
                    if s:
                        self.text.emit(s)
            except (EOFError, OSError):
                pass
            self.ended.emit(pty)

        threading.Thread(target=reader, daemon=True).start()

    def _ended(self, pty):
        if pty is self.pty:
            self.pty = None
            self._append(_t("\n[O XFOIL terminou. Usa «Reiniciar o XFOIL» para começar outra sessão.]\n"))

    def _append(self, s):
        s = re.sub(r"\x1b\[\d*C", " ", s)
        s = ANSI.sub("", s).replace("\r\n", "\n").replace("\r", "")
        c = self.out.textCursor()
        c.movePosition(QTextCursor.End)
        while "\b" in s:
            i = s.index("\b")
            c.insertText(s[:i])
            c.deletePreviousChar()
            s = s[i + 1:]
        c.insertText(s)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def send(self, *lines):
        if self.pty:
            for l in lines:
                self.pty.write(l + "\r\n")

    def enter(self):
        t = self.inp.text()
        if not self.pty:
            self.restart()
        if t.strip():
            self.inp.hist.append(t)
        self.inp.pos = len(self.inp.hist)
        self.inp.clear()
        self.send(t)

    def send_airfoil(self):
        if not self.win.geo:
            return
        if not self.pty:
            self.restart()
        E.write_coords(os.path.join(self.workdir(), "_studio.dat"), self.win.geo["xy"], "airfoil")
        self.send("", "", "", "LOAD _studio.dat", f"NAME {E._clean_name(self.win.design.source.name)}")

    def fetch_airfoil(self):
        if not self.pty:
            return self.win.warn(_t("A consola não está a correr."))
        p = os.path.join(self.workdir(), "_console.dat")
        if os.path.exists(p):
            os.remove(p)
        self.send("", "", "", "SAVE _console.dat")

        def check(n=0):
            if os.path.exists(p) and os.path.getsize(p) > 100:
                try:
                    name, xy = E.read_airfoil(p)
                except ValueError:
                    pass
                else:
                    self.win.set_source(E.Source("file", "", name, xy.tolist()))
                    return self.win.status(_t("Perfil «{0}» trazido da consola.").format(name))
            if n < 20:
                QTimer.singleShot(150, lambda: check(n + 1))
            else:
                self.win.warn(_t("A consola não tem um perfil para gravar, ou está à espera de outra resposta."))

        QTimer.singleShot(300, check)

    def open_dir(self):
        os.startfile(self.workdir())

    def close_pty(self):
        p, self.pty = self.pty, None
        if p:
            try:
                p.close(force=True)
            except Exception:
                pass
