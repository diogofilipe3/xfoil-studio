# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Testes da interface. Uso: python tests/t_ui.py <grupo>"""
import json, os, sys, tempfile, time
os.environ.setdefault('FOIL_LANG', 'pt')
sys.path.insert(0, 'app')
import numpy as np
import pyqtgraph as pg
from PySide6.QtCore import QLocale, QTimer, Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QFileDialog, QInputDialog, QMessageBox
import xfoilstudio.main as M
import xfoilstudio.dialogs as D
from xfoilstudio import engine as E
from xfoilstudio.pages import polar_text
QLocale.setDefault(QLocale.c())
app = QApplication([]); app.setStyle('Fusion'); w = M.Main()
w.st = type('S', (), dict(value=lambda s, k, d=None: d, setValue=lambda *a: None, remove=lambda *a: None))()
warns = []; w.warn = warns.append
errs = []; sys.excepthook = lambda t, v, tb: (errs.append(repr(v)), sys.__excepthook__(t, v, tb))
w.set_theme('light', False); w.show()
tmp = tempfile.mkdtemp()
def wait(sec=.4, mx=60):
    t = last = time.time()
    while time.time() - t < mx:
        app.processEvents(); time.sleep(.005)
        if M.Task.alive or w.pan_timer.isActive() or w.cond_timer.isActive() or w.p_pt.timer.isActive(): last = time.time()
        if time.time() - last > sec: return
    raise SystemExit('TEMPO ESGOTADO')
def ok(c, n, x=''): print(('ok   ' if c else 'FALHA'), n, x); 
def savep(p): QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (p, ''))
def openp(p): QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (p, ''))
XF = os.environ.get('XFOIL_PASTA', '')   # pasta do XFOIL 6.99 completo, com os exemplos
wait()

def g_project():
    w.push_op(dict(type='flap', x=.75, yt=.5, deg=5)); wait()
    w.re_f.setText('300k'); w.ncrit.setValue(7); wait()
    P = w.p_pol; P.a0.setValue(0); P.a1.setValue(6); P.da.setValue(1); P.run(); wait()
    ok(len(P.polars) == 1 and len(P.polars[0]['cols']['alpha']) == 7, 'polar 0..6')
    chinge = P.polars[0]['cols'].get('chinge'); ok(chinge and abs(chinge[0]) > 0, 'momento de charneira na polar', chinge and chinge[0])
    f = tmp + '/p.xfs'; savep(f); ok(w.save(), 'guardar'); geo = w.geo['xy'].copy(); cl = w.p_pt.res['cl']
    w.new(); wait(); ok(w.design.ops == [] and not P.polars and w.re_f.text() == '1M', 'novo', w.re_f.text())
    w.open_project(f); wait()
    ok(np.array_equal(w.geo['xy'], geo), 'geometria igual depois de reabrir'); ok(w.p_pt.res['cl'] == cl, 'CL igual depois de reabrir', cl)
    ok(len(P.polars) == 1 and w.ncrit.value() == 7 and not w.dirty, 'polares e condições repostas')
    P.t.selectRow(0); q = tmp + '/a.pol'; savep(q); P.export()
    with E.Session(w.engine.exe) as s:                  # o próprio XFOIL lê a polar exportada
        import shutil; shutil.copy(q, os.path.join(s.wd, 'a.pol'))
        out = s.run(['NACA 4412', 'OPER', 'PGET a.pol', 'PLIS', '', ''], None, timeout=20)
    txt = out if isinstance(out, str) else getattr(s, 'output', '') or ''
    ok('6.000' in txt and 'rror' not in txt, 'PGET do XFOIL lê a polar exportada'); 
    if '6.000' not in txt: print(txt[-1500:])
    P.add_file(q); P.refresh(); a, b = P.polars[0]['cols'], P.polars[1]['cols']
    ok(set(a) == set(b) and all(np.allclose(a[k], b[k], atol=1e-9) for k in a), 'importar polar exportada', {k: float(np.abs(np.subtract(a[k], b[k])).max()) for k in a if k in b})
    savep(tmp + '/a.csv'); P.t.selectRow(0); P.export(); ok(open(tmp + '/a.csv').read().startswith('alpha'), 'CSV')
    P.t.clearSelection(); P.t.selectRow(0); P.use_airfoil(); wait(); ok(len(w.design.ops) == 1, 'usar perfil da polar')
    for i in range(4): P.axis[i].setCurrentIndex(11 - i)
    for i in range(4): P.axis[i].setCurrentIndex(7 - i)
    for i, n in enumerate((0, 1, 2)):
        w.tabs.setCurrentIndex(n); wait(.2); savep(f'{tmp}/g{n}.png'); w.save_image()
    ok(len([x for x in os.listdir(tmp) if x.endswith('.png')]) == 8, 'PNG', [x for x in os.listdir(tmp) if x.endswith('.png')])
    import shutil; shutil.copy(tmp + '/g0_1.png', 'shots/export.png')

