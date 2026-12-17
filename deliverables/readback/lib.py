import json, sys, html
from collections import defaultdict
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
    L = 20 if kind in ('R', 'F') else 12 if kind == 'X' else 4
    if vert:
        s = 1 if y2 > y1 else -1
        svg.append(f'<path class="{cls}" d="M{x1} {y1}V{my - s*L} M{x1} {my + s*L}V{y2}"/>')
        if kind in ('R', 'F'):
            svg.append(f'<rect class="{cls} body" x="{mx-7}" y="{my-20}" width="14" height="40"/>')
            if kind == 'F': svg.append(f'<path class="{cls}" d="M{mx-12} {my+14}L{mx+12} {my-14}"/>')
        elif kind == 'C':
            svg.append(f'<path class="{cls} plate" d="M{mx-13} {my-4}H{mx+13} M{mx-13} {my+4}H{mx+13}"/>')
        elif kind == 'NT':
            svg.append(f'<path class="{cls} plate" d="M{mx-8} {my-4}H{mx+8}V{my+4}H{mx-8}Z"/>')
        tx, ty, anc = mx + 16, my - 10, 'start'
    else:
        s = 1 if x2 > x1 else -1
        svg.append(f'<path class="{cls}" d="M{x1} {y1}H{mx - s*L} M{mx + s*L} {y1}H{x2}"/>')
        if kind in ('R', 'F'):
            svg.append(f'<rect class="{cls} body" x="{mx-20}" y="{my-7}" width="40" height="14"/>')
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

def opamp(ref, x0, yc, dn, val, face='r', top='-', at=None):
    """OPA189 SOIC-8: 2 -IN, 3 +IN, 6 OUT, 7 V+, 4 V-. x0 = input side."""
    dn_of[ref] = dn
    s = 1 if face == 'r' else -1
    xa = x0 + s * 100
    svg.append(f'<path class="ic" d="M{x0} {yc-50}V{yc+50}L{xa} {yc}Z"/>')
    yt, yb = yc - 25, yc + 25
    pm = {'-': 2, '+': 3}
    other = '+' if top == '-' else '-'
    for sign, yy in ((top, yt), (other, yb)):
        P(ref, pm[sign], (x0, yy)); T(x0 + s * 8, yy + 5, '−' if sign == '-' else '+', 'tps', 'middle')
        T(x0 - s * 4, yy - 4, str(pm[sign]), 'tpn', 'end' if s == 1 else 'start')
    P(ref, 6, (xa, yc)); T(xa + s * 4, yc - 5, '6', 'tpn', 'start' if s == 1 else 'end')
    xp = x0 + s * 40
    P(ref, 7, (xp, yc - 30)); P(ref, 4, (xp, yc + 30))
    T(xp + 5, yc - 33, '7', 'tpn'); T(xp + 5, yc + 41, '4', 'tpn')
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


def on_seg(p, s):
    (x1, y1), (x2, y2) = s
    if x1 == x2: return p[0] == x1 and min(y1, y2) <= p[1] <= max(y1, y2)
    return p[1] == y1 and min(x1, x2) <= p[0] <= max(x1, x2)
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
def render(W_, H_, label, extra_pre='', regions=()):
    cr = crossings(); wires = []
    for s in segs:
        (x1, y1), (x2, y2) = s
        if s in cr:
            xs = sorted(cr[s], reverse=x1 > x2); d = f'M{x1} {y1}'; sg = 1 if x2 > x1 else -1
            for x in xs: d += f'H{x - sg*7}a7 7 0 0 {1 if sg > 0 else 0} {sg*14} 0'
            d += f'H{x2}'; wires.append(f'<path class="w" d="{d}"/>')
        else: wires.append(f'<path class="w" d="M{x1} {y1}L{x2} {y2}"/>')
    dots = ''.join(f'<circle class="dot" cx="{x}" cy="{y}" r="3.6"/>' for x, y in junctions())
    reg = ''.join(f'<rect class="reg" x="{a}" y="{b}" width="{c-a}" height="{d-b}" rx="6"/><text class="treg" x="{a+10}" y="{b+18}">{esc(t)}</text>' for a, b, c, d, t in regions)
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" class="sch" role="img" aria-label="{esc(label)}">'
           + reg + extra_pre + ''.join(wires) + ''.join(svg) + dots + ''.join(lab) + '</svg>')
    return out
def reset():
    segs.clear(); pins.clear(); names.clear(); svg.clear(); lab.clear(); dn_of.clear()
