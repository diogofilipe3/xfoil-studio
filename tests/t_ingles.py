# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""English mode: no Portuguese left on screen, the names in the explanations match the app, and no text is cut. Usage: t_ingles.py [image folder]"""
import os, re, sys
os.environ['FOIL_LANG'] = 'en'
sys.path[:0] = ['app', 'tests']
PK = 'xfoilstudio' if os.path.isdir('app/xfoilstudio') else 'foilstudio'
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen'); os.environ.setdefault('QT_QPA_FONTDIR', 'C:/Windows/Fonts')
import importlib, time
from PySide6.QtCore import QLocale, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QAbstractButton, QApplication, QComboBox, QGroupBox, QLabel, QLineEdit, QTableWidget, QWidget
QLocale.setDefault(QLocale.c())
app = QApplication([]); app.setStyle('Fusion'); falhas, errs = [], []
sys.excepthook = lambda t, v, tb: (errs.append(repr(v)), sys.__excepthook__(t, v, tb))
M = importlib.import_module(PK + '.main'); D = importlib.import_module(PK + '.dialogs'); I = importlib.import_module(PK + '.idioma')
class St:
    def __init__(s, *a): s.d = {}
    def value(s, k, d=None, **_): return s.d.get(k, d)
    def setValue(s, k, v): s.d[k] = v
    def sync(s): pass
M.QSettings = St
def ok(c, n, x=''):
    print('ok   ' if c else 'FALHA', n, x if not c or x else '')
    if not c: falhas.append(n)
def wait(sec=.5, mx=90):
    t = last = time.time()
    while time.time() - t < mx:
        app.processEvents(); time.sleep(.004)
        if M.Task.alive or w.cond_timer.isActive() or w.pan_timer.isActive(): last = time.time()
        if time.time() - last > sec: return
    ok(False, 'tempo')
PT = re.compile(r'(?<!\.) e | de | em | com (?!=)|[ãõçÃÕÇ«»]|\b(não|uma|para|dos|das?|perfil|perfis|ângulo|malha|corda|sem|por|mais|cima|baixo|espessura|flecha|passo|até|os|um|é)\b', re.I)
LIVRE = ('Kármán', 'Língua', 'Português', 'Roßner', 'Jean-François')
vistos = set()
def textos(top):
    for x in [top] + top.findChildren(QWidget):
        yield x, x.toolTip(); yield x, x.accessibleName()
        if x.isWindow(): yield x, x.windowTitle()
        if isinstance(x, (QAbstractButton, QLabel)): yield x, x.text()
        if isinstance(x, QGroupBox): yield x, x.title()
        if isinstance(x, QLineEdit): yield x, x.placeholderText()
        if isinstance(x, QComboBox):
            for i in range(x.count()): yield x, x.itemText(i)
        if isinstance(x, QTableWidget):
            for i in range(x.columnCount()):
                if x.horizontalHeaderItem(i): yield x, x.horizontalHeaderItem(i).text()
            for r in range(x.rowCount()):
                for i in range(x.columnCount()):
                    if x.item(r, i): yield x, x.item(r, i).text()
        if hasattr(x, 'legend') and getattr(x, 'legend', None) is not None and hasattr(x.legend, 'items'):
            for _, l in x.legend.items: yield x, getattr(l, 'text', '')
    for a in top.findChildren(QAction): yield a, a.text()
mau = {}
def ver(top, onde):
    for x, t in textos(top):
        if not isinstance(t, str) or not t or t in vistos: continue
        vistos.add(t); q = t
        for l in LIVRE: q = q.replace(l, '')
        if PT.search(re.sub(r'<[^>]+>', ' ', q)): mau[t[:90]] = onde
def cortado(onde):
    out = []
    for x in w.findChildren(QWidget):
        if not x.isVisible() or not isinstance(x, (QAbstractButton, QLabel)) or not x.text(): continue
        if isinstance(x, QLabel) and (x.wordWrap() or '<' in x.text()): continue
        need = max(x.fontMetrics().horizontalAdvance(l) for l in x.text().replace('&', '').split('\n'))
        if x.width() + 1 < need: out.append((x.text()[:50], x.width(), need))
    ok(not out, 'texto cortado em ' + onde, out) if out else None
w = M.Main(); w.warn = lambda t: (print('AVISO', t), vistos.discard(t), mau.update({t: 'aviso'}) if PT.search(t) else None); w.set_theme('light', False); w.show(); wait()
img = sys.argv[1] if len(sys.argv) > 1 else None
ver(w, 'menus')
for i in range(w.tabs.count()):
    n = w.tabs.tabText(i); w.tabs.setCurrentIndex(i); wait(); p = w.tabs.widget(i)
    for f in ('calc', 'run', 'calculate', 'start'):
        if n in ('Point', 'Surface', 'Polars', 'Wing') and callable(getattr(p, f, None)): getattr(p, f)(); break
    wait(1.); ver(w, n); cortado(n); w.statusBar().currentMessage() and vistos.add(w.statusBar().currentMessage())
    if img: w.grab().save(f'{img}/{PK}_{i:02d}.png')
