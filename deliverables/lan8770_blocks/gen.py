"""블록별 회로도 페이지 생성기: python3 gen.py -> index.html (배선을 KiCad 넷리스트와 대조한 뒤에만 만든다)"""
import json, pathlib, re, sys
sys.dont_write_bytecode=True
from draw import NET, PNAME, BOM, NETS, WHY, W, cls, e
from blocks import B
from content import DOC, EXPL
here=pathlib.Path(__file__).resolve().parent
svgs={b.id:b.svg() for b in B}
seen={(r,p) for b in B for r,p,_,_ in b.pins if r!='nc'}
miss=[k for k,v in NET.items() if k not in seen and not v.startswith('unconnected')]; assert not miss,('도면에 없는 핀',miss)
assert set(BOM)=={r for b in B for r in b.refs}
# ---------- 100핀 배치도 ----------
home={}
for b in B:
    for r,p,_,_ in b.pins:
        if r=='U1' and b.id!='clock': home.setdefault(p,b.id)
G={'mcu-power':'q1','mcu-system':'q2','rmii':'q3','tc10':'q4','clock':'q4','can':'q6','uart':'q5','rs485':'q7','led':'q8','switch':'q8'}
home['66']='clock'
def pinmap():
    x0,y0,S,st=310,150,620,22; o=[f'<rect class="body" x="{x0}" y="{y0}" width="{S}" height="{S}"/><circle cx="{x0+22}" cy="{y0+22}" r="7" class="solid"/><text x="{x0+S/2}" y="{y0+S/2-6}" text-anchor="middle" class="big">STM32H743VIT6</text><text x="{x0+S/2}" y="{y0+S/2+22}" text-anchor="middle" class="vl">LQFP-100, 위에서 본 모습</text>']
    for i in range(100):
        p=str(i+1); sd,k=divmod(i,25); t=x0 and 46+k*st; n=NET['U1',p]; nc=n.startswith('unconnected'); nm=PNAME['U1',p]; c=G.get(home.get(p),'q0') if not nc else 'q0'
        tx=nm if nc else (nm if n in('GND','+3V3','VDDA') or n in nm or nm.startswith('VCAP') else f'{nm}  {n}')
        a={0:(x0,y0+t,0,'end',-1),1:(x0+t,y0+S,-90,'end',-1),2:(x0+S,y0+S-t,0,'start',1),3:(x0+S-t,y0,-90,'start',1)}[sd]
        x,y,rot,an,d=a
        o.append(f'<g class="pin {c}{" free" if nc else ""}"{"" if nc else f""" data-net="{e(n)}" """} transform="translate({x} {y}) rotate({rot})"><rect class="pad" x="{0 if d>0 else -16}" y="-7" width="16" height="14"/><text x="{d*21}" y="5" text-anchor="{an}">{e(tx)}</text><text class="no" x="{-d*7}" y="5" text-anchor="{"end" if d>0 else "start"}">{p}</text></g>')
    return f'<svg viewBox="0 0 {W} 920" role="img" aria-label="STM32H743VIT6 100핀 배치도">'+''.join(o)+'</svg>'
# ---------- 전체 구성 ----------
def overview():
    o=[]
    def bx(id,x,y,w,h,t,sub,c=''):
        o.append(f'<a href="#{id}" class="ov {c}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/><text x="{x+w/2}" y="{y+h/2-(len(sub)-1)*9-3 if sub else y+h/2+5}" text-anchor="middle" class="ti">{t}</text>'+''.join(f'<text x="{x+w/2}" y="{y+h/2-(len(sub)-1)*9+17+i*18}" text-anchor="middle" class="vl">{z}</text>' for i,z in enumerate(sub))+'</a>')
    def ln(p,c,t='',tx=0,ty=0,an='middle',ar='e'):
        o.append(f'<path class="wire {c}" d="M'+'L'.join(f'{a} {b}' for a,b in p)+f'" marker-end="url(#ar)"{" marker-start=%surl(#ar)%s"%(chr(34),chr(34)) if ar=="b" else ""}/>'+(f'<text x="{tx}" y="{ty}" text-anchor="{an}" class="nl">{t}</text>' if t else ''))
    o.append('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" style="fill:context-stroke;stroke:none"/></marker></defs>')
    bx('power-in',40,30,300,84,'전원 입력과 자동 선택',['J16 외부 5 V, J20 USB-C','U6 TPS2116'],'y'); bx('ldo',480,30,260,84,'3.3 V 전원',['U4 AZ1117'],'y'); ln([(340,72),(480,72)],'p5','+5V',410,62)
    ln([(740,72),(880,72)],'p3','+3V3',810,62); o.append('<text x="892" y="77" class="nt">MCU, LAN8770 모듈, U3, U5, Y1</text>')
    o.append('<a href="#mcu-pins" class="ov m"><rect x="480" y="190" width="260" height="440"/><text x="610" y="395" text-anchor="middle" class="big">STM32H743VIT6</text><text x="610" y="421" text-anchor="middle" class="vl">U1, LQFP-100</text></a>')
    ln([(610,114),(610,190)],'p3')
    for y,id,t,sub,l in ((200,'uart','UART 헤더 (PC 연결)',['J18, 3.3 V 신호'],'USART1'),(370,'can','CAN FD 포트',['U3 TCAN337G, J15'],'FDCAN1'),(540,'rs485','RS-485 포트',['U5 ST1480AB, J19'],'UART4')): bx(id,40,y,300,84,t,sub); ln([(340,y+42),(480,y+42)],'sg',l,410,y+32,ar='b')
    bx('rmii',900,200,300,130,'LAN8770 모듈 소켓',['J10–J13','EVB-LAN8770-RMII','100BASE-T1']); ln([(740,232),(900,232)],'sg','RMII',820,222,ar='b'); ln([(740,290),(900,290)],'sg','MDC, MDIO, 리셋',820,280,ar='b')
    bx('clock',900,390,300,84,'50 MHz 클록',['Y1 발진기'],); ln([(900,432),(740,432)],'ck','REF_CLK',820,422); ln([(1050,390),(1050,330)],'ck','PHY_CLK',1062,366,'start')
    bx('mcu-system',900,500,300,70,'크리스털, 리셋, 부트, SWD',['X1 25 MHz, SW4, JP2, J17']); ln([(900,535),(740,535)],'sg')
    bx('led',900,590,140,70,'LED 3개',['LED1–LED3']); bx('switch',1060,590,140,70,'스위치 3개',['SW1–SW3']); ln([(740,612),(900,612)],'sg'); ln([(1130,660),(1130,680),(700,680),(700,630)],'sg')
    return f'<svg viewBox="0 0 {W} 710" role="img" aria-label="보드 전체 구성도">'+''.join(o)+'</svg>'
