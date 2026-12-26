# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Peças de interface reutilizáveis."""
import re

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
                               QTableWidget, QTableWidgetItem, QToolButton, QVBoxLayout, QWidget)

from . import engine as E
from .idioma import _t


class Num(QDoubleSpinBox):
    """Campo numérico que aceita vírgula ou ponto decimal."""

    def __init__(self, value=0.0, lo=-1e9, hi=1e9, step=0.1, dec=3, tip="", suffix=""):
        super().__init__()
        self.setDecimals(dec)
        self.setRange(lo, hi)
        self.setSingleStep(step)
        self.setValue(value)
        self.setSuffix(suffix)
        self.setKeyboardTracking(False)
        if tip:
            self.setToolTip(tip)

    def validate(self, text, pos):
        return super().validate(text.replace(",", "."), pos)

    def valueFromText(self, text):
        return super().valueFromText(text.replace(",", "."))

    def textFromValue(self, v):
        s = f"{v:.{self.decimals()}f}"
        return (s.rstrip("0").rstrip(".") if "." in s else s) or "0"

    def wheelEvent(self, ev):
        if self.hasFocus():
            super().wheelEvent(ev)
        else:
            ev.ignore()


def parse_number(text):
    """'1e6', '500k', '1.5M', '200 000' -> float; None se não for um número."""
    t = text.strip().replace(" ", "").replace("\u00a0", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3}){2,}", t):         # 1.000.000
        t = t.replace(".", "")
    t = t.replace(",", ".")
    m = re.fullmatch(r"([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)([kKmM]?)", t)
    if not m:
        return None
    return float(m.group(1)) * {"": 1, "k": 1e3, "m": 1e6}[m.group(2).lower()]


def fmt_re(v):
    if v >= 1e6:
        return f"{v / 1e6:.4g}M"
    if v >= 1e4:
        return f"{v / 1e3:.4g}k"
    return f"{v:g}"


class Field(QLineEdit):
    """Texto validado; fica marcado quando o valor não é aceite."""

    def __init__(self, text, parser, tip=""):
        super().__init__(text)
        self.parser = parser
        self.setToolTip(tip)
        self.textChanged.connect(self._check)

    def _check(self):
        self.setProperty("bad", self.value() is None)
        self.style().unpolish(self)
        self.style().polish(self)

    def value(self):
        return self.parser(self.text())


def positive(text):
    v = parse_number(text)
    return v if v and v > 0 else None


def re_list(text):
    parts = [p for p in re.split(r"[;\n]|,\s+|\s+(?=\d)", text.strip()) if p.strip()]
    vals = [positive(p) for p in parts]
    return vals if vals and all(vals) else None


class Section(QWidget):
    """Grupo que se pode recolher."""

    def __init__(self, title, open_=True):
        super().__init__()
        self.btn = QToolButton(text=title, checkable=True, checked=open_)
        self.btn.setObjectName("section")
        self.btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.body = QWidget()
        self.form = QFormLayout(self.body)
        self.form.setContentsMargins(4, 2, 0, 8)
        self.form.setHorizontalSpacing(10)
        self.form.setVerticalSpacing(6)
        self.form.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        lay.addWidget(self.btn)
        lay.addWidget(self.body)
        self.btn.toggled.connect(self._set)
        self._set(open_)

    def _set(self, on):
        self.btn.setArrowType(Qt.DownArrow if on else Qt.RightArrow)
        self.body.setVisible(on)

    def row(self, label, w, tip=""):
        lb = QLabel(label)
        lb.setToolTip(tip or w.toolTip())
        if tip:
            w.setToolTip(tip)
        lb.setBuddy(w)
        self.form.addRow(lb, w)
        return w


