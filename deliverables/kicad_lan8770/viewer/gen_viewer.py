"""웹 회로도 생성기: python3 gen_viewer.py -> index.html
KiCad가 내보낸 SVG를 바탕에 쓰고, 생성기의 좌표와 넷리스트로 누를 수 있는 부품·배선 층을 얹는다."""
import csv, json, pathlib, re, shutil, subprocess, sys, tempfile, html
import xml.etree.ElementTree as E
from collections import defaultdict
sys.dont_write_bytecode=True
here=pathlib.Path(__file__).resolve().parent; K=here.parent; N='LAN8770_H743_Board'; U=2.54
from info import SHEETS, KO, NETS, PARTS as WHY
# ---------- 생성기를 임시 폴더에서 실행해 좌표를 얻는다 (프로젝트 파일은 건드리지 않음) ----------
tmp=pathlib.Path(tempfile.mkdtemp())
for f in ('gen_lan8770_board.py','bom.py'): shutil.copy(K/f,tmp)
sys.path.insert(0,str(tmp)); G={'__name__':'gen','__file__':str(tmp/'gen_lan8770_board.py')}
exec(compile((tmp/'gen_lan8770_board.py').read_text(),'gen','exec'),G)
assert (tmp/N/'mcu.kicad_sch').read_text()==(K/N/'mcu.kicad_sch').read_text(),'회로도가 생성기와 다름'
subprocess.run(['kicad-cli','sch','export','svg','-e','-n','-o',tmp/'svg',K/N/f'{N}.kicad_sch'],check=True,stdout=subprocess.DEVNULL)
# ---------- 넷리스트 ----------
nl=(K/f'{N}.net').read_text(); netof={}; pinname={}
for b in re.split(r'\n    \(net \(code',nl)[1:]:
    name=re.search(r'\(name "([^"]+)"\)',b)[1]
    for r,p,fn in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)(?: \(pinfunction "([^"]*)"\))?',b): netof[r,p]=name; pinname[r,p]=fn
short=lambda n: re.sub(r'^/\w+/','',n)
# ---------- SVG 정리 ----------
rnd=lambda s: re.sub(r'-?\d+\.\d+',lambda m:f'{float(m[0]):.2f}'.rstrip('0').rstrip('.'),s)
q=lambda e:e.tag.split('}')[-1]
seen_ko=set()
def conv(path):
    out=[]; paths=defaultdict(list)
    def css(s,cur):
        c=dict(cur)
        for k,v in re.findall(r'([\w-]+)\s*:\s*([^;]+)',s or ''): c[k]=v.strip()
        return c
    def flush():
        for (cls,w,fill,tr),ds in paths.items():
            out.append(f'<path class="{cls}{" f" if fill else ""}" stroke-width="{w}"{tr} d="{"".join(ds)}"/>')
        paths.clear()
    def walk(e,cur,tr):
        t=q(e)
        if t=='g' and e.get('class')=='stroked-text': return
        cur=css(e.get('style'),cur); tr=tr+[e.get('transform')] if e.get('transform') and 'scale(1 1)' not in e.get('transform') else tr
        T=f' transform="{rnd(" ".join(tr))}"' if tr else ''
        col='c'+cur.get('stroke','#000000')[1:]; w=rnd(cur.get('stroke-width','0')+'0'); fill=float(cur.get('fill-opacity','1'))>0 and cur.get('fill')!='none'
        if t=='path': paths[col,w,fill,T].append(rnd(' '.join(e.get('d').split())))
        elif t=='rect':
            x,y,W,H=(float(e.get(k)) for k in ('x','y','width','height'))
            if W>290: return
            paths[col,w,fill,T].append(rnd(f'M{x:.4f} {y:.4f}h{W:.4f}v{H:.4f}h{-W:.4f}z'))
        elif t=='circle':
            x,y,r=(float(e.get(k)) for k in ('cx','cy','r')); paths[col,w,fill,T].append(rnd(f'M{x-r:.4f} {y:.4f}a{r:.4f} {r:.4f} 0 1 0 {2*r:.4f} 0.0a{r:.4f} {r:.4f} 0 1 0 {-2*r:.4f} 0.0'))
        elif t=='text':
            s=e.text or ''; over=' text-decoration="overline"' if s.startswith('~{') else ''; s=re.sub(r'~\{([^}]*)\}',r'\1',s)
            c='c'+cur['fill'][1:]; fs=float(e.get('font-size')); L=f' textLength="{rnd(e.get("textLength"))}" lengthAdjust="spacingAndGlyphs"'
            if c=='c0000C2': assert s in KO,('번역 없음',s); seen_ko.add(s); s=KO[s]; L=''; fs*=.96
            else: fs*=1.2  # KiCad 글자는 폭이 넓어, 웹 글꼴을 키워 늘어남을 줄인다
            if not s: return
            flush(); out.append(f'<text class="{c}" x="{rnd(e.get("x"))}" y="{rnd(e.get("y"))}" font-size="{fs:.2f}" text-anchor="{e.get("text-anchor")}"{L}{over}{T}>{html.escape(s)}</text>'); return
        for c in e: walk(c,cur,tr)
    walk(E.parse(path).getroot(),{},[]); flush()
    # 채운 면(심볼 바탕)이 선과 글자 아래로 가도록 앞에 둔다
    return ''.join(sorted(out,key=lambda s:0 if 'cFFFFC2' in s else 1))
