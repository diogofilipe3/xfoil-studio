# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Janela principal."""
import copy
import json
import os
import sys

import pyqtgraph as pg
from PySide6.QtCore import QLocale, QPoint, QSettings, Qt, QThreadPool, QTimer, Signal
from PySide6.QtGui import QAction, QColor, QIcon, QKeySequence, QPalette, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QMainWindow, QMessageBox, QScrollArea, QTabWidget, QVBoxLayout, QWidget)

from . import engine as E
from .dialogs import GUIDE, LibraryDialog, ReynoldsDialog, TextDialog, default_library
from .pages import ConsolePage, GeometryPage, InversePage, PointPage, PolarPage, button, hrow, muted
from .plots import THEMES, Plot
from .widgets import Field, Num, Section, Task, fmt_re, positive

APP = "XFOIL Studio"
VERSION = "1.2"


def res_path(*p):
    base = getattr(sys, "_MEIPASS", None) or os.path.join(os.path.dirname(__file__), "..")
    return os.path.abspath(os.path.join(base, *p))


def qss(t):
    return f"""
* {{ font-family: 'Segoe UI'; font-size: 9.5pt; color: {t['ink']}; }}
QMainWindow, QDialog, QMenuBar, QStatusBar {{ background: {t['panel']}; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: {t['panel']}; border: none; }}
QWidget#side {{ background: {t['panel']}; }}
QTabWidget::pane {{ border: none; }}
QTabBar {{ qproperty-drawBase: 0; }}
QTabBar::tab {{ background: transparent; padding: 9px 16px; border: none; border-bottom: 3px solid transparent; color: {t['muted']}; }}
QTabBar::tab:selected {{ color: {t['ink']}; font-weight: 600; border-bottom-color: {t['accent']}; }}
QTabBar::tab:hover:!selected {{ color: {t['ink']}; background: {t['hover']}; }}
QTabBar::tab:focus {{ background: {t['hover']}; }}
QLineEdit, QPlainTextEdit, QTextBrowser, QListWidget, QTableWidget {{
  background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; selection-background-color: {t['accent']};
  selection-color: {t['on_accent']}; }}
QLineEdit {{ padding: 3px 6px; min-height: 20px; }}
QDoubleSpinBox QLineEdit {{ border: none; padding: 0; min-height: 0; background: transparent; }}
QLineEdit:focus, QListWidget:focus, QTableWidget:focus, QPlainTextEdit:focus {{ border: 1px solid {t['accent']}; }}
QLineEdit[bad="true"] {{ border: 2px solid {t['bad']}; }}
QPushButton {{ background: {t['field']}; border: 1px solid {t['border']}; border-radius: 3px; padding: 5px 11px; min-height: 18px; }}
QPushButton:hover {{ background: {t['hover']}; }}
QPushButton:pressed, QPushButton:checked {{ background: {t['grid']}; border-color: {t['ink']}; }}
QPushButton:focus {{ border: 1px solid {t['accent']}; }}
QPushButton:disabled {{ color: {t['muted']}; background: {t['panel']}; border-color: {t['grid']}; }}
QPushButton#primary {{ background: {t['accent']}; color: {t['on_accent']}; border: 1px solid {t['accent']}; font-weight: 600; }}
QPushButton#primary:hover {{ border-color: {t['ink']}; }}
QPushButton#primary:focus {{ border: 2px solid {t['ink']}; }}
QPushButton#primary:disabled {{ background: {t['grid']}; color: {t['muted']}; border-color: {t['grid']}; }}
QToolButton#section {{ border: none; font-weight: 600; padding: 5px 0; background: transparent; }}
QToolButton#section:hover, QToolButton#section:focus {{ color: {t['accent']}; }}
QLabel#h {{ font-weight: 600; }}
QLabel#muted {{ color: {t['muted']}; }}
QLabel#value {{ font-size: 13pt; font-weight: 600; }}
QLabel#name {{ font-size: 14pt; font-weight: 600; }}
QLabel#warn {{ background: {t['warn_bg']}; color: {t['warn']}; padding: 6px 10px; border-radius: 3px; }}
QLabel {{ background: transparent; }}
QHeaderView::section {{ background: {t['panel']}; color: {t['muted']}; border: none; border-bottom: 1px solid {t['border']}; padding: 4px 6px; }}
QTableWidget {{ gridline-color: {t['grid']}; }}
QPlainTextEdit#mono, QLineEdit#mono {{ font-family: Consolas; font-size: 10pt; }}
QMenu {{ background: {t['field']}; border: 1px solid {t['border']}; }}
QMenu::item {{ padding: 5px 26px; }}
QMenu::item:selected, QMenuBar::item:selected {{ background: {t['hover']}; }}
QMenu::item:disabled {{ color: {t['muted']}; }}
QToolTip {{ background: {t['field']}; color: {t['ink']}; border: 1px solid {t['border']}; padding: 4px; }}
QProgressBar {{ background: {t['grid']}; border: none; border-radius: 3px; }}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 3px; }}
QSplitter::handle {{ background: {t['grid']}; }}
"""


