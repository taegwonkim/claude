"""Unified wired schematic of channel 1 (HTML sheets 1-1, 1, 2, 3, 3-1).
Draws one SVG and checks its connectivity against the KiCad expected netlist."""
import json, sys, html
from collections import defaultdict

EXP = sys.argv[1]; OUT = sys.argv[2]
segs = []          # ((x1,y1),(x2,y2))
pins = {}          # (ref,num) -> (x,y)
names = []         # ((x,y), netname)  power / ground / off-page
svg = []           # body svg strings (drawn after wires)
lab = []           # text svg strings
dn_of = {}

def esc(s): return html.escape(s, quote=True)
def T(x, y, s, cls='t', anchor='start', extra=''):
    lab.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{extra}>{esc(s)}</text>')
def disp(n): return n.replace('-', '−', 1) if n.startswith('-') else n

def W(*pts):
    for a, b in zip(pts, pts[1:]):
        assert a[0] == b[0] or a[1] == b[1], (a, b)
        if a != b: segs.append((a, b))

def P(ref, num, pt): pins[(ref, str(num))] = pt

def label3(x, y, dn, val, ref, anchor='start'):
    T(x, y, dn, 'tn', anchor); T(x, y + 13, val, 'tv', anchor); T(x, y + 25, ref, 'tr', anchor)

# ---------- two-terminal parts ----------
def two(ref, p1, p2, dn, val, kind, at=None, dnp=False):
    """kind: R C F (polyfuse) NT; pin 1 at p1, pin 2 at p2."""
    dn_of[ref] = dn
    (x1, y1), (x2, y2) = p1, p2
    vert = x1 == x2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    cls = 'pt dnp' if dnp else 'pt'
    L = 20 if kind in ('R', 'F', 'B') else 12 if kind == 'X' else 4
    if vert:
        s = 1 if y2 > y1 else -1
        svg.append(f'<path class="{cls}" d="M{x1} {y1}V{my - s*L} M{x1} {my + s*L}V{y2}"/>')
        if kind in ('R', 'F', 'B'):
            svg.append(f'<rect class="{cls} body" x="{mx-7}" y="{my-20}" width="14" height="40"' + (' rx="7"/>' if kind == 'B' else '/>'))
            if kind == 'F': svg.append(f'<path class="{cls}" d="M{mx-12} {my+14}L{mx+12} {my-14}"/>')
        elif kind == 'C':
            svg.append(f'<path class="{cls} plate" d="M{mx-13} {my-4}H{mx+13} M{mx-13} {my+4}H{mx+13}"/>')
        elif kind == 'NT':
            svg.append(f'<path class="{cls} plate" d="M{mx-8} {my-4}H{mx+8}V{my+4}H{mx-8}Z"/>')
        tx, ty, anc = mx + 16, my - 10, 'start'
    else:
        s = 1 if x2 > x1 else -1
        svg.append(f'<path class="{cls}" d="M{x1} {y1}H{mx - s*L} M{mx + s*L} {y1}H{x2}"/>')
        if kind in ('R', 'F', 'B'):
            svg.append(f'<rect class="{cls} body" x="{mx-20}" y="{my-7}" width="40" height="14"' + (' rx="7"/>' if kind == 'B' else '/>'))
            if kind == 'F': svg.append(f'<path class="{cls}" d="M{mx-14} {my+12}L{mx+14} {my-12}"/>')
        elif kind == 'C':
            svg.append(f'<path class="{cls} plate" d="M{mx-4} {my-13}V{my+13} M{mx+4} {my-13}V{my+13}"/>')
        elif kind == 'NT':
            svg.append(f'<path class="{cls} plate" d="M{mx-4} {my-8}V{my+8}H{mx+4}V{my-8}Z"/>')
        elif kind == 'X':
            svg.append(f'<path class="{cls} plate" d="M{mx-12} {my-12}V{my+12} M{mx+12} {my-12}V{my+12}"/><rect class="{cls} body" x="{mx-6}" y="{my-14}" width="12" height="28"/>')
        tx, ty, anc = mx, my - 44, 'middle'
    if at: tx, ty, anc = at
    label3(tx, ty, dn, val + (' · DNP' if dnp else ''), ref, anc)
    if dnp:
        svg.append(f'<path class="x" d="M{mx-10} {my-10}L{mx+10} {my+10}M{mx+10} {my-10}L{mx-10} {my+10}"/>')
    P(ref, 1, p1); P(ref, 2, p2)

def R(ref, p1, p2, dn, val, **k): two(ref, p1, p2, dn, val, 'R', **k)
def C(ref, p1, p2, dn, val, **k): two(ref, p1, p2, dn, val, 'C', **k)

def tri(cx, cy, d, s=9):
    """triangle pointing in direction d ('u','d','l','r') with tip at distance s from centre."""
    if d == 'd': return f'M{cx-s} {cy-s}H{cx+s}L{cx} {cy+s}Z', f'M{cx-s} {cy+s}H{cx+s}'
    if d == 'u': return f'M{cx-s} {cy+s}H{cx+s}L{cx} {cy-s}Z', f'M{cx-s} {cy-s}H{cx+s}'
    if d == 'r': return f'M{cx-s} {cy-s}V{cy+s}L{cx+s} {cy}Z', f'M{cx+s} {cy-s}V{cy+s}'
    return f'M{cx+s} {cy-s}V{cy+s}L{cx-s} {cy}Z', f'M{cx-s} {cy-s}V{cy+s}'

def diode(ref, a, k, dn, val, kind='std', pa=2, pk=1, at=None):
    """a=anode point, k=cathode point; KiCad D symbols: pin1 K, pin2 A."""
    dn_of[ref] = dn
    (x1, y1), (x2, y2) = a, k
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    vert = x1 == x2
    d = ('d' if y2 > y1 else 'u') if vert else ('r' if x2 > x1 else 'l')
    if vert: svg.append(f'<path class="pt" d="M{x1} {y1}V{y2}"/>')
    else: svg.append(f'<path class="pt" d="M{x1} {y1}H{x2}"/>')
    t, bar = tri(mx, my, d)
    svg.append(f'<path class="pt fillw" d="{t}"/>')
    if kind == 'tvs':     # bidirectional: second triangle opposite
        opp = {'d': 'u', 'u': 'd', 'l': 'r', 'r': 'l'}[d]
        off = 9
        c2 = (mx, my + (off if d == 'd' else -off)) if vert else (mx + (off if d == 'r' else -off), my)
        c1 = (mx, my - (off if d == 'd' else -off)) if vert else (mx - (off if d == 'r' else -off), my)
        svg.pop()
        t1, _ = tri(c1[0], c1[1], d, 8); t2, _ = tri(c2[0], c2[1], opp, 8)
        svg.append(f'<path class="pt fillw" d="{t1} {t2}"/>')
        bar = f'M{mx-9} {my}H{mx+9}' if vert else f'M{mx} {my-9}V{my+9}'
    svg.append(f'<path class="pt" d="{bar}"/>')
    if kind == 'schottky':
        if vert:
            yb = my + (9 if d == 'd' else -9)
            svg.append(f'<path class="pt" d="M{mx-9} {yb}v-4 M{mx+9} {yb}v4"/>')
        else:
            xb = mx + (9 if d == 'r' else -9)
            svg.append(f'<path class="pt" d="M{xb} {my-9}h4 M{xb} {my+9}h-4"/>')
    if kind == 'zener':
        if vert:
            yb = my + (9 if d == 'd' else -9)
            svg.append(f'<path class="pt" d="M{mx-9} {yb}l-4 -4 M{mx+9} {yb}l4 4"/>')
    tx, ty, anc = (mx + 16, my - 10, 'start') if vert else (mx, my - 34, 'middle')
    if at: tx, ty, anc = at
    label3(tx, ty, dn, val, ref, anc)
    P(ref, pa, a); P(ref, pk, k)

