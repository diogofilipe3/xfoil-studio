# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 diogofilipe3
import sys,time,glob,os; sys.path.insert(0,'app')
from xfoilstudio.engine import *
e=Engine()
d=Design(); t=time.time(); G=e.geometry(d); print('geo %.2fs'%(time.time()-t), {k:v for k,v in G['params'].items() if np.isscalar(v)}, G['bend'])
c=Conditions()
t=time.time(); r=e.point(d,c,'ALFA',4,probes=[(0.5,0.3)]); print('pt %.2f'%(time.time()-t),{k:v for k,v in r.items() if k not in('output','cp','bl','cp_inv')}, r['cp'].shape,r['bl'].shape,{k:[a.shape for a in v] for k,v in r['vplo'].items()},r['cp_inv'].shape)
r=e.point(d,c,'CL',0.8); print(r['cl'],r['alpha'])
r=e.point(d,Conditions(viscous=False),'ALFA',4); print({k:v for k,v in r.items() if k not in('output','cp')})
t=time.time(); h,p,m=e.polar(d,c,-8,18,.5); print('polar %.1f'%(time.time()-t),h,len(p['alpha']),'missing',m); print(polar_summary(p))
def T(name,ops,src=None):
    dd=Design(src or Source(),ops)
    try:
        G=e.geometry(dd); q=G['params']; print(f"{name:10s} t={q['thickness']:.4f}@{q['x_thickness']:.3f} c={q['camber']:.4f}@{q['x_camber']:.3f} gap={q['te_gap']:.4f} n={q['n']} chord={q['chord']:.4f}")
        return dd,G
    except Exception as x: print(name,'ERR',x); print(e.last['output'][-1500:])
T('base',[])
T('tset',[dict(type='tset',t=.10,c=.02)])
T('tset999',[dict(type='tset',t=999,c=0)])
T('tfac',[dict(type='tfac',t=1.2,c=.5)])
T('high',[dict(type='high',t=.4,c=.5)])
T('lera',[dict(type='lera',f=2,d=.2)])
T('tgap',[dict(type='tgap',gap=.01,d=.5)])
dd,_=T('flap',[dict(type='flap',x=.75,yt=.5,deg=10)])
r=e.point(dd,c,'ALFA',2); print({k:v for k,v in r.items() if 'hinge' in k or k=='cl'})
h,p,m=e.polar(dd,c,0,3,1); print(p.keys(),p.get('chinge'))
T('adeg',[dict(type='adeg',deg=3)]); T('dero',[dict(type='adeg',deg=3),dict(type='dero')])
T('scal',[dict(type='scal',x=.5,y=.5)]); T('unit',[dict(type='scal',x=.5,y=.5),dict(type='unit')])
T('tran',[dict(type='tran',dx=.1,dy=-.05)]); T('lins',[dict(type='lins',x1=0,f1=1,x2=1,f2=2)])
T('cadd',[dict(type='cadd',angle=5,spline=1)]); 
T('camber',[dict(type='tset',t=999,c=0),dict(type='camber',points=[(0,0),(.4,.05),(1,0)])])
T('loading',[dict(type='tset',t=999,c=0),dict(type='loading',points=[(0,.5),(.8,.5),(.8,.5),(1,0)])])
n12=e.geometry(Design(Source('naca','0012','NACA 0012')))['xy']
T('blend',[dict(type='blend',coords=n12.tolist(),frac=.5,name='x')])
T('coords',[dict(type='coords',coords=n12.tolist())])
q=e.qspec(d,4); print('q',q.shape,q[0],q[-1],q[:,1].min(),q[:,1].max())
_,G2=T('inverse',[dict(type='inverse',alpha=4,q=q.tolist())])
