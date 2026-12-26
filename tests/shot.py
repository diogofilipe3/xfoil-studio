# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Percorre a interface e guarda capturas."""
import sys,os,time; sys.path.insert(0,'app')
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QThreadPool
import xfoilstudio.main as M, pyqtgraph as pg
from PySide6.QtCore import QLocale
QLocale.setDefault(QLocale.c()); out=sys.argv[1]
app=QApplication([]); app.setStyle('Fusion'); w=M.Main(); w.st.clear=lambda:None
w.warn=lambda t:print('WARN:',t); w.set_theme(sys.argv[2] if len(sys.argv)>2 else 'light',False); w.show()
def wait(sec=.6,mx=60):
    t=time.time(); last=t
    while time.time()-t<mx:
        app.processEvents(); time.sleep(.01)
        if M.Task.alive or w.pan_timer.isActive() or w.cond_timer.isActive() or w.p_pt.timer.isActive(): last=time.time()
        if time.time()-last>sec: return
def shot(n): app.processEvents(); w.grab().save(f'{out}/{n}.png')
wait(); shot('1_ponto')
w.tabs.setCurrentWidget(w.p_pol); w.p_pol.res_f.setText('200k 500k 1M'); w.p_pol.run(); wait(); shot('2_polares')
w.tabs.setCurrentWidget(w.p_geo); w.push_op(dict(type='flap',x=.75,yt=.5,deg=10)); wait(); w.p_geo.nodes.setChecked(True); shot('3_geo')
w.undo(); wait(); w.tabs.setCurrentWidget(w.p_inv); wait()
p=w.p_inv; import numpy as np
i=int(np.argmin(abs(p.x-.3)+10*(p.q[:,1]<0))); x0,y0=p.x[i],p.q[i,1]
for st,dy in (('start',0),('move',.03),('end',.06)): p._on_drag(st,x0,y0,x0,y0+dy)
p.generate(); wait(); shot('4_inverso'); print(p.info.text())
w.tabs.setCurrentWidget(w.p_con); wait(2); w.p_con.send_airfoil(); w.p_con.send('BEND'); wait(1.5); shot('5_consola')
w.p_con.fetch_airfoil(); wait(1.5); print(w.design.source.name,w.design.source.kind,len(w.design.ops))
w.dirty=False; w.close()
