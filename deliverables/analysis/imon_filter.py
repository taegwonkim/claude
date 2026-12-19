"""I_MON_CH1 ADC filter check: R304 1k + C_F to AGND at the MCU ADC pin.
Re-runs the current-limit loop sweep of ilim_adj.py (R_ADJ 10k fitted) with the
R304 branch modelled as 1 kOhm + C_F instead of a light resistive load.
Run: python3 imon_filter.py"""
import contextlib, io, numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import ilim_adj as a                       # prints its own tables; silenced
import ilim_ds as m
_prev = m.build_il
def build3(p, brk='u302'):
    c = _prev(p, brk)
    if p.get('c_f'):
        c.R('IMO', 'ADC', 1e3); c.C('ADC', '0', p['c_f'])   # R304 + C_F (parallel to model's light load)
    return c
m.build_il = build3
print('C_F      min|1+L|  outer PM min  short 0.05ohm PM / fc    filter corner')
for cf in (0, 1e-9, 10e-9, 100e-9):
    w, pmmin, sh = a.worst(r_adj=10e3, c_f=cf)
    corner = f'{1/(2*np.pi*1e3*cf)/1e3:7.1f} kHz' if cf else '   -'
    print(f'{cf*1e9:5.0f} nF   {w[0]:.3f}     {pmmin:6.1f}       {sh[1]:5.1f} / {sh[2]/1e3:5.1f} kHz   {corner}')
