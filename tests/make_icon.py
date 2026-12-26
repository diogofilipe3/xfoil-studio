# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Ícone: um NACA 4412 com a curva de pressão por cima."""
import struct
import numpy as np
from PySide6.QtCore import QBuffer, QPointF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen, QPolygonF
a = QGuiApplication([])
x = (1 - np.cos(np.linspace(0, np.pi, 60))) / 2
yt = 5 * .16 * (.2969 * x**.5 - .126 * x - .3516 * x**2 + .2843 * x**3 - .1036 * x**4)
yc = np.where(x < .4, .05 / .16 * (.8 * x - x**2), .05 / .36 * (.2 + .8 * x - x**2))
def img(n):
    im = QImage(n, n, QImage.Format_ARGB32); im.fill(Qt.transparent)
    p = QPainter(im); p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen); p.setBrush(QColor('#17324f')); p.drawRoundedRect(0, 0, n, n, n * .16, n * .16)
    P = lambda u, v: QPointF(n * (.1 + .8 * u), n * (.68 - .95 * v))
    p.setBrush(QColor('#ffffff'))
    p.drawPolygon(QPolygonF([P(u, v) for u, v in zip(x, yc + yt)] + [P(u, v) for u, v in zip(x[::-1], (yc - yt)[::-1])]))
    q = QPainterPath(P(0, .12)); q.cubicTo(P(.04, .62), P(.2, .52), P(1, .12))
    p.setBrush(Qt.NoBrush); p.setPen(QPen(QColor('#f47230'), max(1.5, n * .055), Qt.SolidLine, Qt.RoundCap)); p.drawPath(q); p.end()
    return im
data = []
for n in (16, 24, 32, 48, 64, 128, 256):
    b = QBuffer(); b.open(QBuffer.WriteOnly); img(n).save(b, 'PNG'); data.append((n, bytes(b.data())))
off = 6 + 16 * len(data); h = struct.pack('<HHH', 0, 1, len(data))
for n, d in data: h += struct.pack('<BBBBHHII', n % 256, n % 256, 0, 0, 1, 32, len(d), off); off += len(d)
open('app/docs/icon.ico', 'wb').write(h + b''.join(d for _, d in data)); img(256).save('shots/icon.png')
