import numpy as np, sys
from mna import Ckt, TWO_PI
F=np.logspace(1,9,1600)
def opa189(s,gbw=8.6e6,a0=10**(170/20),p2=25e6,p3=40e6):
    # SBOS830I: AOL 170 dB, UGB 8 MHz (AV=1), phase ~60-70 deg at UGB, ~0 deg near 30 MHz (Fig 7-8)
    p1=gbw/a0; return a0/(1+s/(TWO_PI*p1))/(1+s/(TWO_PI*p2))/(1+s/(TWO_PI*p3))
def inah(s,p):
    if p.get('ina_f0'):
        w0=TWO_PI*p['ina_f0']; return 1/(1+s/(w0*p['ina_q'])+(s/w0)**2)
    return 1/(1+s/(TWO_PI*p['ina_bw']))
def build(p,closed=False):
    c=Ckt()
    if closed:
        c.V('DAC',1.0); c.E('X',lambda s:opa189(s,p['gbw'],p2=p.get('p2',25e6),p3=p.get('p3',40e6)),[('DAC',1),('FB',-1)])
    else: c.V('X',1.0)                       # loop broken at U3 internal gain stage
    if p.get('zo_model'):
        k=p.get('zo_k',1.0)   # fit of SBOS830I Fig 7-25: 2 ohm LF, ~300 ohm 0.3-1 MHz, ~120 ohm @5 MHz, ~300 ohm @50 MHz
        c.R('X','Z1',2*k); c.R('Z1','Z2',330*k); c.L('Z1','Z2',150e-6*k); c.R('X','Z3',130*k); c.C('Z3','Z2',200e-12/k); c.L('Z2','DRV',1e-6*k)
    else: c.R('X','DRV',p['ro_op'])
    # output buffer input network
    if p['rin2']: c.R('DRV','BI0',p['rin']); c.C('DRV','BI0',p['cff']) if p['cff'] else None; c.R('BI0','BUF_IN',p['rin2'])
    else:
        c.R('DRV','BUF_IN',p['rin'])
        if p['cff']: c.C('DRV','BUF_IN',p['cff'])
    c.C('BUF_IN','0',p['cin']); c.R('BUF_IN','0',p['rin_buf'])
    bw=p['buf_bw']; c.E('Y',lambda s,bw=bw:p['av']/(1+s/(TWO_PI*bw)),[('BUF_IN',1)])
    c.R('Y','CS_HI',p['ro_buf']); c.R('CS_HI','P',0.5)
    # node P parts
    c.C('P','0',p['c_tvs']); c.R('P','0',10e3); c.R('P','0',25e3)
    if p['c_hf']:
        if p.get('r_hf'): c.R('P','HF1',p['r_hf']); c.C('HF1','FB',p['c_hf'])
        else: c.C('P','FB',p['c_hf'])
    if p['cc']:
        if p.get('r_cc'): c.R('DRV','CC1',p['r_cc']); c.C('CC1','FB',p['cc'])
        else: c.C('DRV','FB',p['cc'])
    c.R('P','FO',p['r_f1'])
    if p['c_out']: c.C('FO','0',p['c_out'],0.01)
    # cable and load (return lumped into forward path)
    c.L('FO','LD',p['l_cab'],p['r_cab'])
    c.R('LD','0',p['r_load'])
    if p['c_load']: c.C('LD','0',p['c_load'],p['esr_load'])
    c.R('FO','LD',1e3)                 # R_SL+ local fallback (sense pair joins at load)
    # sense filter into INA188 (S- = ground)
    c.R('LD','SPF',1e3); c.C('SPF','0',100e-12); c.C('SPF','SNF',1e-9); c.R('SNF','0',1e3); c.C('SNF','0',100e-12)
    c.E('VS',lambda s:inah(s,p),[('SPF',1),('SNF',-1)])
    c.R('VS','FB',2.5e3); c.R('FB','0',10e3)
    return c
def loopgain(p,F=F):
    c=build(p); T=[]
    for f in F:
        v=c.solve(f); T.append(opa189(1j*TWO_PI*f,p['gbw'],p2=p.get('p2',25e6),p3=p.get('p3',40e6))*v('FB'))   # L = A*V(FB)/Vtest
    return np.array(T)
def margins(T,F=F):
    m=np.abs(T); ph=np.unwrap(np.angle(T))*180/np.pi
    i=np.where((m[:-1]>=1)&(m[1:]<1))[0]
    res={}
    if len(i):
        k=i[-1]; res['fc']=F[k]; res['pm']=180+ph[k]
        # all crossings, worst pm
        res['pm_min']=min(180+ph[j] for j in i); res['n_cross']=len(i)
    j=np.where(np.diff(np.sign(ph+180))!=0)[0]
    res['gm']=min([-20*np.log10(m[x]) for x in j if F[x]>(res.get('fc',0)*0.5)],default=None)
    return res
BASE=dict(ro_op=100,rin=2.2e3,cff=2.2e-9,rin2=0,cin=3.5e-12,rin_buf=250e3,buf_bw=110e6,av=0.99,ro_buf=5,
          c_tvs=1.5e-9,c_hf=1e-9,cc=1e-9,r_f1=0.5,c_out=0,l_cab=1e-6,r_cab=0.1,r_load=25,c_load=0,esr_load=0.005,
          ina_bw=600e3,gbw=8.6e6,zo_model=True)