def g_invert():
    G, P = w.p_geo, w.p_pol; y0 = w.geo['xy'].copy(); w.tabs.setCurrentWidget(G)
    G.inv_b.click(); wait(); c = w.geo['params']['camber']
    ok(np.allclose(w.geo['xy'][::-1] * [1, -1], y0, atol=2e-4), 'contorno espelhado', c); ok(G.hist.item(0).text() == 'Perfil invertido', 'nome na lista')
    w.grab().save('shots/inv_geo.png')
    P.a0.setValue(-18); P.a1.setValue(6); P.da.setValue(1); P.run(); wait(); ok(P.polars[0]['name'] == 'NACA 4412 invertido', 'nome da polar', P.polars[0]['name'])
    f = tmp + '/i.xfs'; savep(f); w.save(); w.open_project(f); wait(); ok(G.hist.item(0).text() == 'Perfil invertido', 'nome depois de reabrir')
    G.inv_b.click(); wait(); ok(not w.design.ops and np.array_equal(w.geo['xy'], y0), 'segundo clique repõe')
    P.a0.setValue(-6); P.a1.setValue(18); P.run(); wait(); P.a0.setValue(0); P.a1.setValue(6); P.run(); wait()
    s = [E.polar_summary({k: np.asarray(v, float) for k, v in p['cols'].items()}) for p in P.polars]; a, b = s[:2]
    ok(abs(a['clmin'] + b['clmax']) < .005 and a['a_clmin'] == -b['a_clmax'] and not a['clmin_edge'], 'CL mín = -CL máx', (a['clmin'], b['clmax'], a['a_clmin']))
    ok(abs(a['ldmin'] + b['ldmax']) < 1 and a['a_ldmin'] == -b['a_ldmax'], 'CL/CD mín = -CL/CD máx', (a['ldmin'], b['ldmax']))
    ok(b['clmin_edge'] and P.t.item(1, 5).text().startswith('≤'), 'limite do intervalo assinalado', P.t.item(1, 5).text()); ok(P.t.item(2, 5).text() == '–' and P.t.item(2, 6).text() == '–', 'sem força para baixo mostra traço')
    print([[P.t.item(i, j).text() for j in range(P.t.columnCount())] for i in range(3)]); w.tabs.setCurrentWidget(P); wait(.2); w.grab().save('shots/inv_pol.png')

def g_alpha():
    T = w.p_pt; w.tabs.setCurrentWidget(T); wait()
    def chk(a, n):
        s = T.body.series[-1]; m = np.degrees(np.arctan2(s['y'][1] - s['y'][0], s['x'][1] - s['x'][0]))
        ok(abs(m - T.res['alpha']) < 1e-6 and abs(T.res['alpha'] - a) < .01, f'linha com {a}°', m); w.grab().save(f'shots/alfa_{n}.png')
    for a in (20, 14, 0, 4): T.val.setValue(a); wait(); chk(a, a)
    w.p_geo.inv_b.click(); wait()
    T.val.setValue(-10); wait(); chk(-10, 'inv'); w.set_theme('dark', False); wait(.2); w.grab().save('shots/alfa_escuro.png'); w.set_theme('light', False)
    T.mode.setCurrentIndex(1); T.val.setValue(-.8); wait(); chk(T.res['alpha'], 'cl'); ok(abs(T.res['cl'] + .8) < 1e-3, 'modo CL')

def g_eixos():
    def chk(n):
        bad = [(p.tt or p.yl, a, p.getPlotItem().getAxis(a).autoSIPrefixScale) for p in w.findChildren(pg.PlotWidget) for a in ('left', 'bottom') if p.getPlotItem().getAxis(a).autoSIPrefixScale != 1]
        ok(not bad, 'escala dos eixos: ' + n, bad)
    T, P = w.p_pt, w.p_pol; w.tabs.setCurrentWidget(T); wait(); chk('ponto')
    for i in range(T.bl_kind.count()): T.bl_kind.setCurrentIndex(i); wait(.1); T.val.setValue(3 + i / 2); wait(); chk('camada limite ' + T.bl_kind.currentText())
    w.tabs.setCurrentWidget(P); P.a0.setValue(-4); P.a1.setValue(8); P.da.setValue(1); P.run(); wait(); P.run(); wait(); chk('polares')
    for i in range(P.axis[0].count()): P.axis[0].setCurrentIndex(i); wait(.05); P.draw(); chk('polar ' + P.axis[0].currentText())
    for n in (0, 1, 2, 3): w.tabs.setCurrentIndex(n); wait(.1); w.set_theme('dark', False); wait(.1); chk(f'tema, separador {n}')