class Readout(QWidget):
    """Resultado: valor grande com o nome por cima."""

    def __init__(self, label, tip=""):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 18, 0)
        lay.setSpacing(0)
        a = QLabel(label)
        a.setObjectName("muted")
        self.v = QLabel("–")
        self.v.setObjectName("value")
        self.v.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lay.addWidget(a)
        lay.addWidget(self.v)
        self.setToolTip(tip)

    def set(self, text):
        self.v.setText(text)


class _Sig(QObject):
    done = Signal(object)
    fail = Signal(str)
    progress = Signal(object)


class Task(QRunnable):
    """Corre fn(job, progress) fora da thread da interface."""
    alive = set()

    def __init__(self, fn, done, fail=None, progress=None):
        super().__init__()
        self.fn, self.job, self.sig = fn, E.Job(), _Sig()
        self.setAutoDelete(False)
        self.sig.done.connect(done)
        self.sig.done.connect(self._end)
        self.sig.fail.connect(fail or (lambda m: None))
        self.sig.fail.connect(self._end)
        if progress:
            self.sig.progress.connect(progress)
        Task.alive.add(self)
        QThreadPool.globalInstance().start(self)

    def _end(self, *_):
        Task.alive.discard(self)

    def run(self):
        try:
            r = self.fn(self.job, self.sig.progress.emit)
        except E.Cancelled:
            self.sig.fail.emit("")
        except Exception as ex:
            self.sig.fail.emit(str(ex) if isinstance(ex, (E.XfoilError, ValueError)) else f"{type(ex).__name__}: {ex}")
        else:
            self.sig.done.emit(r)

    def cancel(self):
        self.job.cancel()


class TableDialog(QDialog):
    """Mostra uma tabela, com cópia para o Excel e gravação em CSV."""

    def __init__(self, parent, title, heads, rows, fmts, on_delete=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(760, 560)
        self.heads, self.on_delete = heads, on_delete
        self.t = QTableWidget(len(rows), len(heads))
        self.t.setHorizontalHeaderLabels(heads)
        self.t.setEditTriggers(QTableWidget.NoEditTriggers)
        self.t.setSelectionBehavior(QTableWidget.SelectRows)
        self.t.verticalHeader().hide()
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        for i, r in enumerate(rows):
            for j, v in enumerate(r):
                it = QTableWidgetItem(fmts[j].format(v))
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.t.setItem(i, j, it)
        b1, b2 = QPushButton(_t("Copiar tudo")), QPushButton(_t("Guardar CSV…"))
        b1.clicked.connect(self.copy)
        b2.clicked.connect(self.save)
        row = QHBoxLayout()
        row.addWidget(b1)
        row.addWidget(b2)
        if on_delete:
            b3 = QPushButton(_t("Remover linhas selecionadas"))
            b3.clicked.connect(self.delete)
            row.addWidget(b3)
        row.addStretch()
        b4 = QPushButton(_t("Fechar"))
        b4.clicked.connect(self.accept)
        row.addWidget(b4)
        lay = QVBoxLayout(self)
        lay.addWidget(self.t)
        lay.addLayout(row)

    def text(self, sep):
        out = [sep.join(self.heads)]
        for i in range(self.t.rowCount()):
            out.append(sep.join(self.t.item(i, j).text() for j in range(self.t.columnCount())))
        return "\n".join(out) + "\n"

    def copy(self):
        QApplication.clipboard().setText(self.text("\t"))

    def save(self):
        p, _ = QFileDialog.getSaveFileName(self, _t("Guardar CSV"), "", "CSV (*.csv)")
        if p:
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                f.write(self.text(","))

    def delete(self):
        rows = sorted({i.row() for i in self.t.selectedIndexes()}, reverse=True)
        if rows:
            self.on_delete(rows)
            for r in rows:
                self.t.removeRow(r)


def ok_cancel(dlg, ok="OK"):
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    bb.button(QDialogButtonBox.Ok).setText(ok)
    bb.button(QDialogButtonBox.Cancel).setText(_t("Cancelar"))
    bb.accepted.connect(dlg.accept)
    bb.rejected.connect(dlg.reject)
    return bb
