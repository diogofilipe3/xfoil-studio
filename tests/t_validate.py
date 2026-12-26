# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
"""Valida a aplicação contra (a) o xfoil.exe usado à mão e (b) polares de referência do Drela."""
import sys,os,subprocess,tempfile; sys.path.insert(0,'app')
from xfoilstudio.engine import *
RUNS=os.environ["XFOIL_RUNS"].rstrip("/\\")+"/"   # pasta "runs" do código-fonte do XFOIL
e=Engine()
# (a) guião manual, tal como um utilizador escreveria na consola
wd=tempfile.mkdtemp()
manual="PLOP\nG\n\nNACA 2412\nOPER\nVISC 5e5\nITER 100\nPACC\nman.txt\n\n"+"".join(f"ALFA {a}\n" for a in range(0,13))+"\n\nQUIT\n"
subprocess.run([e.exe],input=manual.encode(),cwd=wd,stdout=subprocess.DEVNULL,creationflags=NO_WINDOW)
_,m=parse_polar(open(wd+'/man.txt').read())
_,p,miss=e.polar(Design(Source('naca','2412','NACA 2412')),Conditions(re=5e5),0,12,1)
print('manual vs app, NACA 2412: pontos',len(m['alpha']),len(p['alpha']))
for k in ('alpha','cl','cd','cdp','cm','xtr_top','xtr_bot'): print('  max |dif|',k, np.abs(m[k]-p[k]).max())
# (b) Eppler 387, Re 1e5, referência do Drela (XFOIL 6.90)
for fn,n in (('e387_09.100',9),('e387_11.100',11)):
    h,ref=parse_polar(open(RUNS+fn).read()); print(fn,h,len(ref['alpha']))
    name,xy=read_airfoil(RUNS+'e387.dat')
    _,p,miss=e.polar(Design(Source('file','',name,xy.tolist())),Conditions(re=h['re'],ncrit=h['ncrit'],xtr_top=h['xtr_top'],xtr_bot=h['xtr_bot']),-2,10,1)
    for i,a in enumerate(p['alpha']):
        j=np.where(np.abs(ref['alpha']-a)<.01)[0]
        if len(j): j=j[0]; print(f"  a={a:5.1f}  CL {p['cl'][i]:.4f}/{ref['cl'][j]:.4f}  CD {p['cd'][i]:.5f}/{ref['cd'][j]:.5f}  Xtr {p['xtr_top'][i]:.3f}/{ref['xtr_top'][j]:.3f}")
    print('  em falta',miss)