R = D.ReynoldsDialog(w); ver(R, 'Reynolds')
ok(not mau, f'{len(vistos)} textos sem português', mau)
from collections import Counter
cat = importlib.import_module(PK + '.textos_en').EN
ok(all(Counter(re.findall(r'\{\d+[^}]*\}', k)) == Counter(re.findall(r'\{\d+[^}]*\}', v)) for k, v in cat.items()), f'{len(cat)} traduções com os mesmos campos')
if PK == 'foilstudio':
    H = importlib.import_module('foilstudio.ajuda_en'); P = importlib.import_module('foilstudio.ajuda')
    ok([(len(a[1]), [k[0] for k in a[1]]) for a in H.HELP] == [(len(a[1]), [k[0] for k in a[1]]) for a in P.HELP], 'mesmas páginas nas duas línguas')
    limpa = lambda t: re.sub(r'<[^>]+>', '', t).replace('&', '').strip().rstrip('…:.').strip()
    ui = {limpa(t) for t in vistos} | {limpa(v) for v in cat.values()} | {limpa(x) for t in vistos for x in t.split('\n')}
    ui |= {limpa(v).split(' {')[0] for v in cat.values()}
    ui |= {limpa(m.menu().title()) for m in w.menuBar().actions()} | {w.tabs.tabText(i) for i in range(w.tabs.count())}
    falta = {}; ruim = []
    for k, (g, t, h, s) in H.PAGES.items():
        for q in re.findall('“([^”]+)”', h):
            if limpa(q) not in ui: falta.setdefault(limpa(q), []).append(k)
        q = re.sub(r'<[^>]+>', ' ', h + ' ' + t + ' ' + s)
        for l in LIVRE: q = q.replace(l, '')
        if PT.search(q): ruim.append((k, PT.search(q)[0]))
        if re.search(r'\d,\d(?!\d\d)', q): ruim.append((k, re.search(r'.{6}\d,\d(?!\d\d)', q)))
        nums = lambda z, en: Counter(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d)[, ](?=\d{3}(?!\d))' if en else r'(?<=\d) (?=\d{3}(?!\d))', '', re.sub(r'<[^>]+>', ' ', z)).replace(',', ' ' if en else '.')))
        a, b = nums(P.PAGES[k][2].replace('0, 4', '0 , 4'), 0), nums(h, 1)
        ESTILO = {'reynolds': '1', 'montagem': '1', 'fenda': '1', 'solo': '0', 'modificar': '1', 'polares': '0.5'}      # «corda igual a 1» = unit chord
        if set((a - b) + (b - a)) - {ESTILO.get(k)}: ruim.append((k, 'números', a - b, b - a))
    ok(not falta, 'todos os nomes entre “ ” existem', falta); ok(not ruim, 'páginas sem português e com os mesmos números', ruim)
    ok(all(w.tabs.tabText(i) in H.FIRST for i in range(w.tabs.count())), 'há página para cada separador')
    w.tabs.setCurrentIndex(0); w.help_b.click(); app.processEvents(); ok(w.help_d.isVisible() and H.PAGES[w.help_d.key][0] == 'Assembly', '«?» abre a página')
    ver(w.help_d, 'explicações')
    if img: w.help_d.grab().save(f'{img}/ajuda.png')
    C = w.p_flow.pal; C.setCurrentIndex(3); w.p_flow._palette() if hasattr(w.p_flow, '_palette') else None; ok(w.st.d.get('flow/palette', '') == I.original(C.currentText()) and I.original(C.currentText()) != C.currentText() or C.currentText() in ('Viridis', 'Inferno'), 'paleta guardada em português', w.st.d.get('flow/palette'))
# um cálculo de CFD verdadeiro, com todos os textos do resultado
if hasattr(w, 'p_cfd') and 'cfd' in sys.argv:
    C = w.p_cfd; w.tabs.setCurrentWidget(C); C.level.setCurrentIndex(0); C.run()
    for q in range(3): wait(1.5, 300)
    ok(C.res is not None, 'CFD calculou', C.res and (C.res.cl, C.res.cd, C.res.note)); ver(C, 'resultado do CFD'); cortado('resultado do CFD')
    if img: w.grab().save(f'{img}/cfd.png')
    ok(not mau, 'resultado do CFD sem português', mau)
# trocar de língua
saiu = []; w._relaunch = lambda: saiu.append(1)
M.QMessageBox.exec = lambda b: [x for x in b.buttons() if x.text() == 'Restart now'][0].click()
ok([a.text() for a in w.lang_g.actions() if a.isChecked()] == ['English'], 'menu mostra English')
w.dirty = False; w.set_language('pt'); app.processEvents(); ok(saiu == [1] and w.st.d['lang'] == 'pt' and not w.isVisible(), 'trocar de língua guarda e reabre')
ok(not errs, 'sem exceções', errs[:3]); print('FALHAS:', falhas); sys.stdout.flush(); sys.exit(bool(falhas))