# ---------- 부품 정보 ----------
bom={}
for r in list(csv.reader(open(K/f'{N}_BOM.csv',encoding='utf-8-sig')))[1:]:
    for ref in r[1].split(', '): bom[ref]=dict(v=r[4],s=r[5],f=r[6],m=r[7],d=r[8]=='미실장')
parts={}; sheets=[]; wires=0
def bodybox(k):
    b=re.sub(r'\(pin \w+ \w+\s.*?\(number.*?\)\)\s*\)','',G['SYM'][k],flags=re.S); g=b[b.index('(symbol "',10):]
    P=[(float(a),float(c)) for a,c in re.findall(r'\((?:xy|start|mid|end|center) ([-\d.]+) ([-\d.]+)\)',g)]; return [(x/U,y/U) for x,y in P]
for s in G['SH']:
    text='\n'.join(s.o)
    comps={m[2]:(m[1],float(m[3])/U,float(m[4])/U,int(m[5]),m[6]) for m in [re.match(r'\(symbol \(lib_id "([^"]+)"\).*?"Reference" "([^"]+)"',o,re.S) and
          (lambda a,b:(0,a[1],b[1],a[2],a[3],a[4],a[5] or ''))(re.match(r'\(symbol \(lib_id "([^"]+)"\) \(at ([-\d.]+) ([-\d.]+) (\d+)\)(?: \(mirror (\w)\))?',o),re.search(r'"Reference" "([^"]+)"',o)) for o in s.o] if m}
    # 배선을 넷별로 묶기 (끊긴 점은 좌표로 잇는다)
    key=lambda p:(round(p[0],3),round(p[1],3)); par={}
    def find(a):
        par.setdefault(a,a)
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    pts=set()
    lab=[(m[2],m[1]=='global_label',float(m[3])/U,float(m[4])/U,int(m[5])) for m in re.finditer(r'\((label|global_label) "([^"]+)"(?: \(shape \w+\))? \(at ([-\d.]+) ([-\d.]+) (\d+)\)',text)]
    for a,b in s.wires: pts|={key(a),key(b)}
    pinpt=[(r,n,*p) for r in s.pos for n,p in s.pos[r].items()]; pts|={key(p[2:]) for p in pinpt}|{key(l[2:4]) for l in lab}
    for a,b in s.wires:
        for p in pts:
            if min(a[0],b[0])-1e-3<=p[0]<=max(a[0],b[0])+1e-3 and min(a[1],b[1])-1e-3<=p[1]<=max(a[1],b[1])+1e-3: par[find(p)]=find(key(a))
    name={}
    def put(p,n):
        r=find(key(p)); assert name.setdefault(r,n)==n,(s.file,p,name[r],n)
    for r,n,x,y in pinpt:
        if r[0]!='#' and (r,n) in netof: put((x,y),netof[r,n])
    for r,n,x,y in pinpt:
        if r.startswith('#PWR'): put((x,y),comps[r][0].split(':')[1])
    for t,g,x,y,a in lab:
        r=find(key((x,y))); assert short(name.get(r,t))==t,(t,name.get(r)); 
        name.setdefault(r,next((v for v in netof.values() if short(v)==t),t))
    W=defaultdict(list)
    for a,b in s.wires: W[name[find(key(a))]].append([*a,*b]); wires+=1
    D=lambda v:round(v*U,2)
    nets=[[n,''.join(f'M{D(a)} {D(b)}L{D(c)} {D(d)}' for a,b,c,d in w)] for n,w in W.items()]
    hits=[]
    for t,g,x,y,a in lab:
        w=(len(t)*.42+(1.3 if g else .3)); h=1.0; X,Y=(x,y-h/2) if a==0 else (x-w,y-h/2) if a==180 else (x-h/2,y-w) if a==90 else (x-h/2,y)
        if not g and a in(0,180): Y=y-.95
        hits.append([name[find(key((x,y)))],D(X),D(Y),D(w),D(h)])
    for r,(k,x,y,rot,mir) in comps.items():
        if r.startswith('#PWR'): hits.append([k.split(':')[1],D(x-.9),D(y-.2 if 'GND' in k else y-1.9),D(1.8),D(2.1)])
    cs=[]
    for r,(k,x,y,rot,mir) in comps.items():
        if r[0]=='#': continue
        c,sn=[(1,0),(0,1),(-1,0),(0,-1)][rot//90]; B=[]
        for px,py in bodybox(k):
            rx,ry=px*c-py*sn,px*sn+py*c; B.append((x+(-rx if mir=='y' else rx),y-ry))
        xs,ys=[b[0] for b in B],[b[1] for b in B]; pad=.25
        x0,x1,y0,y1=min(xs)-pad,max(xs)+pad,min(ys)-pad,max(ys)+pad
        cs.append([r,D(x0),D(y0),D(x1-x0),D(y1-y0)])
        pins=[]
        for n,(px,py) in s.pos[r].items():
            net=netof.get((r,n)); assert net,(r,n)
            nm=pinname.get((r,n)) or G['PIN'][k][n][0]; pins.append([n,re.sub(r'~\{([^}]*)\}',r'\1',nm if nm!='~' else ''),'' if net.startswith('unconnected') else net,D(px),D(py)])
        num=lambda n:[int(t) if t.isdigit() else t for t in re.split(r'(\d+)',n)]
        parts[r]=dict(bom[r],t=s.file,w=WHY[r],p=sorted(pins,key=lambda p:num(p[0])))
    al=[p for a,b in s.wires for p in (a,b)]+[(float(m[1])/U,float(m[2])/U) for m in re.finditer(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)',text)]
    x0,y0=min(p[0] for p in al)-1,min(p[1] for p in al)-1; x1,y1=max(p[0] for p in al)+1,max(p[1] for p in al)+1
    if s.file=='mcu': y1+=1
    if s.file=='usb_uart': y1=max(y1,67)
    sheets.append(dict(id=s.file,box=[D(x0),D(y0),D(x1-x0),D(y1-y0)],svg=conv(tmp/'svg'/f'{N}-{s.file}.svg'),nets=nets,hits=hits,parts=cs))
assert set(parts)==set(bom),set(bom)^set(parts)
assert set(KO)==seen_ko,('쓰지 않은 번역',set(KO)-seen_ko)
allnets={p[2] for v in parts.values() for p in v['p'] if p[2]}; drawn={n for s in sheets for n,_ in s['nets']}
assert drawn==allnets,(drawn^allnets)
miss=[n for n in allnets if short(n) not in NETS]; assert not miss,('설명 없는 신호',miss)
# ---------- 한 장에 배치 (mm) ----------
B={s['id']:s for s in sheets}; gap=26
rows=[['power','usb_uart'],['mcu','eth'],['can','io','rs485']]; y=0; Wm=0
for row in rows:
    x=0; h=0
    for k in row: b=B[k]['box']; B[k]['at']=[round(x,2),round(y+16,2)]; x+=b[2]+gap; h=max(h,b[3])
    Wm=max(Wm,x-gap); y+=h+16+gap
order=[s['id'] for s in sheets]
print({k:B[k]['box'][2:] for k in B},'전체',Wm,y-gap,'부품',len(parts),'넷',len(allnets),'배선',wires,'핀',sum(len(v['p']) for v in parts.values()))
base=''.join(f'<g class="sheet" id="s-{s["id"]}" transform="translate({s["at"][0]-s["box"][0]:.2f} {s["at"][1]-s["box"][1]:.2f})"><rect class="paper" x="{s["box"][0]}" y="{s["box"][1]}" width="{s["box"][2]}" height="{s["box"][3]}"/><g class="mark"></g><g class="ink">{s["svg"]}</g><g class="hit"></g></g><text class="title" x="{s["at"][0]}" y="{s["at"][1]-4}">{SHEETS[s["id"]]["t"]}</text>' for s in sheets)
data=dict(size=[round(Wm,1),round(y-gap,1)],order=[k for r in rows for k in r],
  sheets={s['id']:dict(at=s['at'],box=s['box'],nets=s['nets'],hits=s['hits'],parts=s['parts'],**SHEETS[s['id']]) for s in sheets},
  parts=parts,nets={n:[short(n),NETS[short(n)]] for n in sorted(allnets)})
page=(here/'template.html').read_text().replace('<!--SVG-->',base).replace('/*DATA*/null',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
css=page[:page.index('</style>')]; lost=[c for c in set(re.findall(r'class="(c[0-9A-F]{6})',base)) if '.'+c not in css]; assert not lost,('색이 없는 요소',lost)
(here/'index.html').write_text(page); print('index.html',len(page.encode())//1024,'KB'); shutil.rmtree(tmp)
