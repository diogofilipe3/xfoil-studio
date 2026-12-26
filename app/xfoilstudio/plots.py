# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Gráficos: tema, curvas com papel definido, leitura de valores e arrasto."""
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont

THEMES = {
    "light": dict(bg="#ffffff", panel="#f3f5f6", ink="#1b2126", muted="#5d6770", grid="#d9dee2",
                  field="#ffffff", border="#c3cad0", hover="#e6eaed", accent="#1f6fcb", on_accent="#ffffff",
                  warn="#8a5a00", warn_bg="#fdf1d6", bad="#b3282d",
                  series=["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]),
    "dark": dict(bg="#191919", panel="#222425", ink="#efefef", muted="#a3a9ad", grid="#36393b",
                 field="#191919", border="#4a4f52", hover="#303436", accent="#338ced", on_accent="#0b1320",
                 warn="#f2c14e", warn_bg="#3a3018", bad="#ff8a8c",
                 series=["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]),
}
DASHES = [Qt.SolidLine, Qt.DashLine, Qt.DotLine, Qt.DashDotLine]


class DragBox(pg.ViewBox):
    """ViewBox que entrega o arrasto do rato a um editor quando este está ativo."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.editor = None

    def mouseDragEvent(self, ev, axis=None):
        if self.editor and axis is None and ev.button() == Qt.LeftButton:
            ev.accept()
            a = self.mapSceneToView(ev.buttonDownScenePos())
            b = self.mapSceneToView(ev.scenePos())
            stage = "start" if ev.isStart() else "end" if ev.isFinish() else "move"
            self.editor(stage, a.x(), a.y(), b.x(), b.y())
        else:
            super().mouseDragEvent(ev, axis)


class Plot(pg.PlotWidget):
    theme = THEMES["light"]
    clicked_x = Signal(float)

    def __init__(self, xlabel="", ylabel="", title="", aspect=False, invert_y=False, legend=True,
                 fmt=("{:.4g}", "{:.4g}")):
        super().__init__(viewBox=DragBox())
        self.xl, self.yl, self.tt, self.fmt, self.use_legend = xlabel, ylabel, title, fmt, legend
        self.series, self.hlines, self.vlines, self._items, self._hover = [], [], [], [], []
        self.empty_text = ""
        pi = self.getPlotItem()
        pi.setMenuEnabled(False)
        pi.hideButtons()
        if aspect:
            self.setAspectLocked(True)
        if invert_y:
            pi.invertY(True)
        self.setMinimumSize(220, 150)
        self.legend = pi.addLegend(offset=(-8, 8), labelTextSize="9pt") if legend else None
        self.cursor_line = pg.InfiniteLine(angle=90, movable=False)
        self.dot = pg.ScatterPlotItem(size=9)
        self.tip = pg.TextItem(anchor=(0, 1))
        self.note = pg.TextItem(anchor=(0.5, 0.5))
        for it in (self.cursor_line, self.dot, self.tip):
            it.setZValue(50)
            pi.addItem(it, ignoreBounds=True)
            it.hide()
        self.scene().sigMouseMoved.connect(self._on_move)
        self.retheme()

    # -- conteúdo ----------------------------------------------------------
    def set_labels(self, x, y, title=None):
        self.xl, self.yl = x, y
        if title is not None:
            self.tt = title
        self._labels()

    def set_data(self, series, hlines=(), vlines=(), empty="", keep_view=False):
        """series: dicts com name, x, y, slot (0-7 | 'muted' | 'ink'), dash, width, symbol, fill, hover."""
        vr = self.getViewBox().viewRange() if keep_view and self.series else None
        self.series, self.hlines, self.vlines = list(series), list(hlines), list(vlines)
        self.empty_text = empty
        self._draw()
        if not vr:
            self._place_legend()
        if vr:
            self.setRange(xRange=vr[0], yRange=vr[1], padding=0)
        else:
            self.reset_view()

    def _place_legend(self):
        """Põe a legenda no canto que tapa menos pontos."""
        if not self.legend or not self.legend.isVisible():
            return
        xs = np.concatenate([np.asarray(s["x"], float) for s in self.series])
        ys = np.concatenate([np.asarray(s["y"], float) for s in self.series])
        ok = np.isfinite(xs) & np.isfinite(ys)
        if not ok.any():
            return
        x, y = xs[ok], ys[ok]
        x = (x - x.min()) / (np.ptp(x) or 1)
        y = (y - y.min()) / (np.ptp(y) or 1)
        if not self.getViewBox().yInverted():
            y = 1 - y                              # y = 0 no topo do gráfico
        r = self.getViewBox().boundingRect()
        self.legend.updateSize()
        w = min(.6, (self.legend.width() + 24) / max(r.width(), 1))
        h = min(.7, (self.legend.height() + 24) / max(r.height(), 1))
        best = min(((1, 0), (1, 1), (0, 0), (0, 1)),
                   key=lambda c: np.sum((x > 1 - w if c[0] else x < w) & (y > 1 - h if c[1] else y < h)))
        self.legend.anchor(best, best, offset=(-8 if best[0] else 8, -8 if best[1] else 8))

    def reset_view(self):
        self.getViewBox().enableAutoRange()

    def color(self, slot):
        if slot in ("muted", "ink", "grid"):
            return QColor(self.theme[slot])
        return QColor(self.theme["series"][int(slot) % 8])

    def _draw(self):
        pi = self.getPlotItem()
        for it in self._items:
            pi.removeItem(it)
        self._items = []
        if self.legend:
            self.legend.clear()
        named = 0
        for s in self.series:
            c = self.color(s.get("slot", 0))
            pen = pg.mkPen(c, width=s.get("width", 2), style=DASHES[s.get("dash", 0) % 4])
            pen.setCapStyle(Qt.RoundCap)
            pen.setJoinStyle(Qt.RoundJoin)
            kw = {}
            if s.get("symbol"):
                kw = dict(symbol="o", symbolSize=s["symbol"], symbolBrush=c, symbolPen=pg.mkPen(self.theme["bg"], width=1))
            if s.get("noline"):
                pen = None
            item = pg.PlotDataItem(np.asarray(s["x"], float), np.asarray(s["y"], float), pen=pen,
                                   connect=s.get("connect", "finite"), antialias=True, **kw)
            if s.get("fill"):
                f = QColor(c)
                f.setAlpha(26)
                item.setFillLevel(None)
                poly = pg.QtWidgets.QGraphicsPathItem(pg.arrayToQPath(np.asarray(s["x"], float), np.asarray(s["y"], float)))
                poly.setBrush(pg.mkBrush(f))
                poly.setPen(pg.mkPen(None))
                poly.setZValue(-5)
                pi.addItem(poly, ignoreBounds=True)
                self._items.append(poly)
            pi.addItem(item)
            self._items.append(item)
            if s.get("name") and self.legend and s.get("legend", True):
                self.legend.addItem(item, s["name"])
                named += 1
        if self.legend:
            self.legend.setVisible(named >= 2)
        for lines, ang in ((self.hlines, 0), (self.vlines, 90)):
            for v, label in lines:
                ln = pg.InfiniteLine(pos=v, angle=ang, pen=pg.mkPen(self.theme["muted"], width=1.5, dash=[6, 4]),
                                     label=label, labelOpts=dict(color=self.theme["muted"], position=0.06 if ang else 0.9))
                pi.addItem(ln, ignoreBounds=True)
                self._items.append(ln)
        if not self.series and self.empty_text:
            self.note.setText(self.empty_text, color=self.theme["muted"])
            self.note.setPos(0.5, 0.5)
            pi.addItem(self.note, ignoreBounds=True)
            self._items.append(self.note)
            self.getViewBox().setRange(xRange=(0, 1), yRange=(0, 1))
        self._leave()

    # -- tema --------------------------------------------------------------
    def _labels(self):
        pi = self.getPlotItem()
        st = {"color": self.theme["muted"], "font-size": "9pt"}
        # O setLabel do pyqtgraph ignora enableAutoSIPrefix(False): sem isto, 0.05 aparece como 50
        never = ((-1, -1),)
        pi.setLabel("bottom", self.xl, siPrefixEnableRanges=never, **st)
        pi.setLabel("left", self.yl, siPrefixEnableRanges=never, **st)
        pi.setTitle(self.tt or None, color=self.theme["ink"], size="10pt")

    def retheme(self):
        t = self.theme
        self.setBackground(t["bg"])
        pi = self.getPlotItem()
        f = QFont("Segoe UI", 8)
        for ax in ("bottom", "left"):
            a = pi.getAxis(ax)
            a.setPen(pg.mkPen(t["grid"]))
            a.setTextPen(pg.mkPen(t["muted"]))
            a.setTickFont(f)
            a.enableAutoSIPrefix(False)
        pi.showGrid(x=True, y=True, alpha=0.18)
        if self.legend:
            self.legend.setLabelTextColor(t["ink"])
            bg = QColor(t["bg"])
            bg.setAlpha(215)
            self.legend.setBrush(pg.mkBrush(bg))
        self.cursor_line.setPen(pg.mkPen(t["border"], width=1))
        self.tip.fill = pg.mkBrush(t["panel"])
        self.tip.border = pg.mkPen(t["border"])
        self.dot.setPen(pg.mkPen(t["bg"], width=2))
        self._labels()
        self._draw()

    # -- leitura com o rato --------------------------------------------------
    def leaveEvent(self, ev):
        self._leave()
        super().leaveEvent(ev)

    def _leave(self):
        for it in (self.cursor_line, self.dot, self.tip):
            it.hide()

    def nearest(self, scene_pos, limit=45):
        vb = self.getViewBox()
        best = None
        for s in self.series:
            if s.get("hover") is False:
                continue
            x, y = np.asarray(s["x"], float), np.asarray(s["y"], float)
            ok = np.isfinite(x) & np.isfinite(y)
            if not ok.any():
                continue
            (x0, x1), (y0, y1) = vb.viewRange()
            r = vb.sceneBoundingRect()
            p = vb.mapSceneToView(scene_pos)
            d = np.hypot((x - p.x()) / (x1 - x0) * r.width(), (y - p.y()) / (y1 - y0) * r.height())
            d[~ok] = np.inf
            i = int(np.argmin(d))
            if d[i] < limit and (best is None or d[i] < best[0]):
                best = (d[i], s, i)
        return best

    def _on_move(self, pos):
        vb = self.getViewBox()
        if not self.series or not vb.sceneBoundingRect().contains(pos):
            return self._leave()
        n = self.nearest(pos)
        if not n:
            return self._leave()
        _, s, i = n
        x, y = float(s["x"][i]), float(s["y"][i])
        lines = [s["name"]] if s.get("name") else []
        xl = self.xl.split(" (")[0]
        yl = self.yl.split(" (")[0]
        lines += [f"{xl} = {self.fmt[0].format(x)}", f"{yl} = {self.fmt[1].format(y)}"]
        if s.get("extra") is not None:
            lines.append(s["extra"][i])
        self.tip.setText("\n".join(lines), color=self.theme["ink"])
        (x0, x1), (y0, y1) = vb.viewRange()
        right = x > (x0 + x1) / 2
        high = (y > (y0 + y1) / 2) != vb.yInverted()
        self.tip.setAnchor((1.05 if right else -0.05, -0.1 if high else 1.1))
        self.tip.setPos(x, y)
        self.dot.setData([x], [y], brush=self.color(s.get("slot", 0)))
        self.cursor_line.setPos(x)
        for it in (self.cursor_line, self.dot, self.tip):
            it.show()

    def mouseDoubleClickEvent(self, ev):
        self.reset_view()
