# Current-limit loop and anti-windup clamp loop. Now: fixed I_LIM = V_LIM / 10 ohm = 220 mA (no R_ADJ, R_CP1/R_CP2 1k/1k).
# The R_ADJ 10k + DAC rows are the previous design, kept for comparison. Run: python3 ilim_adj.py
import itertools, numpy as np
import ilim_ds as m
from ilim_ds import IL, lg, marg, zo, A, F, TWO_PI
from mna import Ckt
_orig = m.build_il
def build2(p, brk='u302'):
    c = _orig(p, brk)
    if p.get('r_adj'):
        c.R('INT', 'VADJ', p['r_adj']); c.L('VADJ', '0', p.get('l_tr', 150e-9), p.get('zdac', 0.085))  # DAC Zo + 15 cm trace
        c.C('VADJ', '0', p.get('c_tr', 18e-12))
    return c
m.build_il = build2
LOADS=[(0.05,0,0),(1,0,0),(10,0,0),(20,0,0),(0.05,10e-6,0.005),(10,10e-6,0.005),(10,100e-9,0.005),(1e6,10e-6,0.005),(1e6,1e-6,100)]
def worst(**kw):
    w=None; rows=[]
    for (rl,cl,esr),lc,rd,k in itertools.product(LOADS,(0.1e-6,3e-6),(25,100,1000),(0.5,2)):
        p=dict(IL); p.update(r_int=2.2e3,ina_p2=4e6,ina_zo=40e-6); p.update(kw); p.update(r_load=rl,c_load=cl,esr_load=esr,l_cab=lc,rd=rd,zo_k=k)
        for brk in ('ina','u302'):
            pm,fc,mm=marg(lg(p,brk)); rows.append((mm,pm,fc,brk,rl,cl,lc,rd,k))
    rows.sort(); return rows[0], min(r[1] for r in rows if r[3]=='ina'), [r for r in rows if r[3]=='ina' and r[4]==0.05 and r[5]==0 and r[6]==0.1e-6 and r[7]==100 and r[8]==2][0]
print('== current-limit loop (limiting state) ==')
for t,kw in [('now: fixed 220 mA, no R_ADJ',{}),('previous: R_ADJ 10k to DAC',dict(r_adj=10e3)),('previous: R_ADJ, 30 cm trace',dict(r_adj=10e3,l_tr=300e-9,c_tr=36e-12))]:
    w,pmmin,sh=worst(**kw)
    print(f'{t:26s} min|1+L|={w[0]:.3f} ({w[3]} RL={w[4]} CL={w[5]} L={w[6]} rd={w[7]} k={w[8]})  outer-loop PM min={pmmin:.1f}  short 0.05ohm PM={sh[1]:.1f} fc={sh[2]/1e3:.1f}k')

# ---- U302 own loop in normal state: anti-windup clamp conducting ----
def clamp_T(r306,r307,rd,k,r_adj,cd=2e-12,cin=5e-12):
    T=[]
    for f in F:
        c=Ckt(); c.V('X7',1.0); zo(c,'X7','ILIM',k,'b')
        c.R('ILIM','RI1',2.2e3); c.C('RI1','INT',10e-9)          # R_I + C_I
        c.R('ILIM','CLP',r306); c.R('CLP','0',r307)                # clamp divider
        c.R('CLP','INT',rd); c.C('CLP','INT',cd)                    # D302 on (small signal)
        c.R('INT','IMO',10e3); c.R('IMO','0',0.3)                   # R3 to INA181 out (low Z)
        if r_adj: c.R('INT','VA',r_adj); c.R('VA','0',0.085)        # R_ADJ to DAC
        c.C('INT','0',cin)
        c.R('ILIM','0',1e6)
        v=c.solve(f); T.append(A(1j*TWO_PI*f,dict(gbw=8.6e6))*v('INT'))
    return np.array(T)
print('== U302 clamp loop (normal state, D302 on) ==')
for t,(r306,r307,radj) in [('now 1k/1k, no R_ADJ',(1e3,1e3,0)),('alt 1.5k/1.5k, no R_ADJ',(1.5e3,1.5e3,0)),('alt 2k/2k, no R_ADJ',(2e3,2e3,0)),('previous 1.8k/1k + R_ADJ',(1.8e3,1e3,10e3))]:
    res=[]
    for rd in (100,1e3,1e4,1e5,1e6):
        for k in (0.5,1,2):
            pm,fc,mm=marg(clamp_T(r306,r307,rd,k,radj)); res.append((mm,pm,fc,rd,k))
    res.sort(); w=res[0]; pmw=min(r[1] for r in res)
    print(f'{t:28s} min|1+L|={w[0]:.3f} PM min={pmw:.1f} (worst |1+L| at rd={w[3]:g} zo_k={w[4]}, fc={w[2]/1e6:.2f} MHz)')
    for rd in (100,1e4,1e6):
        pm,fc,mm=marg(clamp_T(r306,r307,rd,1,radj)); print(f'    rd={rd:>8g}: PM={pm:6.1f} fc={fc/1e6:5.2f} MHz |1+L|min={mm:.3f}')