def dual(ref, top, mid, bot, dn, val, at=None):
    """BAT54S / BAV199 series pair, both diodes pointing up: pin1 bottom anode, pin2 top cathode, pin3 common."""
    dn_of[ref] = dn
    x = top[0]
    svg.append(f'<path class="pt" d="M{x} {top[1]}V{bot[1]}"/>')
    for cy in ((top[1] + mid[1]) / 2, (mid[1] + bot[1]) / 2):
        t, bar = tri(x, cy, 'u', 7)
        svg.append(f'<path class="pt fillw" d="{t}"/><path class="pt" d="{bar}"/>')
    tx, ty, anc = at or (x + 14, top[1] + 10, 'start')
    label3(tx, ty, dn, val, ref, anc)
    P(ref, 1, bot); P(ref, 2, top); P(ref, 3, mid)

# ---------- ICs ----------
def box(ref, x, y, w, h, title, sub, dn, pinlist, nc_note=''):
    """pinlist: (num, name, side, offset) side in L R T B, offset along the side from its start."""
    dn_of[ref] = dn
    svg.append(f'<rect class="ic" x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>')
    T(x + w / 2, y + h / 2 - 4, dn, 'ti', 'middle'); T(x + w / 2, y + h / 2 + 11, title, 'tv', 'middle')
    T(x + w / 2, y + h / 2 + 23, ref, 'tr', 'middle')
    if nc_note: T(x + w / 2, y + h / 2 + 37, nc_note, 'tr', 'middle')
    for num, name, side, off in pinlist:
        if side == 'L': pt = (x, y + off); T(x + 5, y + off + 4, name, 'tp'); T(x - 4, y + off - 4, str(num), 'tpn', 'end')
        if side == 'R': pt = (x + w, y + off); T(x + w - 5, y + off + 4, name, 'tp', 'end'); T(x + w + 4, y + off - 4, str(num), 'tpn')
        if side == 'T': pt = (x + off, y); T(x + off, y + 14, name, 'tp', 'middle'); T(x + off + 4, y - 4, str(num), 'tpn')
        if side == 'B': pt = (x + off, y + h); T(x + off, y + h - 6, name, 'tp', 'middle'); T(x + off + 4, y + h + 12, str(num), 'tpn')
        P(ref, num, pt)

def opamp(ref, x0, yc, dn, val, face='r', top='-', at=None, pn=None, sup=True):
    """OPA189 SOIC-8: 2 -IN, 3 +IN, 6 OUT, 7 V+, 4 V-. x0 = input side. pn overrides pin numbers (dual op-amp units)."""
    dn_of[ref] = dn
    q = pn or {'-': 2, '+': 3, 'o': 6, 'vp': 7, 'vn': 4}
    s = 1 if face == 'r' else -1
    xa = x0 + s * 100
    svg.append(f'<path class="ic" d="M{x0} {yc-50}V{yc+50}L{xa} {yc}Z"/>')
    yt, yb = yc - 25, yc + 25
    pm = {'-': q['-'], '+': q['+']}
    other = '+' if top == '-' else '-'
    for sign, yy in ((top, yt), (other, yb)):
        P(ref, pm[sign], (x0, yy)); T(x0 + s * 8, yy + 5, '−' if sign == '-' else '+', 'tps', 'middle')
        T(x0 - s * 4, yy - 4, str(pm[sign]), 'tpn', 'end' if s == 1 else 'start')
    P(ref, q['o'], (xa, yc)); T(xa + s * 4, yc - 5, str(q['o']), 'tpn', 'start' if s == 1 else 'end')
    xp = x0 + s * 40
    if sup:
        P(ref, q['vp'], (xp, yc - 30)); P(ref, q['vn'], (xp, yc + 30))
        T(xp + 5, yc - 33, str(q['vp']), 'tpn'); T(xp + 5, yc + 41, str(q['vn']), 'tpn')
    tx, ty, anc = at or (x0 + s * 30, yc - 72, 'middle')
    T(tx, ty, dn, 'tn', anc); T(tx, ty + 13, val, 'tv', anc); T(tx, ty + 25, ref, 'tr', anc)

# ---------- power / ground / off-page ----------
def rail(pt, name, d='u', side='c'):
    x, y = pt
    s = -1 if d == 'u' else 1
    yb = y + s * 16
    svg.append(f'<path class="rail" d="M{x} {y}V{yb} M{x-10} {yb}H{x+10}"/>')
    if side == 'c': T(x, yb - 5 if d == 'u' else yb + 13, disp(name), 'trl', 'middle')
    elif side == 'r': T(x + 13, yb + 4, disp(name), 'trl')
    else: T(x - 13, yb + 4, disp(name), 'trl', 'end')
    names.append((pt, name))

def gnd(pt, kind='A'):
    x, y = pt
    if kind == 'A':
        svg.append(f'<path class="gnd" d="M{x} {y}V{y+12} M{x-11} {y+12}H{x+11} M{x-7} {y+17}H{x+7} M{x-3} {y+22}H{x+3}"/>')
        names.append((pt, 'AGND'))
    else:
        svg.append(f'<path class="gndp" d="M{x} {y}V{y+12}"/><path class="gndp fillp" d="M{x-11} {y+12}H{x+11}L{x} {y+24}Z"/>')
        names.append((pt, 'GND_PWR'))

def flag(pt, name, d='l', text=None):
    x, y = pt
    t = text or name
    w = 7.0 * len(t) + 16
    if d == 'l':
        svg.append(f'<path class="flag" d="M{x} {y}l-8 -9h-{w}v18h{w}z"/>'); T(x - 12, y + 4, t, 'tf', 'end')
    elif d == 'r':
        svg.append(f'<path class="flag" d="M{x} {y}l8 -9h{w}v18h-{w}z"/>'); T(x + 12, y + 4, t, 'tf')
    elif d == 'u':
        svg.append(f'<path class="flag" d="M{x} {y}l-9 -8v-16h18v16z"/>'); T(x, y - 30, t, 'tf', 'middle')
    names.append((pt, name))

# ======================= circuit =======================
# --- sheet 1-1: reference and buffer ---
box('U101', 110, 100, 140, 120, 'REF5040', '', 'U4', [(2, 'VIN', 'L', 30), (6, 'VOUT', 'R', 30), (4, 'GND', 'B', 40), (5, 'NR', 'B', 100)], '1·3·7·8 NC')
W((110, 130), (70, 130), (70, 110)); rail((70, 110), '+9V_A_CH1')
gnd((150, 220))
W((210, 220), (210, 240)); C('C103', (210, 240), (210, 300), 'C6 (NR)', '1µF'); gnd((210, 300))
W((250, 130), (440, 130))
R('R101', (300, 130), (300, 200), 'R_ESR', '1Ω'); C('C104', (300, 200), (300, 260), 'C5', '10µF'); gnd((300, 260))
opamp('U102', 440, 155, 'U_RB', 'OPA189', top='+', at=(490, 78, 'middle'))
rail((480, 125), '+9V_A_CH1', 'u', 'r'); rail((480, 185), '-3V3_A_CH1', 'd', 'r')
W((540, 155), (570, 155)); R('R102', (570, 155), (630, 155), 'R_ISO', '10Ω', at=(600, 112, 'middle'))
W((630, 155), (690, 155))
W((440, 180), (420, 180), (420, 280))
W((570, 155), (570, 245), (530, 245)); C('C105', (530, 245), (470, 245), 'CF', '1nF C0G', at=(500, 270, 'middle'))
W((470, 245), (420, 245))
W((660, 155), (660, 300), (640, 300)); R('R103', (640, 300), (560, 300), 'RF', '1kΩ', at=(600, 322, 'middle'))
W((560, 300), (420, 300)); W((420, 280), (420, 300))
# VREF_BUF_A bus
W((690, 155), (740, 155), (740, 220), (830, 220))
W((740, 155), (740, 120)); flag((740, 120), 'VREF_BUF_A', 'u', 'VREF_BUF_A → CH2–CH4')
W((690, 155), (690, 470), (1290, 470))

