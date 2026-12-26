# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""A janela gráfica original abre a partir da consola?"""
import ctypes, sys, time
from ctypes import wintypes as W
src = open('tests/shot.py', encoding='utf8').read().split("wait(); shot('1_ponto')")[0]
sys.argv = ['x', 'shots', 'light']; exec(src)
u = ctypes.windll.user32
def wins():
    r = []
    def cb(h, _):
        if u.IsWindowVisible(h):
            p = W.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p)); b = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, b, 200)
            r.append((h, p.value, b.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)(cb), 0); return r
wait(); w.tabs.setCurrentWidget(w.p_con); wait(1.5); before = {x[0] for x in wins()}
w.p_con.send_airfoil(); w.p_con.send('OPER', 'ALFA 4'); wait(3)
new = [x for x in wins() if x[0] not in before]; print('novas janelas', new, 'pid consola', w.p_con.pty.pid)
w.p_con.send('', 'QDES'); wait(2)
for h, p, t in new:
    if 'XFOIL' in t.upper() or p == w.p_con.pty.pid: app.primaryScreen().grabWindow(h).save('shots/native.png')
print(w.p_con.out.toPlainText()[-700:]); w.dirty = False; w.close(); wait(.5); print('janelas depois de fechar', [x for x in wins() if x[0] in {n[0] for n in new}])
