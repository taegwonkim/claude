from loop import *
from mna import Ckt
def zo(c,a,b,k=1.0,tag=''):
    c.R(a,'Z1'+tag,2*k); c.R('Z1'+tag,'Z2'+tag,330*k); c.L('Z1'+tag,'Z2'+tag,150e-6*k); c.R(a,'Z3'+tag,130*k); c.C('Z3'+tag,'Z2'+tag,200e-12/k); c.L('Z2'+tag,b,1e-6*k)
def hina(s,p): return 1/(1+s/(TWO_PI*p['ina181_bw']))/(1+s/(TWO_PI*p.get('ina_p2',1e12)))
def zi(c,a,b,p):
    if p.get('ina_zo'): c.R(a,'ZI1',0.3); c.L('ZI1',b,p['ina_zo']); c.R('ZI1',b,250)
    else: c.R(a,b,1e-3)
def A(s,p): return opa189(s,p['gbw'],p2=p.get('p2',25e6),p3=p.get('p3',40e6))
def build_il(p,brk='u302'):
    c=Ckt()
    # U3 voltage loop amplifier, closed
    c.E('X3',lambda s:A(s,p),[('DAC',1),('FB',-1)]); zo(c,'X3','DRV',p['zo_k'],'a')
    c.R('DRV','BI0',p['rin']); c.C('DRV','BI0',p['cff']); c.R('BI0','BUF_IN',100)
    c.C('BUF_IN','0',p['cin']); c.R('BUF_IN','0',p['rin_buf'])
    c.E('Y',lambda s:p['av']/(1+s/(TWO_PI*p['buf_bw'])),[('BUF_IN',1)]); c.R('Y','CS_HI',p['ro_buf']); c.R('CS_HI','P',0.5)
    c.C('P','0',p['c_tvs']); c.R('P','0',10e3); c.R('P','0',25e3)
    c.R('P','HF1',p['r_hf']); c.C('HF1','FB',p['c_hf']); c.C('DRV','FB',p['cc'])
    c.R('P','FO',p['r_f1']); c.L('FO','LD',p['l_cab'],p['r_cab']); c.R('LD','0',p['r_load'])
    if p['c_load']: c.C('LD','0',p['c_load'],p['esr_load'])
    c.R('FO','LD',1e3)
    c.R('LD','SPF',1e3); c.C('SPF','0',100e-12); c.C('SPF','SNF',1e-9); c.R('SNF','0',1e3); c.C('SNF','0',100e-12)
    c.E('VS',lambda s:1/(1+s/(TWO_PI*p['ina_bw'])),[('SPF',1),('SNF',-1)]); c.R('VS','FB',2.5e3); c.R('FB','0',10e3)
    # current limit path
    if brk=='ina': c.V('IMON',1.0)
    else: c.E('IMON',lambda s:20*hina(s,p),[('CS_HI',1),('P',-1)])
    zi(c,'IMON','IMO',p)
    c.R('IMO','INT',p['r303']); c.R('IMO','0',1e3+1e6)        # R304 to MCU ADC (light)
    if brk=='ina': c.E('X7',lambda s:A(s,p),[('INT',-1)])
    else: c.V('X7',1.0)
    zo(c,'X7','ILIM',p['zo_k'],'b')
    if p.get('r_int'): c.R('INT','RI1',p['r_int']); c.C('RI1','ILIM',p['c304'])
    else: c.C('INT','ILIM',p['c304'])
    c.R('ILIM','CL1',1e3); c.R('CL1','DAC',p['rd'])             # R203 + D201 small-signal resistance
    c.R('DAC','0',p.get('rdac',6.25e3)); c.C('DAC','0',1e-9)                  # DAC8830 Rout 6.25k (DAC code = AC ground), C203
    return c
F=np.logspace(1,8.3,360)
def lg(p,brk='u302'):
    c=build_il(p,brk)
    if brk=='u302': return np.array([A(1j*TWO_PI*f,p)*c.solve(f)('INT') for f in F])
    out=[]
    for f in F:
        v=c.solve(f); out.append(-20*hina(1j*TWO_PI*f,p)*(v('CS_HI')-v('P')))
    return np.array(out)
def marg(T):
    m=np.abs(T); ph=np.unwrap(np.angle(T))*180/np.pi
    i=np.where((m[:-1]>=1)&(m[1:]<1))[0]
    pm=min(180+ph[j] for j in i) if len(i) else float('nan')
    return pm, (F[i[-1]] if len(i) else 0), np.min(np.abs(1+T))
IL=dict(BASE); IL.update(r_hf=1e3,ina181_bw=350e3,r303=10e3,c304=10e-9,rd=100,zo_k=1.0)