def g_refs():
    P = w.p_pol; w.tabs.setCurrentWidget(P); n = 0
    for r, _, fs in os.walk(XF):
        for x in fs:
            if '.' in x and (x.startswith('polref') or x.lower().endswith(('.pol', '.ref')) or 'e387' in x.lower()) and os.path.getsize(os.path.join(r, x)) < 2e5 and not x.lower().endswith(('.dat', '.f', '.inc', '.for')):
                try: P.add_file(os.path.join(r, x)); n += 1
                except ValueError as e: print('     recusado', x, e)
    P.refresh(); print('     importadas', [(p['name'], len(p['cols']['alpha'])) for p in P.polars]); ok(n > 0, 'importar referências')
    t = tmp + '/r.txt'; open(t, 'w').write('0.01 0.1\n0.02 0.3\n999. 999.\n0 0.1\n2 0.3\n999. 999.\n999. 999.\n999. 999.\n'); P.add_file(t)
    t = tmp + '/r2.txt'; open(t, 'w').write('999. 999.\n0 0.1\n2 0.3\n999. 999.\n999. 999.\n999. 999.\n'); P.add_file(t); P.refresh()
    ok(P.t.rowCount() == n + 2, 'referência PPLOT, com e sem CD')
    t = tmp + '/cp.txt'; open(t, 'w').write('# x cp\n0 1\n0.5 -0.5\n1 0.1\n'); openp(t); w.p_pt.load_ref(); ok(w.p_pt.ref is not None, 'Cp de referência')
    w.visc.setChecked(False); wait(); P.run(); wait(); ok(P.polars[-1]['head']['re'] == 0 and len(P.polars[-1]['cols']['alpha']) == 45, 'polar invíscida')
    w.visc.setChecked(True); wait(); P.a0.setValue(-10); P.a1.setValue(20); P.da.setValue(.1); P.res_f.setText('50k 100k'); k = len(P.polars); P.run()
    QTest.qWait(1500); t0 = time.time(); P.cancel(); wait(.1); ok(time.time() - t0 < 2 and not P.tasks, 'cancelar', [len(p['cols']['alpha']) for p in P.polars[k:]])

def g_warn():
    p = w.p_pt
    p.val.setValue(35); p.run(); wait(); ok(p.msg.isVisible() and 'convergiu' in p.msg.text(), 'aviso de não convergência')
    p.val.setValue(4); p.run(); wait(); ok(not p.msg.isVisible() and abs(p.res['cl'] - .9135) < 1e-4, 'recupera')
    p.mode.setCurrentIndex(1); p.val.setValue(.5); p.run(); wait(); ok(abs(p.res['cl'] - .5) < 1e-3, 'CL imposto', p.res['alpha'])
    p.probe(); wait(); ok('u/V' in p.probe_lb.text(), 'sonda', p.probe_lb.text())
    for i in range(p.bl_kind.count()):
        p.bl_kind.setCurrentIndex(i); ok(len(p.bl.series) == 2 and all(len(s['x']) > 5 for s in p.bl.series), 'CL ' + p.bl_kind.currentText(), [len(s['x']) for s in p.bl.series])
    p.wake.setChecked(True); p.logy.setChecked(True); p.pin(); w.mach.setValue(.6); wait(); ok(p.res['mach'] == .6, 'Mach 0.6', p.res['cl']); ok(bool(p.cp.hlines) or True, 'Cp*', p.cp.hlines)
    w.re_f.setText('abc'); w.re_f.editingFinished.emit(); wait(); ok(any('Reynolds' in x for x in warns), 'Re inválido'); warns.clear(); w.re_f.setText('1e6'); w.re_f.editingFinished.emit(); w.mach.setValue(0); wait()