# --- sheet 1: DAC and precision loop ---
box('U201', 830, 200, 140, 140, 'DAC8830', '', 'U5', [(3, 'VREF', 'L', 20), (4, '/CS', 'L', 60), (5, 'SCLK', 'L', 85), (6, 'SDI', 'L', 110), (1, 'VOUT', 'R', 115), (8, 'VDD', 'T', 70), (2, 'AGND', 'B', 40), (7, 'DGND', 'B', 100)])
rail((900, 200), '+5V_A_CH1')
gnd((870, 340)); gnd((930, 340))
for yy, n in ((260, 'DAC_CS_CH1'), (285, 'SPI_SCLK'), (310, 'SPI_SDI')):
    W((830, yy), (812, yy)); flag((812, yy), n, 'l')
W((970, 315), (1080, 315))
C('C203', (990, 315), (990, 375), 'C_F', '1nF C0G', at=(985, 418, 'middle')); gnd((990, 375))
diode('D201', (1030, 315), (1030, 385), 'D5', 'BAS116')
W((1030, 385), (1030, 500)); R('R203', (1030, 500), (1030, 570), 'R_CL', '1kΩ'); W((1030, 570), (1030, 660))
opamp('U202', 1080, 290, 'U3', 'OPA189', top='-', at=(1165, 372, 'start'))
rail((1120, 260), '+9V_A_CH1', 'u', 'r'); rail((1120, 320), '-3V3_A_CH1', 'd', 'r')
# LOOP_FB column above U3
W((1080, 265), (1060, 265), (1060, 70))
W((1060, 110), (1040, 110)); R('R201', (1040, 110), (980, 110), 'Rg', '10kΩ 0.1%', at=(1010, 136, 'middle'))
W((980, 110), (965, 110), (965, 125)); gnd((965, 125))
W((1060, 165), (1095, 165)); R('R204', (1095, 165), (1145, 165), 'R_HF', '1kΩ', at=(1120, 116, 'middle')); C('C207', (1145, 165), (1185, 165), 'C_HF', '1nF C0G', at=(1180, 116, 'start'))
W((1185, 165), (1560, 165), (1560, 290))
W((1060, 215), (1110, 215)); C('C206', (1110, 215), (1170, 215), 'Cc', '1nF C0G', at=(1052, 232, 'end'))
W((1170, 215), (1195, 215), (1195, 290))
W((1060, 70), (1100, 70)); R('R202', (1100, 70), (1170, 70), 'Rf', '2.5kΩ 0.1%', at=(1135, 28, 'middle'))
W((1170, 70), (1640, 70), (1640, 710), (1650, 710))   # V_SENSE return
T(1400, 62, 'V_SENSE_CH1 (4선식 Sense 귀환)', 'tnet', 'middle')

# --- sheet 3: output buffer and protection ---
W((1180, 290), (1215, 290)); R('R402', (1215, 290), (1260, 290), 'R_IN', '2.2kΩ', at=(1237, 318, 'middle'))
W((1215, 290), (1215, 240)); C('C406', (1215, 240), (1260, 240), 'C_FF', '2.2nF C0G', at=(1237, 192, 'middle')); W((1260, 240), (1260, 290))
W((1260, 290), (1270, 290)); R('R406', (1270, 290), (1316, 290), 'R_VIN', '100Ω', at=(1293, 318, 'middle')); W((1316, 290), (1320, 290))
T(1200, 306, 'DRV', 'tnet', 'middle')
box('U401', 1320, 250, 120, 80, 'LMH6321', '', 'U1', [(3, 'VIN', 'L', 40), (6, 'VOUT', 'R', 40), (7, 'V+', 'T', 60), (1, 'EF', 'T', 100), (4, 'V−', 'B', 20), (5, 'GND', 'B', 50), (2, 'CL', 'B', 85)])
rail((1380, 250), '+10V5_CH1', 'u', 'l')
W((1340, 330), (1340, 362)); rail((1340, 362), '-3V3', 'd', 'l')
gnd((1370, 330), 'P')
W((1405, 330), (1405, 345)); R('R401', (1405, 345), (1405, 405), 'R_CL', '14.7kΩ 1%', at=(1393, 380, 'end')); rail((1405, 405), '+10V5_CH1', 'd', 'l')
W((1420, 250), (1420, 228)); W((1420, 228), (1420, 205)); flag((1420, 228), 'BUF_EF_N_CH1', 'r', 'BUF_EF_N_CH1 → MCU GPIO')
R('R405', (1420, 205), (1480, 205), 'R_EF', '10kΩ', at=(1572, 170, 'start')); rail((1480, 205), '+3V3_D', 'u', 'r')
# --- sheet 4: channel +10.5 V LDO, EN = MCU GPIO (channel on/off) ---
W((100, 1560), (110, 1560)); rail((100, 1560), '+12V_ISO')
two('FB601', (110, 1560), (190, 1560), 'FB_IN', '600Ω@100MHz', 'B', at=(150, 1600, 'middle'))
W((190, 1560), (420, 1560))
C('C601', (230, 1560), (230, 1620), 'C_IN1', '10µF 25V'); gnd((230, 1620), 'P')
C('C602', (320, 1560), (320, 1620), 'C_IN2', '100nF'); gnd((320, 1620), 'P')
box('U601', 420, 1530, 150, 150, 'TLV76701', '', 'U8a', [(8, 'IN', 'L', 30), (5, 'EN', 'L', 110), (1, 'OUT', 'R', 30), (2, 'FB', 'R', 110), (4, 'GND', 'B', 35), (6, 'GND', 'B', 75), (9, 'PAD', 'B', 115)], '3·7 NC')
for gx in (455, 495, 535): W((gx, 1680), (gx, 1700)); gnd((gx, 1700), 'P')
W((420, 1640), (400, 1640), (400, 1760)); W((400, 1760), (300, 1760)); flag((300, 1760), 'LDO_EN_CH1', 'l', 'LDO_EN_CH1 ← MCU GPIO')
R('R603', (360, 1760), (360, 1820), 'R_EN', '100kΩ 1%', at=(372, 1795, 'start')); gnd((360, 1820), 'P')
W((570, 1560), (940, 1560))
R('R601', (640, 1560), (640, 1640), 'R1', '243kΩ 1%', at=(628, 1596, 'end'))
W((570, 1640), (690, 1640)); R('R602', (640, 1640), (640, 1720), 'R2', '20.0kΩ 1%', at=(628, 1676, 'end')); gnd((640, 1720), 'P')
C('C603', (690, 1560), (690, 1640), 'CFF', '100pF C0G', at=(702, 1596, 'start'))
C('C604', (780, 1560), (780, 1620), 'C_OUT1', '10µF 16V'); gnd((780, 1620), 'P')
C('C605', (860, 1560), (860, 1620), 'C_OUT2', '100nF'); gnd((860, 1620), 'P')
two('FB602', (940, 1560), (940, 1640), 'FB_OUT', '600Ω@100MHz', 'B', at=(928, 1655, 'end'))
W((940, 1640), (940, 1780), (760, 1780)); rail((940, 1780), '+10V5_CH1', 'd', 'l')
C('C606', (850, 1780), (850, 1840), 'C_LOC', '10µF', at=(830, 1815, 'end')); gnd((850, 1840), 'P')
C('C607', (760, 1780), (760, 1840), 'C_LOC2', '100nF', at=(740, 1815, 'end')); gnd((760, 1840), 'P')
T(80, 1900, 'VOUT = 0.8 V × (1 + 243k / 20.0k) = 10.5 V → LMH6321 V+, R_CL', 'tnet')
T(80, 1920, 'EN High(≥ 1.2 V) = 켬, Low(≤ 0.4 V) = 끔 · MCU 리셋·부팅 중 GPIO Hi-Z → R_EN이 끔', 'tnet')
# --- sheet 5-3: per-channel analog supply filters (shared rail -> channel 1; 8 sets per board) ---
for k, (rr, cc, rin, rout, dn, cvals) in enumerate([
        ('R701', ('C703', 'C704'), '+9V_A', '+9V_A_CH1', 'R_F1', (('C_F1', '22µF'), ('C_F2', '100nF'))),
        ('R702', ('C705',), '+5V_A', '+5V_A_CH1', 'R_F3', (('C', '10µF'),)),
        ('R703', ('C706',), '-3V3_A', '-3V3_A_CH1', 'R_F2', (('C', '10µF'),))]):
    x0 = 140 + k * 290; y = 2050
    rail((x0, y), rin, 'u', 'c')
    R(rr, (x0, y), (x0 + 80, y), dn, '10Ω 1%', at=(x0 + 40, y + 28, 'middle'))
    W((x0 + 80, y), (x0 + 210, y)); rail((x0 + 210, y), rout, 'u', 'c')
    for j, (cr, (cdn, cv)) in enumerate(zip(cc, cvals)):
        cx = x0 + 110 + j * 70
        C(cr, (cx, y), (cx, y + 60), cdn, cv, at=(cx + 10, y + 82, 'start')); gnd((cx, y + 60))
