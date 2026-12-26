# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Extrai o .zip para uma pasta com espaços e acentos, abre o .exe, usa-o e fecha-o."""
import ctypes, os, subprocess, sys, time, zipfile, hashlib
from ctypes import wintypes as W
from PySide6.QtGui import QImage, QGuiApplication
z, base = sys.argv[1:]; d = os.path.join(base, 'Área de testes'); zipfile.ZipFile(z).extractall(d)
exe = os.path.join(d, 'XFOIL Studio', 'XFOIL Studio.exe'); u = ctypes.windll.user32; u.SetProcessDPIAware()
print('xfoil', hashlib.sha256(open(os.path.join(d, 'XFOIL Studio', '_internal', 'engine', 'xfoil.exe'), 'rb').read()).hexdigest()[:8])
app = QGuiApplication([])
env = {k: v for k, v in os.environ.items() if not k.upper().startswith(('PYTHON', 'VIRTUAL', 'QT_'))}; env['PATH'] = r'C:\Windows\System32;C:\Windows'
t = time.time(); p = subprocess.Popen([exe], env=env, cwd='C:/')
def win():
    r = []
    def cb(h, _):
        q = W.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(q))
        if q.value == p.pid and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, b, 200); r.append((h, b.value))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)(cb), 0); return r
while not win() and time.time() - t < 30: time.sleep(.1)
print('janela em', round(time.time() - t, 1), 's', win()); time.sleep(3); h = win()[0][0]
def shot(n): app.primaryScreen().grabWindow(h).save(f'shots/{n}.png')
def click(x, y):
    for m, w in ((0x200, 0), (0x201, 1), (0x202, 0)): u.PostMessageW(W.HWND(h), m, w, W.LPARAM(int(y) << 16 | int(x))); time.sleep(.05)
shot('p1'); s = u.GetDpiForWindow(W.HWND(h)) / 96; print('escala', s)
click(698 * s, 41 * s); time.sleep(3); shot('p2')
kids = subprocess.run('tasklist /fi "imagename eq xfoil.exe" /fo csv /nh', capture_output=True, text=True, shell=True).stdout; print('xfoil a correr:', kids.strip()[:90])
u.PostMessageW(W.HWND(h), 0x10, 0, 0)
try: print('fechou, código', p.wait(15))
except subprocess.TimeoutExpired: print('NÃO FECHOU', win()); p.kill()
time.sleep(.5); print('depois:', subprocess.run('tasklist /fi "imagename eq xfoil.exe" /fo csv /nh', capture_output=True, text=True, shell=True).stdout.strip()[:90])
