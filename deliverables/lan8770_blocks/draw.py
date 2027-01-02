"""회로 그리기와 연결 검사. 좌표는 화면 픽셀이고, 핀·선·라벨이 만나는 점으로 연결을 판단한다."""
import csv, html, pathlib, re, sys
from collections import defaultdict
sys.dont_write_bytecode=True
K=pathlib.Path(__file__).resolve().parents[1]/'kicad_lan8770'; N='LAN8770_H743_Board'
sys.path.insert(0,str(K/'viewer')); from info import NETS, PARTS as WHY
short=lambda n: re.sub(r'^/\w+/','',n)
NET={}; PNAME={}
for b in re.split(r'\n    \(net \(code',(K/f'{N}.net').read_text())[1:]:
    n=short(re.search(r'\(name "([^"]+)"\)',b)[1])
    for r,p,fn in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "([^"]*)"\))?',b): NET[r,p]=n; PNAME[r,p]=re.sub(r'~\{([^}]*)\}',r'\1',fn)
BOM={}
for r in list(csv.reader(open(K/f'{N}_BOM.csv',encoding='utf-8-sig')))[1:]:
    for ref in r[1].split(', '): BOM[ref]=dict(v=r[4],s=r[5],f=r[6],m=r[7],dnp=r[8]=='미실장')