def palette(t):
    """Cores dos controlos nativos (caixas, setas, barras de deslocamento)."""
    p, R, c = QPalette(), QPalette.ColorRole, {k: QColor(v) for k, v in t.items() if isinstance(v, str)}
    for role, k in ((R.Window, "panel"), (R.WindowText, "ink"), (R.Base, "field"), (R.AlternateBase, "panel"), (R.Text, "ink"),
                    (R.Button, "field"), (R.ButtonText, "ink"), (R.BrightText, "bad"), (R.Highlight, "accent"),
                    (R.HighlightedText, "on_accent"), (R.Link, "accent"), (R.Accent, "accent"), (R.ToolTipBase, "field"),
                    (R.ToolTipText, "ink"), (R.PlaceholderText, "muted"), (R.Light, "field"), (R.Midlight, "hover"),
                    (R.Mid, "border"), (R.Dark, "border"), (R.Shadow, "border")):
        p.setColor(role, c[k])
    for role in (R.WindowText, R.Text, R.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, role, c["muted"])
    return p


class Main(QMainWindow):
    ran = Signal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP)
        self.resize(1360, 860)
        self.st = QSettings("XFOIL Studio", "XFOIL Studio")
        exe = self.st.value("exe", "")
        self.engine = E.Engine(exe if exe and os.path.exists(exe) else None)
        self.engine.on_run = self.ran.emit
        self.logs = []
        self.ran.connect(self._log)
        self.library = self.st.value("library", "") or default_library()
        self.design, self.geo, self.geo0, self.design_ok = E.Design(), None, None, False
        self.undo_s, self.redo_s, self.path, self.dirty, self.gtask = [], [], None, False, None

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self._side()
        self.p_geo, self.p_pt, self.p_pol = GeometryPage(self), PointPage(self), PolarPage(self)
        self.p_inv, self.p_con = InversePage(self), ConsolePage(self)
        for w, n in ((self.p_pt, "Ponto"), (self.p_pol, "Polares"), (self.p_geo, "Geometria"),
                     (self.p_inv, "Projeto inverso"), (self.p_con, "Consola XFOIL")):
            self.tabs.addTab(w, n)
            w.layout().setContentsMargins(14, 12, 14, 10)
        self.tabs.currentChanged.connect(self._tab)
        root = QWidget()
        lay = QHBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.side)
        lay.addWidget(self.tabs, 1)
        self.setCentralWidget(root)
        self._menus()
        self.cond_timer = QTimer(singleShot=True, interval=250)
        self.cond_timer.timeout.connect(lambda: self.p_pt.invalidate())
        self.pan_timer = QTimer(singleShot=True, interval=350)
        self.pan_timer.timeout.connect(self._paneling)
        self.set_theme(self.st.value("theme", "") or
                       ("dark" if QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark else "light"), False)
        self.statusBar().showMessage("Pronto")
        self.compute()

    # -- painel lateral ----------------------------------------------------
    def _side(self):
        body = QWidget()
        l = QVBoxLayout(body)
        l.setContentsMargins(14, 12, 12, 12)
        l.setSpacing(8)
        self.name_lb = QLabel()
        self.name_lb.setObjectName("name")
        self.name_lb.setWordWrap(True)
        self.geo_lb = muted()
        self.naca = QLineEdit("4412")
        self.naca.setPlaceholderText("4 ou 5 dígitos")
        self.naca.returnPressed.connect(self.use_naca)
        l.addWidget(self.name_lb)
        l.addWidget(self.geo_lb)
        l.addLayout(hrow(QLabel("NACA"), self.naca, button("Gerar", self.use_naca), stretch=False))
        l.addLayout(hrow(button("Biblioteca…", self.open_library), button("Abrir ficheiro…", self.open_airfoil)))

        c = Section("Condições")
        self.visc = QCheckBox("Escoamento viscoso")
        self.visc.setChecked(True)
        self.visc.setToolTip("Desligado: só escoamento potencial, sem resistência nem camada limite")
        c.form.addRow(self.visc)
        self.re_f = c.row("Reynolds", Field("1e6", positive), "Aceita 1e6, 500k ou 200 000. Referido a uma corda unitária.")
        self.mach = c.row("Mach", Num(0, 0, .99, .05, 4), "Correção de Kármán-Tsien. Só fiável em regime subsónico.")
        c.form.addRow(button("Calcular Re…", self.re_calc))
        self.ncrit = c.row("Ncrit", Num(9, .01, 30, .5, 2), "Expoente do método eⁿ: quanto maior, mais limpo o escoamento e mais tarde a transição")
        self.env = QComboBox()
        for n, v in (("Ambiente típico…", None), ("Planador (13)", 13), ("Motoplanador (12)", 12), ("Túnel de vento limpo (11)", 11),
                     ("Túnel de vento médio (9)", 9), ("Túnel de vento turbulento (6)", 6)):
            self.env.addItem(n, v)
        self.env.activated.connect(lambda *_: self.env.currentData() and self.ncrit.setValue(self.env.currentData()))
        c.form.addRow("", self.env)
        self.xt = c.row("Transição sup.", Num(1, -1, 1, .05, 4), "x/c da transição forçada no extradorso. 1 = transição livre. Negativo = s/c.")
        self.xb = c.row("Transição inf.", Num(1, -1, 1, .05, 4), "x/c da transição forçada no intradorso. 1 = transição livre. Negativo = s/c.")
        l.addWidget(c)

        a = Section("Opções de cálculo", False)
        self.typ = QComboBox()
        self.typ.addItems(["1: Re e Mach fixos", "2: Re·√CL e Mach·√CL fixos", "3: Re·CL fixo"])
        a.row("Tipo", self.typ, "Tipo 1: velocidade e corda fixas. Tipo 2: voo nivelado, sustentação fixa. Tipo 3: corda variável.")
        self.iter = a.row("Iterações", Num(100, 1, 1000, 10, 0), "Limite de iterações de Newton por ponto (ITER)")
        self.vacc = a.row("Aceleração", Num(.01, 0, 1, .005, 4), "VACCEL. Com Re abaixo de 100 000 experimenta 0. Não altera a solução convergida.")
        self.damp = QCheckBox("Amplificação modificada (DAMP)")
        self.damp.setToolTip("Variante da equação de amplificação incluída no XFOIL 6.99. Altera os resultados.")
        a.form.addRow(self.damp)
        self.xcm = a.row("CM em x", Num(.25, -10, 10, .05, 4), "Ponto de referência do momento (XYCM)")
        self.ycm = a.row("CM em y", Num(0, -10, 10, .05, 4), "Ponto de referência do momento (XYCM)")
        l.addWidget(a)

        p = Section("Painéis", False)
        self.pn = p.row("Número de nós", Num(160, 20, E.MAX_PANELS, 20, 0), f"Máximo {E.MAX_PANELS}. Mais painéis resolvem melhor bolhas de separação.")
        self.pb = p.row("Concentração", Num(1, 0, 3, .1, 3), "Concentração de painéis onde há curvatura (P)")
        self.pt = p.row("Razão BF/BA", Num(.15, .01, 10, .05, 3), "Densidade no bordo de fuga face ao bordo de ataque (T)")
        self.pr = p.row("Razão refinada", Num(.2, .01, 10, .05, 3), "Densidade na zona refinada face ao bordo de ataque (R)")
        self.pxt = [Num(1, 0, 1, .05, 3), Num(1, 0, 1, .05, 3)]
        self.pxb = [Num(1, 0, 1, .05, 3), Num(1, 0, 1, .05, 3)]
        for lb, pair in (("Refinar sup.", self.pxt), ("Refinar inf.", self.pxb)):
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(0, 0, 0, 0)
            for q in pair:
                q.setMinimumWidth(56)
                h.addWidget(q)
            p.row(lb, w, "Intervalo x/c com painéis mais finos, por exemplo 0.4 a 0.6 sobre uma bolha")
        self.pcop = QCheckBox("Usar os pontos do ficheiro")
        self.pcop.setToolTip("Não redistribui os painéis (PCOP em vez de PANE)")
        p.form.addRow(self.pcop)
        l.addWidget(p)
        l.addStretch()

        self.visc.toggled.connect(self._visc)
        for w in (self.mach, self.ncrit, self.xt, self.xb, self.iter, self.vacc, self.xcm, self.ycm):
            w.valueChanged.connect(self._cond)
        self.re_f.editingFinished.connect(self._cond)
        self.visc.toggled.connect(self._cond)
        self.damp.toggled.connect(self._cond)
        self.typ.currentIndexChanged.connect(self._cond)
        for w in (self.pn, self.pb, self.pt, self.pr, *self.pxt, *self.pxb):
            w.valueChanged.connect(lambda *_: self.pan_timer.start())
        self.pcop.toggled.connect(lambda *_: self.pan_timer.start())

        sc = QScrollArea()
        sc.setWidget(body)
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sc.setFixedWidth(312)
        sc.setFrameShape(QFrame.NoFrame)
        self.side = sc

    def _visc(self, on):
        for w in (self.re_f, self.ncrit, self.env, self.xt, self.xb, self.iter, self.vacc, self.damp):
            w.setEnabled(on)

    def _cond(self, *_):
        if self.isVisible():
            self.dirty = True
            self.cond_timer.start()

    def _paneling(self):
        self.design.paneling = self._read_paneling()
        self.dirty = True
        self.compute()

    def _read_paneling(self):
        return E.Paneling(int(self.pn.value()), self.pb.value(), self.pt.value(), self.pr.value(),
                          tuple(w.value() for w in self.pxt), tuple(w.value() for w in self.pxb), self.pcop.isChecked())

    def conditions(self):
        re_ = self.re_f.value()
        if re_ is None and self.visc.isChecked():
            self.warn("Não percebi o número de Reynolds. Exemplos válidos: 1e6, 500k, 200000.")
            self.re_f.setFocus()
            return None
        return E.Conditions(self.visc.isChecked(), re_ or 1e6, self.mach.value(), self.typ.currentIndex() + 1, self.ncrit.value(),
                            self.xt.value(), self.xb.value(), int(self.iter.value()), self.vacc.value(), self.damp.isChecked(),
                            self.xcm.value(), self.ycm.value())

    def set_conditions(self, c):
        ws = (self.visc, self.re_f, self.mach, self.typ, self.ncrit, self.xt, self.xb, self.iter, self.vacc, self.damp, self.xcm, self.ycm)
        for w in ws:
            w.blockSignals(True)
        self.visc.setChecked(c.viscous)
        self.re_f.setText(f"{c.re:g}" if c.re < 1e4 or c.re >= 1e7 else fmt_re(c.re) if positive(fmt_re(c.re)) == c.re else repr(c.re))
        self.typ.setCurrentIndex(c.type - 1)
        for w, v in ((self.mach, c.mach), (self.ncrit, c.ncrit), (self.xt, c.xtr_top), (self.xb, c.xtr_bot), (self.iter, c.iter),
                     (self.vacc, c.vaccel), (self.xcm, c.xcm), (self.ycm, c.ycm)):
            w.setValue(v)
        self.damp.setChecked(c.damp)
        for w in ws:
            w.blockSignals(False)
        self._visc(c.viscous)
        self.cond_timer.start()

    # -- menus -----------------------------------------------------------------
    def _menus(self):
        def act(m, text, fn, key=None):
            a = QAction(text, self)
            a.triggered.connect(lambda *_: fn())
            if key:
                a.setShortcut(QKeySequence(key))
            m.addAction(a)
            return a
        f = self.menuBar().addMenu("&Ficheiro")
        act(f, "Novo projeto", self.new, "Ctrl+N")
        act(f, "Abrir projeto…", self.open_project, "Ctrl+O")
        act(f, "Guardar projeto", self.save, "Ctrl+S")
        act(f, "Guardar projeto como…", lambda: self.save(True), "Ctrl+Shift+S")
        f.addSeparator()
        act(f, "Abrir perfil (.dat)…", self.open_airfoil, "Ctrl+I")
        act(f, "Biblioteca de perfis…", self.open_library, "Ctrl+L")
        ex = f.addMenu("Exportar perfil")
        for t, k in (("Com nome (SAVE)…", "SAVE"), ("Só coordenadas (PSAV)…", "PSAV"), ("ISES (ISAV)…", "ISAV")):
            act(ex, t, lambda k=k: self.export_airfoil(k))
        act(f, "Guardar gráficos do separador…", self.save_image, "Ctrl+G")
        f.addSeparator()
        act(f, "Sair", self.close, "Ctrl+Q")
        e = self.menuBar().addMenu("&Editar")
        self.a_undo = act(e, "Desfazer alteração ao perfil", self.undo, "Ctrl+Z")
        self.a_redo = act(e, "Refazer", self.redo, "Ctrl+Y")
        act(e, "Mudar nome do perfil…", self.rename)
        v = self.menuBar().addMenu("&Ver")
        act(v, "Tema claro ou escuro", lambda: self.set_theme("light" if self.theme == "dark" else "dark"), "Ctrl+T")
        act(v, "Comandos enviados ao XFOIL…", self.show_log, "Ctrl+K")
        t = self.menuBar().addMenu("Ferra&mentas")
        act(t, "Calcular Reynolds e Mach…", self.re_calc, "Ctrl+R")
        act(t, "Usar outro xfoil.exe…", self.pick_exe)
        act(t, "Usar o xfoil.exe incluído", self.own_exe)
        h = self.menuBar().addMenu("A&juda")
        act(h, "Guia rápido", lambda: self._show(TextDialog(self, "Guia rápido", html=GUIDE)), "F1")
        act(h, "Manual do XFOIL (inglês)", lambda: self._show(TextDialog(self, "Manual do XFOIL", path=res_path("docs", "xfoil_doc.txt"))))
        act(h, "Exemplos de sessões XFOIL", lambda: self._show(TextDialog(self, "Exemplos de sessões", path=res_path("docs", "sessions.txt"))))
        act(h, "Acerca", self.about)

    def _show(self, d):
        d.setAttribute(Qt.WA_DeleteOnClose)
        d.show()

    def about(self):
        QMessageBox.about(self, "Acerca", f"<b>{APP} {VERSION}</b><br>Interface gráfica para o XFOIL 6.99.<br><br>"
                          "© 2026 diogofilipe3. Software livre, licença GNU GPL 3 ou posterior, sem qualquer garantia.<br><br>"
                          "XFOIL © Mark Drela e Harold Youngren, distribuído sob a licença GNU GPL. O executável original é usado sem "
                          "alterações e o código-fonte está em web.mit.edu/drela/Public/web/xfoil.<br><br>"
                          f"Motor em uso:<br>{self.engine.exe}")

    # -- estado do perfil ----------------------------------------------------
    def snapshot(self):
        return copy.deepcopy(self.design)

    def _push(self):
        self.undo_s.append(self.snapshot())
        del self.undo_s[:-100]
        self.redo_s.clear()
        self.dirty = True

    def push_op(self, op):
        self.set_ops(self.design.ops + [op])

    def set_ops(self, ops):
        self._push()
        self.design.ops = ops
        self.compute()

    def set_source(self, s):
        self._push()
        self.design.source, self.design.ops = s, []
        self.compute()

    def set_design(self, d, c=None):
        self._push()
        self.design = d
        self._sync_paneling()
        if c:
            self.set_conditions(c)
        self.compute()

    def _sync_paneling(self):
        p = self.design.paneling
        ws = (self.pn, self.pb, self.pt, self.pr, *self.pxt, *self.pxb, self.pcop)
        for w in ws:
            w.blockSignals(True)
        for w, v in zip(ws[:-1], (p.n, p.bunch, p.te_le, p.refine, *p.top, *p.bot)):
            w.setValue(v)
        self.pcop.setChecked(p.use_file_points)
        for w in ws:
            w.blockSignals(False)

    def undo(self):
        if self.undo_s:
            self.redo_s.append(self.snapshot())
            self.design = self.undo_s.pop()
            self._sync_paneling()
            self.compute()

    def redo(self):
        if self.redo_s:
            self.undo_s.append(self.snapshot())
            self.design = self.redo_s.pop()
            self._sync_paneling()
            self.compute()

    def compute(self):
        """Gera a geometria no XFOIL e avisa os separadores."""
        if self.gtask:
            self.gtask.cancel()
        d = self.snapshot()
        self.a_undo.setEnabled(bool(self.undo_s))
        self.a_redo.setEnabled(bool(self.redo_s))

        def work(job, _):
            g = self.engine.geometry(d, job)
            if not d.ops:
                return g, g["xy"]
            return g, self.engine.geometry(E.Design(d.source, [], d.paneling), job)["xy"]

        def done(r):
            if self.gtask is not t:
                return
            self.gtask = None
            self.geo, self.geo0 = r
            self.design_ok = True
            p = self.geo["params"]
            self.name_lb.setText(d.source.name)
            self.geo_lb.setText(f"{p['thickness']*100:.2f} % de espessura, {p['camber']*100:.2f} % de flecha" +
                                (f"\n{len(d.ops)} modificação(ões)" if d.ops else ""))
            self._title()
            self.p_geo.refresh()
            self.p_pt.invalidate()
            self.p_inv.invalidate()

        def fail(m):
            if self.gtask is not t:
                return
            self.gtask = None
            if not m:
                return
            if self.undo_s and self.geo:
                self.design = self.undo_s.pop()
                self._sync_paneling()
                self.p_geo.refresh()
                m += "\n\nO perfil anterior foi reposto."
            else:
                self.design_ok = False
            self.warn(m)

        t = self.gtask = Task(work, done, fail)

    def _title(self):
        n = os.path.basename(self.path) if self.path else "Sem título"
        self.setWindowTitle(f"{self.design.source.name}  |  {n}  |  {APP}")

    # -- ações -----------------------------------------------------------------
    def use_naca(self):
        c = self.naca.text().upper().replace("NACA", "").strip()
        if not (c.isdigit() and len(c) in (4, 5)):
            return self.warn("O gerador do XFOIL aceita códigos NACA de 4 ou 5 dígitos, por exemplo 2412 ou 23012.\n"
                             "Para a série 6, usa a Biblioteca.")
        if len(c) == 5 and c[:3] not in ("210", "220", "230", "240", "250"):
            return self.warn("Nos códigos de 5 dígitos, o XFOIL só gera as séries 210, 220, 230, 240 e 250 (por exemplo 23012).")
        self.set_source(E.Source("naca", c, f"NACA {c}"))

    def set_library(self, folder):
        self.library = folder
        self.st.setValue("library", folder)

    def open_library(self):
        d = LibraryDialog(self, self.library)
        r = d.exec()
        if d.folder:
            self.set_library(d.folder)
        if r and d.result_airfoil:
            n, xy = d.result_airfoil
            self.set_source(E.Source("file", "", n, xy.tolist()))

    def open_airfoil(self):
        p, _ = QFileDialog.getOpenFileName(self, "Abrir perfil", self.library, "Coordenadas (*.dat *.txt *.cor);;Todos (*)")
        if p:
            self.load_airfoil(p)

    def load_airfoil(self, p):
        try:
            n, xy = E.read_airfoil(p)
        except (OSError, ValueError) as ex:
            return self.warn(f"Não consegui ler {os.path.basename(p)}.\n{ex}")
        self.set_source(E.Source("file", "", n, xy.tolist()))

    def export_airfoil(self, fmt):
        if not self.design_ok:
            return
        p, _ = QFileDialog.getSaveFileName(self, "Exportar perfil", self.design.source.name, "Coordenadas (*.dat)")
        if p:
            try:
                self.engine.export(self.snapshot(), p, fmt)
                self.status(f"Perfil gravado em {p}")
            except (E.XfoilError, OSError) as ex:
                self.warn(str(ex))

    def save_image(self):
        p, _ = QFileDialog.getSaveFileName(self, "Guardar gráficos", self.design.source.name, "Imagem PNG (*.png)")
        if not p:
            return
        plots = [w for w in self.tabs.currentWidget().findChildren(Plot) if w.isVisible()]
        root, ext = os.path.splitext(p)
        for i, w in enumerate(plots, 1):
            pm = QPixmap(w.size() * 3)          # tal como no ecrã, com o triplo da resolução
            pm.setDevicePixelRatio(3)
            w._leave()
            QWidget.render(w, pm, QPoint())
            f = f"{root}{'' if len(plots) == 1 else f'_{i}'}{ext or '.png'}"
            if not pm.save(f):
                return self.warn(f"Não consegui gravar {f}")
        self.status(f"{len(plots)} imagem(ns) gravada(s)." if plots else "Este separador não tem gráficos.")

    def rename(self):
        from PySide6.QtWidgets import QInputDialog
        n, ok = QInputDialog.getText(self, "Mudar nome", "Nome do perfil", text=self.design.source.name)
        if ok and n.strip():
            self._push()
            self.design.source.name = n.strip()[:48]
            self.compute()

    def re_calc(self):
        d = ReynoldsDialog(self, self.typ.currentIndex() + 1)
        if d.exec():
            c = self.conditions() or E.Conditions()
            c.viscous, c.re, c.mach, c.type = True, round(d.re), round(min(d.mach, .99), 4), d.type
            self.dirty = True
            self.set_conditions(c)

    def pick_exe(self):
        p, _ = QFileDialog.getOpenFileName(self, "Escolher xfoil.exe", os.path.dirname(self.engine.exe), "xfoil (*.exe)")
        if p:
            old, self.engine.exe = self.engine.exe, p
            try:
                self.engine.geometry(E.Design())
            except E.XfoilError as ex:
                self.engine.exe = old
                return self.warn(f"Este executável não respondeu como o XFOIL. Mantive o anterior.\n\n{ex}")
            self.st.setValue("exe", p)
            self.compute()

    def own_exe(self):
        self.engine.exe = E.default_exe()
        self.st.remove("exe")
        self.compute()
        self.status("A usar o xfoil.exe incluído na aplicação.")

    # -- projetos ----------------------------------------------------------------
    def _confirm(self):
        if not self.dirty:
            return True
        b = QMessageBox(QMessageBox.Question, APP, "Guardar as alterações deste projeto?", parent=self)
        s = b.addButton("Guardar", QMessageBox.AcceptRole)
        n = b.addButton("Não guardar", QMessageBox.DestructiveRole)
        b.addButton("Cancelar", QMessageBox.RejectRole)
        b.exec()
        return self.save() if b.clickedButton() is s else b.clickedButton() is n

    def new(self):
        if self._confirm():
            self.p_pol.cancel()
            self.p_pol.polars = []
            self.p_pol.refresh()
            self.p_pt.unpin()
            self.design, self.path = E.Design(), None
            self.undo_s, self.redo_s = [], []
            self._sync_paneling()
            self.set_conditions(E.Conditions())
            self.compute()
            self.dirty = False

    def save(self, as_=False):
        p = self.path
        if as_ or not p:
            p, _ = QFileDialog.getSaveFileName(self, "Guardar projeto", self.design.source.name, "Projeto XFOIL Studio (*.xfs)")
            if not p:
                return False
        c = self.conditions()
        if c is None:
            return False
        try:
            with open(p + ".tmp", "w", encoding="utf-8") as f:
                json.dump(dict(app=APP, version=1, design=self.design.to_dict(), conditions=E.asdict(c), polars=self.p_pol.polars), f)
            os.replace(p + ".tmp", p)
        except OSError as ex:
            self.warn(f"Não consegui guardar.\n{ex}")
            return False
        self.path, self.dirty = p, False
        self._title()
        self.status("Projeto guardado.")
        return True

    def open_project(self, p=None):
        if not self._confirm():
            return
        if not p:
            p, _ = QFileDialog.getOpenFileName(self, "Abrir projeto", "", "Projeto XFOIL Studio (*.xfs)")
        if not p:
            return
        try:
            with open(p, encoding="utf-8") as f:
                j = json.load(f)
            d, c, pol = E.Design.from_dict(j["design"]), E.Conditions(**j["conditions"]), j["polars"]
        except (OSError, ValueError, KeyError, TypeError) as ex:
            return self.warn(f"Este ficheiro não é um projeto válido.\n{ex}")
        self.p_pol.cancel()
        self.p_pol.polars = pol
        self.p_pol.refresh()
        self.design, self.undo_s, self.redo_s, self.path = d, [], [], p
        self._sync_paneling()
        self.set_conditions(c)
        self.compute()
        self.dirty = False

    # -- vários --------------------------------------------------------------
    def _tab(self, *_):
        w = self.tabs.currentWidget()
        if hasattr(w, "shown"):
            w.shown()

    def _log(self, r):
        self.logs.append(r)
        del self.logs[:-40]

    def show_log(self):
        if not self.logs:
            return self.status("Ainda não foi enviado nenhum comando.")
        parts = []
        for r in reversed(self.logs[-12:]):
            parts.append(f"{'=' * 78}\n{r['title']}\n{'=' * 78}\n\nCOMANDOS\n--------\n{r['script'].rstrip()}\n\nRESPOSTA\n--------\n{r['output'].strip()}\n")
        self._show(TextDialog(self, "Comandos enviados ao XFOIL (mais recentes primeiro)", "\n\n".join(parts)))

    def status(self, t):
        self.statusBar().showMessage(t, 9000)

    def warn(self, t):
        QMessageBox.warning(self, APP, t)

    def set_theme(self, name, save=True):
        self.theme = name
        if save:
            self.st.setValue("theme", name)
        Plot.theme = THEMES[name]
        QApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark if name == "dark" else Qt.ColorScheme.Light)
        pal = palette(THEMES[name])
        QApplication.setPalette(pal)
        # o Fusion desenha o contorno com a cor da janela escurecida em 140 %
        pal.setColor(QPalette.ColorRole.Window, QColor(THEMES[name]["border"]).lighter(140))
        for c in ("QDoubleSpinBox", "QComboBox", "QCheckBox"):
            QApplication.setPalette(pal, c)
        QApplication.instance().setStyleSheet(qss(THEMES[name]))
        for p in self.findChildren(Plot):
            p.retheme()
        self.p_pol.refresh()

    def closeEvent(self, ev):
        if not self._confirm():
            return ev.ignore()
        self.p_con.close_pty()
        for t in list(Task.alive):
            t.cancel()
        QThreadPool.globalInstance().waitForDone(3000)
        ev.accept()


def main():
    if os.name == "nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("XFOILStudio.App")
    QLocale.setDefault(QLocale.c())
    pg.setConfigOptions(antialias=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setApplicationName(APP)
    app.setWindowIcon(QIcon(res_path("docs", "icon.ico")))
    w = Main()
    w.show()
    for a in sys.argv[1:]:
        if a.lower().endswith(".xfs"):
            w.open_project(a)
        elif os.path.isfile(a):
            w.load_airfoil(a)
    return app.exec()