T(80, 2185, '공용 레일(보드에 1개: +9V_A U9, +5V_A U10, −3V3_A U2b TPS7A3001) → 채널마다 10 Ω + C → _CH1 레일', 'tnet')
T(80, 2205, '채널 2–8도 같은 필터가 하나씩 (보드에 8세트). 한 채널의 전류 변동이 다른 채널 정밀 앰프로 넘어가지 않게 함', 'tnet')
# --- sheet 3: board temperature sensor (one per board, middle of LMH6321 row) ---
box('U402', 420, 1120, 160, 140, 'TMP1075', '', 'U_TS', [(1, 'SDA', 'L', 30), (2, 'SCL', 'L', 60), (3, 'ALERT', 'B', 30), (7, 'A0', 'R', 30), (6, 'A1', 'R', 60), (5, 'A2', 'R', 90), (8, 'V+', 'T', 80), (4, 'GND', 'B', 80), (9, 'PAD', 'B', 120)])
W((500, 1120), (500, 1060)); rail((500, 1060), '+3V3_D', 'u', 'r')
W((500, 1090), (720, 1090)); C('C407', (720, 1090), (720, 1150), 'C_TS', '100nF'); gnd((720, 1150), 'P')
W((580, 1150), (640, 1150)); W((580, 1180), (640, 1180)); W((580, 1210), (640, 1210)); W((640, 1150), (640, 1280)); gnd((640, 1280), 'P')
T(650, 1240, '주소 0x48', 'tnet')
W((500, 1260), (500, 1280)); gnd((500, 1280), 'P'); W((540, 1260), (540, 1280)); gnd((540, 1280), 'P')
W((420, 1150), (240, 1150)); flag((240, 1150), 'I2C_SDA', 'l', 'I2C_SDA → MCU')
R('R407', (340, 1080), (340, 1150), 'R_SDA', '4.7kΩ'); rail((340, 1080), '+3V3_D', 'u', 'r')
W((420, 1180), (240, 1180)); flag((240, 1180), 'I2C_SCL', 'l', 'I2C_SCL → MCU')
R('R408', (300, 1250), (300, 1180), 'R_SCL', '4.7kΩ'); rail((300, 1250), '+3V3_D', 'd', 'l')
W((450, 1260), (450, 1310), (240, 1310)); flag((240, 1310), 'TEMP_ALERT_N', 'l', 'TEMP_ALERT_N → MCU')
R('R409', (380, 1380), (380, 1310), 'R_ALT', '10kΩ'); rail((380, 1380), '+3V3_D', 'd', 'l')
W((1440, 290), (1480, 290)); W((1460, 290), (1460, 480))
T(1462, 282, 'CS_HI', 'tnet')
R('R403', (1480, 290), (1540, 290), 'R_CS', '0.5Ω 1% 0.5W', at=(1510, 248, 'middle'))
W((1540, 290), (1880, 290)); W((1580, 290), (1580, 480))
T(1600, 282, 'NODE_P', 'tnet')
diode('D401', (1690, 350), (1690, 290), 'D1', 'RB160MM-40', kind='schottky', at=(1700, 380, 'end'))
gnd((1690, 350), 'P')
R('R404', (1740, 290), (1740, 350), 'R_PD', '10kΩ 1%', at=(1736, 380, 'middle')); gnd((1740, 350), 'P')
diode('D402', (1790, 350), (1790, 290), 'D2', 'SMA6J6.0A', kind='zener', at=(1769, 380, 'start')); gnd((1790, 350), 'P')
R('R505', (1840, 290), (1840, 350), 'R_MON1', '15kΩ 0.1%', at=(1882, 318, 'start'))
R('R506', (1840, 350), (1840, 410), 'R_MON2', '10kΩ 0.1%', at=(1882, 368, 'start')); gnd((1840, 410))
C('C506', (1870, 430), (1930, 430), 'C_MON', '10nF C0G', at=(1945, 425, 'start')); gnd((1930, 430))
W((1840, 350), (1870, 350), (1870, 455)); flag((1870, 455), 'V_P_MON_CH1', 'l', 'V_P_MON_CH1 → STM32 ADC')
two('F401', (1880, 290), (1940, 290), 'F1', 'MF-NSMF050-2', 'F', at=(1910, 248, 'middle'))
W((1940, 290), (2240, 290))
T(2060, 282, 'FORCE_OUT', 'tnet', 'middle')
C('C405', (2010, 290), (2010, 350), 'C_OUT', '100nF', dnp=True, at=(2025, 312, 'start')); gnd((2010, 350), 'P')