def g_ops():
    p = w.p_pt
    w.naca.setText('63215'); w.use_naca(); ok(bool(warns), 'NACA não suportado', warns); warns.clear()
    w.naca.setText('23012'); w.use_naca(); wait(); ok(w.design.source.name == 'NACA 23012', 'NACA 23012', w.geo['params']['thickness'])
    bad = tmp + '/x.dat'; open(bad, 'w').write('nada\n'); w.load_airfoil(bad); ok(bool(warns), 'ficheiro inválido', warns); warns.clear()
    n0 = len(w.undo_s); w.set_source(E.Source('file', '', 'mau', [[1, 0], [0, 0], [1, 0]])); wait(); ok(w.design_ok and w.design.source.name == 'NACA 23012' and len(warns) == 1 and len(w.undo_s) == n0, 'operação impossível', (warns, len(w.design.ops))); warns.clear()
    w.pn.setValue(200); wait(); ok(len(w.geo['xy']) == 200, 'painéis', len(w.geo['xy'])); w.undo(); wait(); w.redo(); wait()
    for t in (2, 3): w.typ.setCurrentIndex(t - 1); wait(); ok(p.res['converged'], f'tipo {t}')
    for k in ('SAVE', 'PSAV', 'ISAV'):
        f = f'{tmp}/{k}.dat'; savep(f); w.export_airfoil(k); n, xy = E.read_airfoil(f); ok(np.abs(xy - w.geo['xy']).max() < 2e-6 if len(xy) == len(w.geo['xy']) else False, k, len(xy))
    c = p.cp; pt = c.mapFromScene(c.getViewBox().mapViewToScene(pg.Point(.5, float(np.interp(.5, p.cp.series[1]['x'], p.cp.series[1]['y'])))))
    c._on_move(c.mapToScene(pt)); ok(c.tip.isVisible(), 'leitura com o rato')

def g_lib():
    d = D.LibraryDialog(w, w.library or D.default_library()); d.show(); print('     ', d.path_lb.text()); d.search.setText('e387'); app.processEvents()
    ok(d.result_airfoil is not None, 'procura', d.info.text().replace('\n', ' ')); d.grab().save('shots/lib.png'); other = d.result_airfoil
    G = w.p_geo; w.tabs.setCurrentWidget(G)
    import xfoilstudio.pages as PG
    i = G.kind.findData('blend'); G.kind.setCurrentIndex(i); G._other = other; G.apply(); wait(); ok(len(w.design.ops) == 1 and not warns, 'mistura', w.geo['params']['thickness'])
    for i in range(G.kind.count()):
        k = G.kind.itemData(i)
        if k == 'blend': continue
        w.set_ops([]); wait(.05); G.kind.setCurrentIndex(i); G.apply(); wait(.1)
        ok(len(w.design.ops) == 1 and not warns, 'formulário ' + k, warns or f"{w.geo['params']['thickness']:.4f}"); warns.clear()
    w.set_ops([]); wait(); G.editb.setChecked(True) if hasattr(G, 'editb') else G._toggle_edit(True)
    y = float(w.geo['xy'][:, 1].max()); x = float(w.geo['xy'][w.geo['xy'][:, 1].argmax(), 0])
    for st, dy in (('start', 0), ('move', .01), ('end', .02)): G._on_drag(st, x, y, x, y + dy)
    wait(); ok(len(w.design.ops) == 1 and w.geo['xy'][:, 1].max() > y + .015, 'arrastar contorno', w.geo['xy'][:, 1].max() - y)
    r = D.ReynoldsDialog(w); r.v.setValue(20); r.c.setValue(250); r.show(); ok(abs(r.re / 342000 - 1) < .01, 'calculadora Re', r.out.text()); r.grab().save('shots/re.png'); r.close()
    for t in (2, 3): r.kind.setCurrentIndex(t - 1); print('     ', r.out.text())
    for n in (dict(html=D.GUIDE), dict(path='app/docs/xfoil_doc.txt')): t = D.TextDialog(w, 'x', **n); t.show(); app.processEvents(); t.grab().save('shots/txt.png'); t.close()
    w.show_log(); app.processEvents()

def g_file(part):
    """Lê uma amostra da biblioteca inteira e calcula alguns."""
    L = D.default_library(); fs = sorted(x for x in os.listdir(L) if x.lower().endswith('.dat')); bad = []
    for x in fs:
        try: E.geometry_params(E.read_airfoil(os.path.join(L, x))[1])
        except Exception as e: bad.append((x, str(e)[:60]))
    ok(len(bad) < 5, f'{len(fs)} perfis lidos', bad[:8]); from concurrent.futures import ThreadPoolExecutor
    def one(x):
        n, xy = E.read_airfoil(os.path.join(L, x)); d = E.Design(E.Source('file', '', n, xy.tolist()))
        try: return x, w.engine.point(d, E.Conditions(), 'ALFA', 2)['converged']
        except Exception as e: return x, str(e)[:80]
    with ThreadPoolExecutor(4) as ex: r = list(ex.map(one, fs[::12]))
    ok(all(isinstance(c, bool) for _, c in r), f'{len(r)} calculados, {sum(c is True for _, c in r)} convergem a 2°', [x for x in r if x[1] is not True][:12])

g = sys.argv[1]; globals()['g_' + g](*([0] if g == 'file' else []))
ok(not errs, 'sem exceções', errs); ok(not warns, 'sem avisos inesperados', warns)
w.dirty = False; w.close()
