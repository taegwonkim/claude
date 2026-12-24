import numpy as np
# OPA388 model from SBOS777D: GBW 10 MHz, AOL 148 dB, Zo fig 6-25 (≈0.02 Ω dc, +20 dB/dec 1k–100k, ≈120–200 Ω above 1 MHz)
f=np.logspace(1,8.5,30000); s=2j*np.pi*f
A0=10**(148/20); GBW=10e6; p1=GBW/A0; p2=16e6          # p2 chosen so CL=10 pF gives ~17 % overshoot (fig 6-26)
A=A0/((1+s/(2*np.pi*p1))*(1+s/(2*np.pi*p2)))
L=48e-6; Zo=0.02+(s*L*130)/(s*L+130)
def pm(Zl):
    T=A*Zl/(Zo+Zl)
    i=np.argmin(abs(abs(T)-1)); ph=180+np.degrees(np.angle(T[i])); return f[i],(ph-360 if ph>180 else ph)
Rnet=100e3/16   # 8 networks x2 legs, approx load to AGND/AC
for name,C,R in [('C 30 pF only',30e-12,0),('C 1 nF',1e-9,0),('C 1 uF direct (now)',1e-6,0),
                 ('R_ISO 49.9 + 1 uF',1e-6,49.9),('R_ISO 100 + 1 uF',1e-6,100),('R_ISO 220 + 1 uF',1e-6,220)]:
    Zc=1/(s*C)+R; Zl=1/(1/Zc+1/Rnet+s*30e-12)
    fc,ph=pm(Zl); print(f'{name:22s} fc {fc/1e3:9.1f} kHz  PM {ph:6.1f}°')