# --- sheet 3-1: 4-wire sense input ---
box('J501', 2240, 270, 50, 270, '4핀', '', 'J1', [(1, 'F+', 'L', 20), (2, 'S+', 'L', 90), (3, 'S−', 'L', 170), (4, 'F−', 'L', 250)])
R('R501', (2120, 290), (2120, 360), 'R_SL+', '1kΩ 1206', at=(2132, 318, 'start'))
W((2120, 360), (2240, 360)); W((2160, 360), (2160, 620), (2090, 620))
W((2240, 440), (2190, 440), (2190, 800), (2090, 800))
W((2240, 520), (2220, 520), (2220, 560)); gnd((2220, 560), 'P')
diode('D501', (2120, 620), (2120, 670), 'D_E1', 'TPD1E10B06', kind='tvs', pa=1, pk=2, at=(2110, 705, 'end')); gnd((2120, 670), 'P')
R('R503', (2090, 620), (2030, 620), 'R_S1', '1kΩ 1206', at=(2060, 580, 'middle'))
T(2150, 612, 'SNS_P', 'tnet', 'end')
diode('D502', (2170, 800), (2170, 850), 'D_E2', 'TPD1E10B06', kind='tvs', pa=1, pk=2, at=(2195, 830, 'start')); gnd((2170, 850), 'P')
# readback /2 network -> channel buffer -> sheet 3-2 MCP3564R
W((2140, 620), (2140, 980)); W((2150, 800), (2150, 1020))
W((2140, 980), (2050, 980)); R('R507', (2050, 980), (1990, 980), 'RN_RB-A', '100kΩ ORNTA 1/4', at=(2020, 938, 'middle'))
W((2150, 1020), (2050, 1020)); R('R509', (2050, 1020), (1990, 1020), 'RN_RB-C', '100kΩ ORNTA 3/4', at=(2058, 1046, 'start'))
W((1990, 980), (1900, 980), (1900, 1275), (1860, 1275)); W((1990, 1020), (1930, 1020), (1930, 1475), (1860, 1475))
C('C507', (1950, 980), (1950, 1020), 'C_RB', '10nF C0G', at=(1956, 1046, 'start'))
R('R508', (1900, 1130), (1840, 1130), 'RN_RB-B', '100kΩ 2/4', at=(1893, 1158, 'end')); flag((1840, 1130), 'RB_BIAS', 'l')
R('R510', (1930, 1150), (1990, 1150), 'RN_RB-D', '100kΩ 4/4', at=(1960, 1108, 'middle')); flag((1990, 1150), 'RB_BIAS', 'r')
T(1895, 1215, 'RB_P_CH1', 'tnet', 'end'); T(1937, 1230, 'RB_N_CH1', 'tnet')
# --- channel buffer U502 (KiCad sheet 3-1): OPA2333 dual follower, +3V3_ADC ---
PA = {'+': 3, '-': 2, 'o': 1, 'vp': 8, 'vn': 4}; PB = {'+': 5, '-': 6, 'o': 7, 'vp': 8, 'vn': 4}
opamp('U502', 1860, 1300, 'U_BUF1A', 'OPA2333 (½)', face='l', top='+', at=(1700, 1236, 'middle'), pn=PA)
rail((1820, 1270), '+3V3_ADC', 'u', 'l'); gnd((1820, 1330))
W((1760, 1300), (1700, 1300)); W((1745, 1300), (1745, 1365), (1875, 1365), (1875, 1325), (1860, 1325))
opamp('U502', 1860, 1500, 'U_BUF1B', 'OPA2333 (½)', face='l', top='+', at=(1700, 1436, 'middle'), pn=PB, sup=False)
W((1760, 1500), (1700, 1500)); W((1745, 1500), (1745, 1565), (1875, 1565), (1875, 1525), (1860, 1525))
R('R511', (1700, 1300), (1640, 1300), 'R_AP', '100Ω', at=(1670, 1336, 'middle'))
R('R512', (1700, 1500), (1640, 1500), 'R_AN', '100Ω', at=(1670, 1536, 'middle'))
W((1640, 1300), (1480, 1300), (1480, 1640)); W((1640, 1500), (1520, 1500), (1520, 1640))
C('C508', (1600, 1300), (1600, 1500), 'C_AD', '10nF C0G', at=(1588, 1420, 'end'))
T(1475, 1560, 'ADC_P_CH1', 'tnet', 'end'); T(1527, 1580, 'ADC_N_CH1', 'tnet')
# --- sheet 3-2: two MCP3564R (U_ADCA ch 1-4, U_ADCB ch 5-8) ---
_M = {'AVDD': 1, 'AGND': 2, 'REFIN-': 3, 'REFIN+': 4, 'CS': 13, 'SCK': 14, 'SDI': 15, 'SDO': 16, 'IRQ': 17, 'MCLK': 18, 'DGND': 19, 'DVDD': 20}
XA, YA, WA, HA = 1380, 1640, 260, 400
pa = [(5, 'CH0', 'T', 100), (6, 'CH1', 'T', 140), (1, 'AVDD', 'T', 30), (20, 'DVDD', 'T', 220)]
pa += [(5 + i, f'CH{i}', 'R', 40 + (i - 2) * 40) for i in range(2, 8)]
pa += [(14, 'SCK', 'L', 40), (15, 'SDI', 'L', 75), (16, 'SDO', 'L', 110), (13, 'CS', 'L', 150), (17, 'IRQ/MDAT', 'L', 190), (18, 'MCLK', 'L', 240),
       (4, 'REFIN+/OUT', 'L', 310), (3, 'REFIN−', 'L', 350), (2, 'AGND', 'B', 80), (19, 'DGND', 'B', 180)]