e=html.escape; W=1240
def cls(n): return {'+5V':'p5','EXT_5V':'p5','PWR_USB_5V':'p5','PWR_VBUS':'p5','USB_VBUS':'p5','USB_5V_F':'p5','+3V3':'p3','VDDA':'p3','CAN_3V3':'p3','GND':'gn','CLK50':'ck','REF_CLK':'ck','PHY_CLK':'ck','MCO2':'ck'}.get(n,'p5' if n in('Net-(J16-Pin_1)','Net-(Q1-D)') else 'p3' if n=='Net-(Y1-EN)' else 'sg')
class Block:
    def __init__(s,id,title,h,intro,notes): s.id,s.title,s.h,s.intro,s.notes=id,title,h,intro,notes; s.sym=[]; s.seg=[]; s.pins=[]; s.labs=[]; s.txt=[]; s.refs=[]; s.gnds=[]; s.pws=[]
    # ---- 부품 ----
    def _pin(s,ref,nums,x,y):
        for p in str(nums).split(','): s.pins.append((ref,p.strip(),x,y))
    def _t(s,x,y,t,a='start',c=''): return f'<text x="{x}" y="{y}" text-anchor="{a}" class="{c}">{e(t)}</text>'
    def _add(s,ref,g,cl=''):
        if ref not in s.refs: s.refs.append(ref)
        s.sym.append(f'<g class="part{" dnp" if BOM[ref]["dnp"] else ""}" data-ref="{ref}">{g}</g>')
    def two(s,ref,x,y,o='h',flip=False,side='r',val=None):
        """2단자 부품. 핀 간격 60. o=h: 핀 1이 왼쪽, v: 핀 1이 위. flip이면 반대. side: 세로일 때 글자 쪽"""
        k=re.match(r'[A-Z]+',ref)[0]; k={'R':'R','FB':'FB','F':'F','C':'C','D':'TVS','LED':'LED','SW':'SW','JP':'JP'}[k]
        if ref=='D13': k='LED'
        if ref=='C43': k='CP'
        a,b=('2','1') if flip else ('1','2')
        g={'R':'<path d="M-30 0H-20M20 0H30"/><rect x="-20" y="-8" width="40" height="16"/>',
           'FB':'<path d="M-30 0H-20M20 0H30"/><rect x="-20" y="-8" width="40" height="16" class="solid"/>',
           'F':'<path d="M-30 0H30"/><rect x="-20" y="-8" width="40" height="16"/><path d="M-20 0H20"/>',
           'C':'<path d="M-30 0H-4M4 0H30M-4 -14V14M4 -14V14"/>',
           'CP':'<path d="M-30 0H-4M6 0H30M-4 -14V14M12 -14Q-1 0 12 14M-16 -14V-6M-20 -10H-12"/>',
           'TVS':'<path d="M-30 0H30M-10 -11V11M-10 -11H-16M-10 11H-4"/><path class="solid" d="M10 -11L-10 0L10 11Z"/>',
           'LED':'<path d="M-30 0H30M10 -12V12M2 -16L10 -26M10 -26L4 -24M10 -26L9 -20M12 -14L20 -24M20 -24L14 -22M20 -24L19 -18"/><path class="solid" d="M-10 -12L10 0L-10 12Z"/>',
           'SW':'<path d="M-30 0H-14M14 0H30M-16 -14H16M0 -14V-22M-8 -22H8"/><circle cx="-12" cy="0" r="3.5"/><circle cx="12" cy="0" r="3.5"/>',
           'JP':'<path d="M-30 0H-14M14 0H30"/><circle cx="-10" cy="0" r="4.5"/><circle cx="10" cy="0" r="4.5"/><path class="dash" d="M-10 -9Q0 -18 10 -9"/>'}[k]
        rot=90 if o=='v' else 0
        if k=='LED' and flip is False: raise ValueError('LED는 애노드(2)를 앞에')
        g=f'<g transform="translate({x} {y}) rotate({rot})"><rect class="hitbox" x="-26" y="-18" width="52" height="36"/>{g}{"<path class=xx d=M-22-13L22,13M-22,13L22-13 />" if BOM[ref]["dnp"] else ""}</g>'
        v=val or BOM[ref]['v'].replace('LED ','').replace('핀헤더 1×2','점퍼').replace('택트 스위치','스위치')+(' 미실장' if BOM[ref]['dnp'] else '')
        if o=='h': g+=s._t(x,y-(30 if k=='LED' else 27 if k=='SW' else 16),f'{ref}  {v}','middle','rv')
        else:
            q=20 if side=='r' else -20; q+=(12 if k in('LED','SW') else 0)*(1 if side=='r' else -1); an='start' if side=='r' else 'end'; g+=s._t(x+q,y-3,ref,an,'rf')+s._t(x+q,y+15,v,an,'vl')
        s._add(ref,g); d=(30,0) if o=='h' else (0,30); s._pin(ref,a,x-d[0],y-d[1]); s._pin(ref,b,x+d[0],y+d[1])
    def ic(s,ref,x,y,w,h,left=(),right=(),top=(),bottom=(),title=None,sub=None,inside=False):
        g=f'<rect class="body" x="{x}" y="{y}" width="{w}" height="{h}"/>'; t=f'{ref}  {BOM[ref]["v"]}' if title is None else title
        g+=s._t(x+w/2,y+h/2+5 if inside else y-(28 if sub else 12),t,'middle','ti')+(s._t(x+w/2,y-10,sub,'middle','vl') if sub else '')
        num=lambda p:str(p).replace(',',', ')
        for (py,p,n) in left: g+=f'<path d="M{x-20} {py}H{x}"/>'+s._t(x-5,py-6,num(p),'end','pn')+s._t(x+9,py+5,n,'start','nm'); s._pin(ref,p,x-20,py)
        for (py,p,n) in right: g+=f'<path d="M{x+w} {py}H{x+w+20}"/>'+s._t(x+w+5,py-6,num(p),'start','pn')+s._t(x+w-9,py+5,n,'end','nm'); s._pin(ref,p,x+w+20,py)
        for (px,p,n) in top: g+=f'<path d="M{px} {y-20}V{y}"/>'+s._t(px+6,y-6,num(p),'start','pn')+s._t(px,y+18,n,'middle','nm'); s._pin(ref,p,px,y-20)
        for (px,p,n) in bottom: g+=f'<path d="M{px} {y+h}V{y+h+20}"/>'+s._t(px+6,y+h+15,num(p),'start','pn')+s._t(px,y+h-8,n,'middle','nm'); s._pin(ref,p,px,y+h+20)
        s._add(ref,g)
    def pmos(s,ref,x,y):
        """드레인(3) 왼쪽, 소스(2) 오른쪽, 게이트(1) 아래"""
        # P채널: 내부 다이오드는 드레인에서 소스 쪽을 향한다
        g=f'<g transform="translate({x} {y})"><rect class="hitbox" x="-28" y="-20" width="56" height="60"/><circle cx="0" cy="11" r="28" class="body"/><path d="M-30 0H30M-15 0V20M15 0V20M-19 20H-9M-5 20H5M9 20H19M-19 27H19M0 27V50M0 20V11H15M5 -5V5"/><path class="solid" d="M-5 -5L5 0L-5 5ZM0 11L-3 17H3Z"/></g>'
        s._add(ref,g+s._t(x,y-22,f'{ref}  {BOM[ref]["v"]}','middle','rv')); s._pin(ref,3,x-30,y); s._pin(ref,2,x+30,y); s._pin(ref,1,x,y+50)
    def xtal(s,ref,x,y):
        g=f'<g transform="translate({x} {y})"><rect class="hitbox" x="-22" y="-26" width="44" height="52"/><path d="M0 -30V-13M0 13V30M-14 -13H14M-14 13H14M20 0H30M20 -16V16"/><rect x="-14" y="-7" width="28" height="14"/></g>'
        s._add(ref,g+s._t(x-24,y-3,ref,'end','rf')+s._t(x-24,y+15,BOM[ref]['v'],'end','vl')+s._t(x+5,y-17,'1','start','pn')+s._t(x+5,y+28,'3','start','pn')+s._t(x+24,y-6,'2, 4','start','pn')); s._pin(ref,1,x,y-30); s._pin(ref,3,x,y+30); s._pin(ref,'2,4',x+30,y)
    # ---- 선과 이름 ----
    def w(s,*p):
        for a,b in zip(p,p[1:]):
            assert a[0]==b[0] or a[1]==b[1],(s.id,a,b)
            if a!=b: s.seg.append((a,b))
    def gnd(s,x,y): s.labs.append(('GND',x,y)); s.gnds.append((x,y))
    def pwr(s,x,y,n): s.labs.append((n,x,y)); s.pws.append((x,y,n))
    def lab(s,x,y,n,a='middle'): s.labs.append((n,x,y)); s.txt.append((n,s._t(x,y-7,n,a,'nl')))
    def tag(s,x,y,n,d='r',to=''):
        s.labs.append((n,x,y)); w=len(n)*8.6+16; X=1 if d=='r' else -1
        s.txt.append((n,f'<path class="tag" d="M{x} {y}l{X*9} -11h{X*w}v22h{-X*w}z"/>'+s._t(x+X*(12+w/2-4),y+5,n,'middle','nl')+(s._t(x+X*(w+16),y+5,to,'start' if d=='r' else 'end','nt') if to else '')))
    def nc(s,x,y): s.sym.append(f'<path class="ncx" d="M{x-5} {y-5}l10 10m0 -10l-10 10"/>'); s.pins.append(('nc','',x,y))
    def note(s,x,y,t,a='start'): s.sym.append(s._t(x,y,t,a,'nt'))
    def drop(s,ref,x,y,flip=False,h=100,**k):
        """레일 y에서 아래로 매달아 GND로"""
        s.two(ref,x,y+h//2-5,'v',flip,**k); s.w((x,y),(x,y+h//2-35)); s.w((x,y+h//2+25),(x,y+h)); s.gnd(x,y+h)
    # ---- 연결 추출과 검사 ----
    def solve(s):
        pts={(x,y) for _,_,x,y in s.pins}|{(x,y) for _,x,y in s.labs}|{q for g in s.seg for q in g}; par={p:p for p in pts}
        def f(a):
            while par[a]!=a: a=par[a]
            return a
        on=lambda p,a,b: min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
        for a,b in s.seg:
            for p in pts:
                if on(p,a,b): par[f(p)]=f(a)
        nets=defaultdict(set); grp=defaultdict(list)
        for r,p,x,y in s.pins:
            if r=='nc': continue
            n=NET[r,p]; grp[f((x,y))].append((r,p))
            nets[f((x,y))].add('NC' if n.startswith('unconnected') else n)
        for n,x,y in s.labs: nets[f((x,y))].add(n)
        for g,v in nets.items(): assert len(v)==1,(s.id,'서로 다른 신호가 이어짐',v,grp[g])
        s.name={g:next(iter(v)) for g,v in nets.items()}
        # 같은 신호가 한 블록에서 끊겨 있으면 양쪽에 이름이 있어야 한다
        labeled={f((x,y)) for _,x,y in s.labs}; by=defaultdict(list)
        for g,n in s.name.items(): by[n].append(g)
        for n,gs in by.items():
            if n!='NC' and len(gs)>1: assert all(g in labeled for g in gs),(s.id,'끊긴 신호에 이름 없음',n,[grp[g] for g in gs])
        s.net_of=lambda p:s.name[f(p)]
        for a,b in s.seg: assert f(a) in s.name,(s.id,'떠 있는 선',a,b)
        ncp={f((x,y)) for r,_,x,y in s.pins if r=='nc'}
        for r,p,x,y in s.pins:
            if r!='nc' and s.name[f((x,y))]=='NC': assert f((x,y)) in ncp,(s.id,'NC 표시 없음',r,p)
        deg=defaultdict(int)
        for p in pts:
            for a,b in s.seg:
                if on(p,a,b): deg[p]+=1 if p in(a,b) else 2
        for p in {(x,y) for r,_,x,y in s.pins if r!='nc'}: deg[p]+=1
        for p in {(x,y) for x,y in s.gnds}|{(x,y) for x,y,_ in s.pws}: deg[p]+=1
        s.dots=[p for p,d in deg.items() if d>=3]
    def svg(s):
        s.solve(); W_=defaultdict(list)
        for a,b in s.seg: W_[s.net_of(a)].append(f'M{a[0]} {a[1]}L{b[0]} {b[1]}')
        o=[]
        for n,d in W_.items(): d=''.join(d); o.append(f'<g class="net {cls(n)}"'+('' if n=='NC' else f' data-net="{e(n)}"')+f'><path class="hl" d="{d}"/><path class="wire" d="{d}"/><path class="hit" d="{d}"/>'+''.join(f'<circle cx="{p[0]}" cy="{p[1]}" r="4"/>' for p in s.dots if s.net_of(p)==n)+'</g>')
        o+=s.sym
        for x,y in s.gnds: o.append(f'<g class="net gn" data-net="GND"><path class="wire" d="M{x} {y}v6M{x-12} {y+6}h24M{x-7} {y+11}h14M{x-3} {y+16}h6"/></g>')
        for x,y,n in s.pws: o.append(f'<g class="net {cls(n)}" data-net="{n}"><path class="wire" d="M{x} {y}V{y-14}M{x-11} {y-14}h22"/>{s._t(x,y-20,n,"middle","nl")}</g>')
        for n,t in s.txt: o.append(f'<g class="net {cls(n)}" data-net="{e(n)}">{t}</g>')
        return f'<svg viewBox="0 0 {W} {s.h}" role="img" aria-label="{e(s.title)} 회로도">'+''.join(o)+'</svg>'