# ---------- 표 ----------
num=lambda r:(re.match('[A-Z]+',r)[0],int(re.search(r'\d+',r)[0]))
def table(b):
    g={}
    for r in sorted(b.refs,key=num):
        if r=='U1' and b.id not in('mcu-power',): continue
        g.setdefault((BOM[r]['v'],BOM[r]['s'],BOM[r]['m'],WHY[r],BOM[r]['dnp']),[]).append(r)
    rows=''.join(f'<tr><th scope="row">{", ".join(rs)}</th><td>{e(v)}{" <b class=no>미실장</b>" if d else ""}</td><td>{e(s) if m=="-" else e(m)}</td><td>{e(w)}</td></tr>' for (v,s,m,w,d),rs in g.items())
    return f'<div class="scroll"><table><thead><tr><th>부품</th><th>값</th><th>품번 예시 또는 사양</th><th>역할</th></tr></thead><tbody>{rows}</tbody></table></div>'
sec=''.join(f'<section id="{b.id}"><h2>{e(b.title)}</h2><p>{e(b.intro)}</p><div class="sheet scroll">{svgs[b.id]}</div><div class="how"><h3>동작 설명</h3><p>{e(EXPL[b.id])}</p></div><div class="under"><div><h3>확인할 점</h3><ul>{"".join(f"<li>{e(n)}</li>" for n in b.notes)}</ul></div><div><h3>부품</h3>{table(b)}</div></div></section>' for b in B)
key=[('q1','전원, 접지','mcu-power'),('q2','클록, 리셋, 부트, SWD','mcu-system'),('q3','이더넷 (RMII)','rmii'),('q4','클록 출력, TC10 옵션','clock'),('q5','UART 헤더','uart'),('q6','CAN FD','can'),('q7','RS-485','rs485'),('q8','LED, 스위치','led')]
free=sum(1 for i in range(100) if NET['U1',str(i+1)].startswith('unconnected'))
pins=f'<section id="mcu-pins"><h2>MCU 핀 배치</h2><p>100핀 중 {100-free}개를 쓰고 {free}개가 비어 있습니다. 흐린 핀은 나중에 쓸 수 있습니다.</p><p class="key">{"".join(f"<a href=#{i}><i class={c}></i>{t}</a>" for c,t,i in key)}</p><div class="sheet scroll">{pinmap()}</div></section>'
nav=[('overview','전체 구성')]+[(b.id,b.title) for b in B]; nav.insert(3,('mcu-pins','MCU 핀 배치')); assert set(EXPL)=={b.id for b in B}
sec+=''.join(f'<section id="{i}" class="doc"><h2>{t}</h2>{h}</section>' for i,t,h in DOC)
nav2=[(i,t) for i,t,_ in DOC]
i=sec.index('<section id="mcu-power">'); sec=sec[:i]+pins+sec[i:]
conn={}
for (r,p),n in NET.items():
    if not n.startswith('unconnected'): conn.setdefault(n,[]).append((r,p,PNAME[r,p]))
data={n:[NETS.get(n,''),[f'{r}.{p}'+(f' {f}' if f and r[0]=='U' and f!=p else '') for r,p,f in sorted(v,key=lambda t:num(t[0]))]] for n,v in conn.items()}
page=(here/'template.html').read_text()
for a,c in (('<!--NAV-->','<h2>회로</h2>'+''.join(f'<a href="#{i}">{e(t)}</a>' for i,t in nav)+'<h2>CubeMX와 펌웨어</h2>'+''.join(f'<a href="#{i}">{e(t)}</a>' for i,t in nav2[:4])+'<h2>시험과 자료</h2>'+''.join(f'<a href="#{i}">{e(t)}</a>' for i,t in nav2[4:])),('<!--OVERVIEW-->',overview()),('<!--SECTIONS-->',sec),('/*NETS*/null',json.dumps(data,ensure_ascii=False).replace('</','<\\/'))): assert page.count(a)==1,a; page=page.replace(a,c)
(here/'index.html').write_text(page)
print(f'블록 {len(B)}개, 부품 {len(BOM)}개, 연결 핀 {sum(len(v) for v in conn.values())}개 모두 넷리스트와 일치. index.html {len(page.encode())//1024} KB')