box('U1301', XA, YA, WA, HA, 'MCP3564R-E/ST · TSSOP-20', '', 'U_ADCA', pa)
T(XA + WA / 2, YA + HA / 2 + 50, '채널 1–4 · 차동 쌍 CH0/1 … CH6/7', 'tnet', 'middle')
T(XA + WA / 2, YA + HA / 2 + 66, 'SCAN 0x0F00 · V_LOAD = 2 × VIN', 'tr', 'middle')
for i in range(2, 8):
    net = f"ADC_{'P' if i % 2 == 0 else 'N'}_CH{i // 2 + 1}"
    W((XA + WA, YA + 40 + (i - 2) * 40), (XA + WA + 25, YA + 40 + (i - 2) * 40)); flag((XA + WA + 25, YA + 40 + (i - 2) * 40), net, 'r', net + ' ← CH' + str(i // 2 + 1))
XB2, WB2 = 2040, 260
pb = [(5 + i, f'CH{i}', 'L', 40 + i * 40) for i in range(8)]
pb += [(14, 'SCK', 'R', 40), (15, 'SDI', 'R', 75), (16, 'SDO', 'R', 110), (13, 'CS', 'R', 150), (17, 'IRQ/MDAT', 'R', 190), (18, 'MCLK', 'R', 240),
       (4, 'REFIN+/OUT', 'R', 310), (3, 'REFIN−', 'R', 350), (1, 'AVDD', 'T', 60), (20, 'DVDD', 'T', 200), (2, 'AGND', 'B', 80), (19, 'DGND', 'B', 180)]
box('U1302', XB2, YA, WB2, HA, 'MCP3564R-E/ST · TSSOP-20', '', 'U_ADCB', pb)
T(XB2 + WB2 / 2, YA + HA / 2 + 50, '채널 5–8 · 설정은 U_ADCA와 같음', 'tnet', 'middle')
for i in range(8):
    net = f"ADC_{'P' if i % 2 == 0 else 'N'}_CH{i // 2 + 5}"
    W((XB2, YA + 40 + i * 40), (XB2 - 25, YA + 40 + i * 40)); flag((XB2 - 25, YA + 40 + i * 40), net, 'l', 'CH' + str(i // 2 + 5) + ' → ' + net)
def adc_dig(xp, sd, cs, irq, mclk, rref, rdn):
    s_ = 1 if sd == 'r' else -1
    for o, net, txt in ((40, 'SPI_SCLK', 'SPI_SCLK'), (75, 'SPI_SDI', 'SPI_SDI'), (110, 'SPI_SDO', 'SPI_SDO'), (150, cs, cs + ' ← MCU'), (190, irq, irq + ' → MCU')):
        W((xp, YA + o), (xp + s_ * 25, YA + o)); flag((xp + s_ * 25, YA + o), net, sd, txt)
    W((xp, YA + 240), (xp + s_ * 25, YA + 240)); R(rref, (xp + s_ * 25, YA + 240), (xp + s_ * 85, YA + 240), rdn, '10kΩ', at=(xp + s_ * 50, YA + 262, 'middle'))
    W((xp + s_ * 85, YA + 240), (xp + s_ * 85, YA + 258)); gnd((xp + s_ * 85, YA + 258))
    W((xp, YA + 310), (xp + s_ * 25, YA + 310)); flag((xp + s_ * 25, YA + 310), 'REF_ADC', sd)
    W((xp, YA + 350), (xp + s_ * 15, YA + 350), (xp + s_ * 15, YA + 368)); gnd((xp + s_ * 15, YA + 368))
adc_dig(XA, 'l', 'ADC_CSA', 'ADC_IRQA', 'ADC_MCLKA', 'R1301', 'R_MCLKA')
adc_dig(XB2 + WB2, 'r', 'ADC_CSB', 'ADC_IRQB', 'ADC_MCLKB', 'R1302', 'R_MCLKB')
for x in (XA + 80, XA + 180, XB2 + 80, XB2 + 180): gnd((x, YA + HA))
for x in (XA + 30, XA + 220): W((x, YA), (x, YA - 25)); rail((x, YA - 25), '+3V3_ADC')
for x in (XB2 + 60, XB2 + 200): W((x, YA), (x, YA - 25)); rail((x, YA - 25), '+3V3_ADC')
# decoupling row (per ADC, at the pins)
for k, (ref, dn, val, rl) in enumerate((('C1301', 'C_AVA', '0.1µF', '+3V3_ADC'), ('C1302', 'C_AVBA', '1µF', '+3V3_ADC'), ('C1303', 'C_DVA', '0.1µF', '+3V3_ADC'),
        ('C1304', 'C_DVBA', '10µF', '+3V3_ADC'), ('C1305', 'C_RFA', '0.1µF', 'REF_ADC'), ('C1306', 'C_RFBA', '10µF', 'REF_ADC'),
        ('C1311', 'C_AVB', '0.1µF', '+3V3_ADC'), ('C1312', 'C_AVBB', '1µF', '+3V3_ADC'), ('C1313', 'C_DVB', '0.1µF', '+3V3_ADC'),
        ('C1314', 'C_DVBB', '10µF', '+3V3_ADC'), ('C1315', 'C_RFB', '0.1µF', 'REF_ADC'), ('C1316', 'C_RFBB', '10µF', 'REF_ADC'))):
    x = 1420 + k * 88 + (40 if k >= 6 else 0)
    C(ref, (x, 2140), (x, 2195), dn, val, at=(x + 10, 2166, 'start')); gnd((x, 2195))
    rail((x, 2140), rl)
T(1640, 2245, 'U_ADCA 디커플링', 'tr', 'middle'); T(2190, 2245, 'U_ADCB 디커플링', 'tr', 'middle')
# reference REF5030 (top-left)
box('U1303', 1120, 1160, 120, 120, 'REF5030', '', 'U_RREF', [(2, 'VIN', 'L', 25), (6, 'VOUT', 'R', 25), (4, 'GND', 'B', 40), (5, 'NR', 'B', 95)], '1·3·7·8 NC')
W((1120, 1185), (1050, 1185)); rail((1050, 1185), '+9V_A'); C('C1321', (1050, 1185), (1050, 1245), 'C_RI', '1µF', at=(1062, 1236, 'start')); gnd((1050, 1245))
gnd((1160, 1280)); C('C1322', (1215, 1280), (1215, 1340), 'C_RN', '1µF', at=(1227, 1315, 'start')); gnd((1215, 1340))
W((1240, 1185), (1410, 1185)); flag((1410, 1185), 'REF_ADC', 'r', 'REF_ADC 3.0 V')
R('R1305', (1275, 1185), (1275, 1230), 'R_RR1', '1Ω (옵션)', at=(1287, 1203, 'start')); W((1275, 1230), (1275, 1240)); C('C1323', (1275, 1240), (1275, 1290), 'C_RR1', '10µF', at=(1287, 1266, 'start')); gnd((1275, 1290))
C('C1324', (1370, 1185), (1370, 1245), 'C_RR2', '0.1µF', at=(1382, 1220, 'start')); gnd((1370, 1245))
# RB_BIAS 1.2 V
W((1110, 1410), (1125, 1410)); flag((1110, 1410), 'REF_ADC', 'l')
R('R1303', (1125, 1410), (1125, 1470), 'R_BS1', '15kΩ 0.1%', at=(1113, 1432, 'end'))
R('R1304', (1125, 1470), (1125, 1530), 'R_BS2', '10kΩ 0.1%', at=(1113, 1500, 'end')); gnd((1125, 1530))
opamp('U1304', 1160, 1470, 'U_BIAS', 'OPA388', top='-', at=(1210, 1374, 'middle'))
W((1125, 1470), (1142, 1470), (1142, 1495), (1160, 1495))
W((1260, 1470), (1275, 1470), (1275, 1415), (1148, 1415), (1148, 1445), (1160, 1445))
rail((1200, 1440), '+3V3_ADC', 'u', 'r'); gnd((1200, 1500))
R('R1306', (1275, 1470), (1322, 1470), 'R_ISO', '100Ω', at=(1298, 1432, 'middle'))
W((1322, 1470), (1350, 1470)); C('C1325', (1336, 1470), (1336, 1530), 'C_BIAS', '1µF', at=(1348, 1510, 'start')); gnd((1336, 1530))
flag((1350, 1470), 'RB_BIAS', 'r', 'RB_BIAS 1.2 V')
# +3V3_ADC LDO (bottom-left)
box('U1305', 1100, 2100, 130, 120, 'TLV76733DGNR', '', 'U_LDOA', [(8, 'IN', 'L', 25), (5, 'EN', 'L', 70), (1, 'OUT', 'R', 25), (2, 'SNS', 'R', 60), (4, 'GND', 'B', 40), (6, 'GND', 'B', 70), (9, 'PAD', 'B', 100)], '3·7 NC')
W((1100, 2125), (1060, 2125)); rail((1060, 2125), '+5V_A'); W((1080, 2125), (1080, 2170), (1100, 2170))
C('C1327', (1060, 2125), (1060, 2185), 'C_LI', '1µF', at=(1048, 2160, 'end')); gnd((1060, 2185))
C('C1328', (1275, 2125), (1275, 2185), 'C_LO', '1µF', at=(1287, 2160, 'start')); gnd((1275, 2185))
C('C1329', (1340, 2125), (1340, 2185), 'C_LB', '10µF', at=(1352, 2160, 'start')); gnd((1340, 2185))
for x in (1140, 1170, 1200): gnd((x, 2220))
W((1230, 2125), (1385, 2125), (1385, 2095)); W((1230, 2160), (1245, 2160), (1245, 2125)); rail((1385, 2095), '+3V3_ADC', 'u', 'r')

R('R502', (2115, 800), (2115, 860), 'R_SL−', '1kΩ 1206', at=(2100, 830, 'end')); gnd((2115, 860), 'P')
R('R504', (2090, 800), (2030, 800), 'R_S2', '1kΩ 1206', at=(2060, 760, 'middle'))
T(2183, 792, 'SNS_N', 'tnet', 'end')
W((2030, 620), (1760, 620)); W((2030, 800), (1760, 800))
C('C501', (2010, 620), (2010, 680), 'C_cm1', '100pF C0G', at=(1998, 650, 'end')); gnd((2010, 680))
C('C503', (1960, 620), (1960, 800), 'C_diff', '1nF C0G', at=(1968, 735, 'start'))
C('C502', (2010, 800), (2010, 860), 'C_cm2', '100pF C0G', at=(1998, 830, 'end')); gnd((2010, 860))
dual('D503', (1910, 570), (1910, 620), (1910, 670), 'D_C1', 'BAV199', at=(1898, 578, 'end'))
rail((1910, 570), '+9V_A_CH1'); rail((1910, 670), '-3V3_A_CH1', 'd')
dual('D504', (1830, 750), (1830, 800), (1830, 850), 'D_C2', 'BAV199', at=(1844, 835, 'start'))
rail((1830, 750), '+9V_A_CH1'); rail((1830, 850), '-3V3_A_CH1', 'd')
T(1790, 612, 'SP_F', 'tnet'); T(1790, 792, 'SN_F', 'tnet', 'end')
box('U501', 1650, 590, 110, 240, 'INA188', '', 'U_S', [(3, 'IN+', 'R', 30), (2, 'IN−', 'R', 210), (6, 'OUT', 'L', 120), (7, 'V+', 'T', 55), (4, 'V−', 'B', 35), (5, 'REF', 'B', 80)], 'G=1 (RG 1·8 개방)')
rail((1705, 590), '+9V_A_CH1'); rail((1685, 830), '-3V3_A_CH1', 'd', 'l'); gnd((1730, 830))
# load and cable (drawn only, not part of the PCB netlist)
cab = []
cab.append('<path class="cable" d="M2290 290H2440V305 M2290 360H2410V305H2440 M2290 440H2410V505H2440 M2290 520H2440V505"/>')
cab.append('<rect class="load" x="2425" y="305" width="30" height="200" rx="3"/>')
cab.append('<circle class="term" cx="2440" cy="305" r="4"/><circle class="term" cx="2440" cy="505" r="4"/>')
T(2470, 300, '부하 +', 'tn'); T(2470, 515, '부하 −', 'tn'); T(2470, 405, 'BMS 셀 입력', 'tv')
T(2350, 278, 'F+/F− 꼬임', 'tr', 'middle'); T(2350, 350, 'S+/S− 꼬임', 'tr', 'middle')
T(2350, 560, '케이블 (PCB 밖)', 'tr', 'middle')
# single-point tie
gnd((2210, 640), 'P'); gnd((2270, 640))
T(2160, 692, 'GND_PWR ↔ AGND 한 점 접지', 'tn')
T(2160, 706, 'NT1001 · 시트 5-3 (보드 전체 1개)', 'tr')

# --- sheet 2: precision current limit ---
box('U301', 1430, 480, 170, 90, 'INA181A1', '', 'U6', [(3, 'IN+', 'T', 30), (4, 'IN−', 'T', 150), (6, 'VS', 'T', 90), (1, 'OUT', 'L', 50), (2, 'GND', 'B', 50), (5, 'REF', 'B', 110)])
rail((1520, 480), '+5V_A_CH1'); gnd((1480, 570)); gnd((1540, 570))
W((1430, 530), (1415, 530), (1415, 800))
T(1408, 545, 'I_MON (10 V/A)', 'tnet', 'end')
W((1415, 685), (1360, 685)); R('R303', (1360, 685), (1300, 685), 'R3', '10kΩ 0.1%', at=(1330, 710, 'middle'))
W((1300, 685), (1240, 685))
opamp('U302', 1240, 660, 'U7', 'OPA189 적분기', face='l', top='+', at=(1095, 605, 'end'))
rail((1200, 630), '+9V_A_CH1', 'u', 'c'); rail((1200, 690), '-3V3_A_CH1', 'd', 'l')
W((1255, 685), (1255, 750), (1245, 750)); R('R305', (1245, 750), (1200, 750), 'R_I', '2.2kΩ', at=(1222, 773, 'middle'))
W((1200, 750), (1190, 750)); C('C304', (1190, 750), (1150, 750), 'C_I', '10nF C0G', at=(1165, 773, 'middle'))
W((1150, 750), (1110, 750), (1110, 660))
W((1110, 750), (1110, 770)); R('R306', (1110, 770), (1110, 830), 'R_CP1', '1kΩ', at=(1098, 795, 'end'))
W((1110, 830), (1185, 830)); R('R307', (1185, 830), (1185, 890), 'R_CP2', '1kΩ', at=(1173, 862, 'end')); gnd((1185, 890))
W((1185, 830), (1205, 830)); diode('D302', (1205, 830), (1255, 830), 'D_CP', 'BAS116', at=(1232, 862, 'middle')); W((1255, 830), (1255, 750))
T(1150, 822, 'CLP', 'tnet', 'middle')
W((1140, 660), (1030, 660))
T(1085, 652, 'ILIM', 'tnet', 'middle')
R('R301', (1290, 470), (1290, 530), 'R1', '10.6kΩ 0.1%', at=(1278, 498, 'end'))
W((1290, 530), (1290, 635), (1240, 635))
W((1290, 575), (1320, 575)); R('R302', (1320, 575), (1320, 635), 'R2', '12.3kΩ 0.1%', at=(1332, 600, 'start')); gnd((1320, 635))
T(1286, 562, 'V_LIM = 2.200 V', 'tnet', 'end')
T(850, 462, 'VREF_BUF_A = 4.096 V', 'tnet', 'middle')
R('R304', (1415, 800), (1475, 800), 'R_IM', '1kΩ', at=(1445, 830, 'middle'))
W((1475, 800), (1545, 800), (1545, 905)); flag((1545, 905), 'I_MON_CH1', 'r', 'I_MON_CH1 → MCU ADC')
dual('D301', (1510, 740), (1510, 800), (1510, 860), 'D_IM', 'BAT54S-A', at=(1555, 760, 'start'))
rail((1510, 740), 'VDDA'); gnd((1510, 860))
C('C309', (1545, 860), (1595, 860), 'C_IM', '10nF C0G', at=(1560, 818, 'start')); gnd((1595, 860))

# --- decoupling strip ---
dec = [('C101', '+9V_A_CH1', 'A', 'C_IN', '1µF', 'U4 VIN'), ('C102', '+9V_A_CH1', 'A', 'C_IN2', '100nF', 'U4 VIN'),
       ('C106', '+9V_A_CH1', 'A', 'C(U_RB)+', '100nF', 'U_RB V+'), ('C107', '-3V3_A_CH1', 'A', 'C(U_RB)−', '100nF', 'U_RB V−'),
       ('C201', '+5V_A_CH1', 'A', 'C_DAC', '100nF', 'U5 VDD'), ('C202', 'VREF_BUF_A', 'A', 'C_VREF', '100nF', 'U5 VREF 핀'),
       ('C208', 'VREF_BUF_A', 'A', 'C_VREF2', '10µF', 'U5 VREF 핀'),
       ('C204', '+9V_A_CH1', 'A', 'C(U3)+', '100nF', 'U3 V+'), ('C205', '-3V3_A_CH1', 'A', 'C(U3)−', '100nF', 'U3 V−'),
       ('C301', '+5V_A_CH1', 'A', 'C_INA', '100nF', 'U6 VS'), ('C302', '+9V_A_CH1', 'A', 'C(U7)+', '100nF', 'U7 V+'),
       ('C303', '-3V3_A_CH1', 'A', 'C(U7)−', '100nF', 'U7 V−'), ('C504', '+9V_A_CH1', 'A', 'C(U_S)+', '100nF', 'U_S V+'),
       ('C505', '-3V3_A_CH1', 'A', 'C(U_S)−', '100nF', 'U_S V−'),
       ('C401', '+10V5_CH1', 'P', 'C1', '100nF', 'U1 V+'), ('C402', '+10V5_CH1', 'P', 'C2', '10µF', 'U1 V+'),
       ('C403', '-3V3', 'P', 'C3', '100nF', 'U1 V−'), ('C404', '-3V3', 'P', 'C4', '10µF', 'U1 V−'),
       ('C509', '+3V3_ADC', 'A', 'C_OP', '100nF', 'U_BUF1 V+'), ('C1326', '+3V3_ADC', 'A', 'C(U_BIAS)', '100nF', 'U_BIAS V+')]
y0 = Y0D = 2330
T(60, y0 - 50, '전원 디커플링 — 각 IC 전원 핀 바로 옆에 배치 (아날로그 IC는 AGND, LMH6321 U1은 GND_PWR)', 'th')
for i, (ref, rn, g, dn, val, where) in enumerate(dec):
    x = 80 + (i % 19) * 128
    y0 = Y0D + (i // 19) * 150
    if rn == 'VREF_BUF_A':
        W((x, y0), (x, y0 - 10)); flag((x, y0 - 10), 'VREF_BUF_A', 'u')
    else:
        rail((x, y0), rn, 'u' if not rn.startswith('-') else 'u')
    C(ref, (x, y0), (x, y0 + 60), dn, val, at=(x + 16, y0 + 18, 'start'))
    T(x + 16, y0 + 56, where, 'tr')
    gnd((x, y0 + 60), g)

# ======================= connectivity check =======================
def on_seg(p, s):
    (x1, y1), (x2, y2) = s
    if x1 == x2 == p[0]: return min(y1, y2) <= p[1] <= max(y1, y2)
    if y1 == y2 == p[1]: return min(x1, x2) <= p[0] <= max(x1, x2)
    return False
def build():
    par = {}
    def f(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    def u(a, b): par[f(a)] = f(b)
    for i, s in enumerate(segs):
        for e in s:
            for j, t in enumerate(segs):
                if j != i and on_seg(e, t): u(('s', i), ('s', j))
    for key, p in pins.items():
        f(('p', key))
        for j, t in enumerate(segs):
            if on_seg(p, t): u(('p', key), ('s', j))
        for k2, p2 in pins.items():
            if k2 != key and p2 == p: u(('p', key), ('p', k2))
    for p, n in names:
        u(('n', p, n), ('name', n))
        for j, t in enumerate(segs):
            if on_seg(p, t): u(('n', p, n), ('s', j))
        for key, p2 in pins.items():
            if p2 == p: u(('n', p, n), ('p', key))
    return f
exp = json.load(open(EXP))
SHEETS = {'ref', 'dac_loop', 'ilim', 'output', 'sense', 'readback', 'ldo_ch'}
NONPOLAR = {'R', 'C', 'Polyfuse', 'NetTie_2', 'D_TVS', 'Crystal', 'FerriteBead'}
CHFILT = {'R701', 'R702', 'R703', 'C703', 'C704', 'C705', 'C706'}
comps = [c for c in exp['comps'] if c[0] in SHEETS or c[1] in CHFILT]
netpins = defaultdict(list)
for sh, ref, sym, val, dn, pmap, dnp in comps:
    for num, net in pmap.items():
        if net != 'NC': netpins[net].append((ref, num))
# pass 1: orient non-polar parts (drawing pin numbering is arbitrary for them)
f = build()
swapped = []
for sh, ref, sym, val, dn, pmap, dnp in comps:
    if sym in NONPOLAR and (ref, '1') in pins and (ref, '2') in pins:
        r1, r2 = f(('p', (ref, '1'))), f(('p', (ref, '2')))
        o1 = [k for k in netpins[pmap['1']] if k[0] != ref and k in pins]
        o2 = [k for k in netpins[pmap['2']] if k[0] != ref and k in pins]
        good = sum(f(('p', k)) == r1 for k in o1) + sum(f(('p', k)) == r2 for k in o2)
        swap = sum(f(('p', k)) == r2 for k in o1) + sum(f(('p', k)) == r1 for k in o2)
        if swap > good:
            pins[(ref, '1')], pins[(ref, '2')] = pins[(ref, '2')], pins[(ref, '1')]; swapped.append(ref)
# pass 2: check from scratch
f = build()
errs = []; total = 0
for sh, ref, sym, val, dn, pmap, dnp in comps:
    if ref not in dn_of: errs.append(f'missing part {ref}'); continue
    for num, net in pmap.items():
        if net == 'NC': continue
        total += 1
        if (ref, num) not in pins: errs.append(f'missing pin {ref}.{num}')
cl_net = {}
for net, lst in netpins.items():
    roots = {f(('p', k)) for k in lst if k in pins}
    if len(roots) != 1: errs.append(f'net {net} split into {len(roots)} pieces')
    for r in roots:
        if r in cl_net and cl_net[r] != net: errs.append(f'nets {net} and {cl_net[r]} shorted')
        cl_net[r] = net
for p, n in names:
    r = f(('n', p, n))
    if r not in cl_net: errs.append(f'label {n} at {p} touches no expected net')
    elif cl_net[r] != n: errs.append(f'label {n} at {p} sits on net {cl_net[r]}')
allexp = {k for v in netpins.values() for k in v}
for k in pins:
    if k not in allexp: errs.append(f'drawn pin not in netlist {k}')
for i, s in enumerate(segs):
    for e in s:
        cnt = sum(1 for j, t in enumerate(segs) if j != i and on_seg(e, t)) + sum(1 for p in pins.values() if p == e) + sum(1 for p, n in names if p == e)
        if cnt == 0: errs.append(f'dangling wire end {e}')
print('parts', len(dn_of), 'pins checked', total, 'nets', len(netpins), 'errors', len(errs), 'orientation-swapped', len(swapped))
for e in errs: print('  ', e)

# ======================= render =======================
def junctions():
    out = set()
    allpts = [e for s in segs for e in s] + list(pins.values())
    for p in set(allpts):
        n = 0
        for s in segs:
            if on_seg(p, s): n += 1 if p in s else 2
        if any(pp == p for pp in pins.values()): n += 1
        if n >= 3: out.add(p)
    return out
def crossings():
    hs = [s for s in segs if s[0][1] == s[1][1]]; vs = [s for s in segs if s[0][0] == s[1][0]]
    out = defaultdict(list)
    for h in hs:
        y = h[0][1]; xa, xb = sorted((h[0][0], h[1][0]))
        for v in vs:
            x = v[0][0]; ya, yb = sorted((v[0][1], v[1][1]))
            if xa < x < xb and ya < y < yb: out[h].append(x)
    return out
cr = crossings()
wires = []
for s in segs:
    (x1, y1), (x2, y2) = s
    if s in cr:
        xs = sorted(cr[s], reverse=x1 > x2)
        d = f'M{x1} {y1}'
        sg = 1 if x2 > x1 else -1
        for x in xs: d += f'H{x - sg*7}a7 7 0 0 {1 if sg > 0 else 0} {sg*14} 0'
        d += f'H{x2}'
        wires.append(f'<path class="w" d="{d}"/>')
    else:
        wires.append(f'<path class="w" d="M{x1} {y1}L{x2} {y2}"/>')
dots = ''.join(f'<circle class="dot" cx="{x}" cy="{y}" r="3.6"/>' for x, y in junctions())
regions = [(40, 40, 760, 350, '시트 1-1 기준전압·버퍼'), (790, 0, 1300, 450, '시트 1 DAC·정밀 루프'),
           (1300, 200, 2240, 470, '시트 3 출력 버퍼·보호', 'b'), (960, 485, 1620, 960, '시트 2 정밀 전류 제한'),
           (1630, 510, 2380, 1090, '시트 3-1 4선식 Sense 입력'), (60, 1010, 900, 1430, '시트 3 보드 온도 센서 — 보드 1장에 1개, LMH6321 줄 가운데'), (60, 1450, 980, 1940, '시트 4 채널 +10.5 V LDO — EN으로 채널 켜기·끄기'), (60, 1960, 980, 2230, '시트 5-3 채널 아날로그 전원 필터 — 공용 레일 → 채널 1 (보드에 8세트)'), (1020, 1100, 2530, 2260, '시트 3-2 정밀 리드백 ADC — MCP3564R ×2 (보드 1장에 1개) + 채널 버퍼 U502 (시트 3-1)')]
reg = ''.join(f'<rect class="reg" x="{r[0]}" y="{r[1]}" width="{r[2]-r[0]}" height="{r[3]-r[1]}" rx="6"/><text class="treg" x="{r[0]+10}" y="{r[3]-8 if r[5:] == ('b',) else r[1]+18}">{esc(r[4])}</text>' for r in regions)
W_, H_ = 2560, 2630
body = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" id="sch" role="img" aria-label="채널 1 통합 회로도">'
        + reg + ''.join(cab) + ''.join(wires) + ''.join(svg) + dots + ''.join(lab) + '</svg>')
open(OUT, 'w').write(body)
json.dump({'errors': errs, 'pins': total, 'parts': len(dn_of)}, open(OUT + '.json', 'w'))
