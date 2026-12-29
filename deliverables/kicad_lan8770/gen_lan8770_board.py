"""LAN8770_H743_Board KiCad 7 회로도 생성기: python3 gen_lan8770_board.py
좌표 단위는 2.54 mm(1 = 100 mil). 심볼은 KiCad 표준 라이브러리에서 읽는다."""
import json, math, os, re, uuid
P='LAN8770_H743_Board'; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),P); os.makedirs(OUT,exist_ok=True)
NS=uuid.UUID('6f1d0b7e-8770-4743-8000-000000000001'); _n=[0]
def U(): _n[0]+=1; return str(uuid.uuid5(NS,str(_n[0])))
ROOT=U()
LIBDIR='/usr/share/kicad/symbols/'
_t={}
def raw(lib,n):
    t=_t.setdefault(lib,open(LIBDIR+lib+'.kicad_sym').read()); i=t.find(f'\n  (symbol "{n}"')+3; assert i>3,(lib,n)
    d=0; q=False
    for j in range(i,len(t)):
        c=t[j]
        if c=='"' and t[j-1]!='\\': q=not q
        if not q:
            d+=(c=='(')-(c==')')
            if d==0: return t[i:j+1]
def libsym(lib,n):
    b=raw(lib,n); m=re.search(r'\(extends "([^"]+)"',b)
    if m:
        p=m[1]; b=libsym(lib,p); b=b.replace(f'(symbol "{p}"',f'(symbol "{n}"',1); b=re.sub(rf'\(symbol "{re.escape(p)}_(\d+_\d+)"',rf'(symbol "{n}_\1"',b)
        b=b.replace(f'(property "Value" "{p}"',f'(property "Value" "{n}"',1)
    return b
def pinmap(b):
    return {m[5]:(m[4],m[1],float(m[2])/2.54,float(m[3])/2.54) for m in re.finditer(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) \d+\).*?\(name "([^"]*)".*?\(number "([^"]*)"',b,re.S)}
SYM={}; PIN={}
f=lambda v:f'{v*2.54:.4f}'.rstrip('0').rstrip('.')
esc=lambda s:s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
FP={'R':'Resistor_SMD:R_0603_1608Metric','C':'Capacitor_SMD:C_0603_1608Metric','FB':'Inductor_SMD:L_0603_1608Metric'}
PARTS=[]
class Sheet:
    def __init__(s,file,title,paper,notes=''):
        s.file,s.title,s.paper=file,title,paper; s.o=[]; s.wires=[]; s.pts=[]; s.used=set(); s.libs=set(); s.uuid=U(); s.pos={}; s.page=0
    def comp(s,ref,lib,name,val,x,y,rot=0,mir='',fp='',dnp=False,rt=None,vt=None,power=False,just=None):
        k=f'{lib}:{name}'; s.libs.add(k)
        if k not in SYM: SYM[k]=libsym(lib,name); PIN[k]=pinmap(SYM[k])
        c,sn=[(1,0),(0,1),(-1,0),(0,-1)][rot//90]; s.pos[ref]={}
        for num,(nm,ty,px,py) in PIN[k].items():
            rx,ry=px*c-py*sn, px*sn+py*c
            if mir=='y': rx=-rx
            s.pos[ref][num]=(x+rx,y-ry)
        if rt is None:
            if name=='FerriteBead': rt,vt,just=(x,y-1.7),(x,y+1.8),''
            elif rot in (90,270) and not power: rt,vt,just=(x,y-1),(x,y+1),''
            else: rt,vt,just=(x+1,y-.45),(x+1,y+.45),'left'
        if vt is None: vt=(rt[0],rt[1]+.9)
        if just is None: just='left'
        ta=90 if rot in (90,270) else 0
        j=f' (justify {just})' if just else ''
        if mir=='y' and just=='left': j=' (justify right)'
        hide=' hide' if ref.startswith('#') else ''
        s.o.append(f'(symbol (lib_id "{k}") (at {f(x)} {f(y)} {rot})'+(f' (mirror {mir})' if mir else '')+f' (unit 1)\n (in_bom {"no" if power else "yes"}) (on_board {"no" if power else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid {U()})\n'
          f' (property "Reference" "{ref}" (at {f(rt[0])} {f(rt[1])} {ta}) (effects (font (size 1.27 1.27)){j}{hide}))\n'
          f' (property "Value" "{esc(val)}{" DNP" if dnp else ""}" (at {f(vt[0])} {f(vt[1])} {ta}) (effects (font (size 1.27 1.27)){j}))\n'
          f' (property "Footprint" "{fp}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))\n (property "Datasheet" "" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)) hide))\n'
          +''.join(f' (pin "{n}" (uuid {U()}))\n' for n in PIN[k])+
          f' (instances (project "{P}" (path "/{ROOT}/{s.uuid}" (reference "{ref}") (unit 1)))))')
        if not power: PARTS.append((ref,val,fp,dnp,k))
        return s
    def p(s,ref,n):
        s.used.add((ref,str(n))); return s.pos[ref][str(n)]
    def w(s,*pts):
        for a,b in zip(pts,pts[1:]):
            if a==b: continue
            assert abs(a[0]-b[0])<1e-6 or abs(a[1]-b[1])<1e-6,(s.file,a,b); s.wires.append((a,b))
    def lab(s,pt,net,side='l',g=False,shape='bidirectional'):
        """side: 글자가 뻗는 방향"""
        ang={'r':0,'u':90,'l':180,'d':270}[side]; j={'r':'left','u':'left','l':'right','d':'right'}[side]
        if g: s.o.append(f'(global_label "{net}" (shape {shape}) (at {f(pt[0])} {f(pt[1])} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {j})) (uuid {U()}) (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(pt[0])} {f(pt[1])} 0) (effects (font (size 1.27 1.27)) hide)))')
        else: s.o.append(f'(label "{net}" (at {f(pt[0])} {f(pt[1])} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {j} bottom)) (uuid {U()}))')
        s.pts.append(pt)
    def stub(s,ref,n,net,side,L=1,g=False,shape='bidirectional'):
        a=s.p(ref,n); d={'r':(L,0),'l':(-L,0),'u':(0,-L),'d':(0,L)}[side]; b=(a[0]+d[0],a[1]+d[1]); s.w(a,b); s.lab(b,net,side,g,shape); return b
    pc=[0]; fc=[0]
    def pwr(s,pt,net,rot=0):
        s.pc[0]+=1; x,y=pt; d={0:(0,1.5) if net=='GND' else (0,-1.5),90:(-2.4,0),270:(2.4,0)}[rot]
        s.comp(f'#PWR{s.pc[0]:03d}','power',net,net,x,y,rot,power=True,rt=(x,y),vt=(x+d[0],y+d[1]),just=''); s.pts.append(pt)
    def flag(s,pt):
        s.fc[0]+=1; x,y=pt; s.comp(f'#FLG{s.fc[0]:02d}','power','PWR_FLAG','PWR_FLAG',x,y,0,power=True,rt=(x,y),vt=(x,y-1.6),just=''); s.pts.append(pt)
    def nc(s,ref):
        seen={s.pos[ref][n] for r,n in s.used if r==ref}
        for n,pt in s.pos[ref].items():
            if pt not in seen: seen.add(pt); s.o.append(f'(no_connect (at {f(pt[0])} {f(pt[1])}) (uuid {U()}))')
    def text(s,x,y,t,size=1.27,bold=False): s.o.append(f'(text "{esc(t)}" (at {f(x)} {f(y)} 0) (effects (font (size {size} {size}){" bold" if bold else ""}) (justify left bottom)) (uuid {U()}))')
    def box(s,x,y,w,h,t):
        s.o.append(f'(rectangle (start {f(x)} {f(y)}) (end {f(x+w)} {f(y+h)}) (stroke (width 0) (type dash)) (fill (type none)) (uuid {U()}))'); s.text(x+.6,y+1.4,t,1.8,True)
    def caps(s,x0,dx,ytop,refs,top,bot='GND',size=''):
        """위쪽 레일에 매단 커패시터 줄. top: 전원 심볼 이름 또는 None(레일만)"""
        ps=[]
        for i,(r,v) in enumerate(refs):
            x=x0+i*dx; s.comp(r,'Device','C',v,x,ytop+3,fp=FPX.get(r,FP['C'])); s.w(s.p(r,1),(x,ytop)); s.w(s.p(r,2),(x,ytop+6)); ps.append(x)
        for a,b in zip(ps,ps[1:]): s.w((a,ytop),(b,ytop)); s.w((a,ytop+6),(b,ytop+6))
        if top: s.pwr((ps[0],ytop),top)
        s.pwr((ps[0],ytop+6),bot)
    def dump(s):
        segs=s.wires; out=[]
        inside=lambda q,a,b: (abs(a[0]-b[0])<1e-6 and abs(q[0]-a[0])<1e-6 and min(a[1],b[1])+1e-6<q[1]<max(a[1],b[1])-1e-6) or (abs(a[1]-b[1])<1e-6 and abs(q[1]-a[1])<1e-6 and min(a[0],b[0])+1e-6<q[0]<max(a[0],b[0])-1e-6)
        rp=lambda q:(round(q[0],4),round(q[1],4))
        pins={rp(q) for r in s.pos for q in s.pos[r].values()}
        # 핀, 다른 선의 끝, 라벨이 선 중간에 닿으면 그 점에서 선을 나눈다 (KiCad는 선 끝에서만 핀을 잇는다)
        cut=pins|{rp(q) for g in segs for q in g}; new=[]
        for a,b in segs:
            ps=sorted({rp(a),rp(b)}|{q for q in cut if inside(q,a,b)}); new+=zip(ps,ps[1:])
        segs=sorted(set(new)); ends={}
        for a,b in segs:
            for q in (a,b): ends[rp(q)]=ends.get(rp(q),0)+1
        for q in set(ends)|pins:
            mid=sum(inside(q,a,b) for a,b in segs)
            if ends.get(q,0)+2*mid+(q in pins)>=3: out.append(f'(junction (at {f(q[0])} {f(q[1])}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')
        for a,b in segs: out.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid {U()}))')
        libs='\n'.join(SYM[k].replace(f'(symbol "{k.split(":")[1]}"',f'(symbol "{k}"',1) for k in sorted(s.libs))
        open(f'{OUT}/{s.file}.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {U()})\n(paper "{s.paper}")\n{tb(s.title)}\n(lib_symbols\n{libs}\n)\n'+'\n'.join(out+s.o)+'\n)\n')
def tb(t): return f'(title_block (title "{t}") (date "2026-12-29") (rev "0.4") (comment 1 "STM32H743ZIT6 + EVB-LAN8770-RMII") (comment 2 "Not yet verified on hardware"))'
FPX={'C49':'Capacitor_SMD:C_0805_2012Metric','C1':'Capacitor_SMD:C_0805_2012Metric','C4':'Capacitor_SMD:C_0805_2012Metric','C9':'Capacitor_SMD:C_0805_2012Metric','C31':'Capacitor_SMD:C_0805_2012Metric','C32':'Capacitor_SMD:C_0805_2012Metric','C41':'Capacitor_SMD:C_1206_3216Metric'}
def R(s,ref,val,x,y,rot=90,dnp=False,fp=None): s.comp(ref,'Device','R',val,x,y,rot,fp=fp or FP['R'],dnp=dnp)
def rowR(s,ref,val,x,y,a,b,ga=False,gb=False,sa='input',sb='output',dnp=False):
    """라벨 - 저항 - 라벨"""
    R(s,ref,val,x,y,dnp=dnp); s.w((x-4,y),s.p(ref,1)); s.w(s.p(ref,2),(x+4,y)); s.lab((x-4,y),a,'l',ga,sa); s.lab((x+4,y),b,'r',gb,sb)

# =============================== 1. MCU ===============================
m=Sheet('mcu','1 MCU, clock, reset, SWD','A3')
m.comp('U1','MCU_ST_STM32H7','STM32H743ZITx','STM32H743ZIT6',79,60,fp='Package_QFP:LQFP-144_20x20mm_P0.5mm',rt=(88,20),vt=(88,21))
VDD=[17,30,39,52,62,72,84,108,121,131,144]
for n in [6]+VDD+[95]: a=m.p('U1',n); m.w(a,(a[0],22))
m.w((73,22),(85,22)); m.pwr((79,22),'+3V3')
a=m.p('U1',33); m.w(a,(86,22.5),(89,22.5)); m.lab((89,22.5),'VDDA','r')
for n in (16,31): a=m.p('U1',n); m.w(a,(a[0],97))
m.w((79,97),(80,97)); m.pwr((79,97),'GND')
for n in (38,51,61,83,94,107,120,130): m.p('U1',n)
for n,net in ((25,'NRST'),(138,'BOOT0'),(32,'VDDA'),(23,'OSC_IN'),(24,'OSC_OUT'),(71,'VCAP1'),(106,'VCAP2')): m.stub('U1',n,net,'l')
a=m.p('U1',143); m.w(a,(66,27)); m.pwr((66,27),'+3V3',90)
MCU=[(126,'RMII_TX_EN','l','output'),(128,'RMII_TXD0','l','output'),(74,'RMII_TXD1','r','output'),(35,'REF_CLK','r','input'),(45,'RMII_RXD1','r','input'),(44,'RMII_RXD0','r','input'),(43,'RMII_CRS_DV','r','input'),
 (27,'MDC','r','output'),(36,'MDIO','r','bidirectional'),(86,'PHY_nINT','r','input'),(85,'MCU_PHY_nRST','r','output'),(99,'MCO2','r','output'),(77,'MCU_TX','r','output'),(78,'MCU_RX','r','input'),(115,'CAN_TX','r','output'),(114,'CAN_RX','r','input'),(117,'CAN_STBY','r','output'),
 (101,'UART1_TX','r','output'),(102,'UART1_RX','r','input'),(96,'RS422_TX','r','output'),(97,'RS422_RX','r','input'),(60,'LED1_MCU','l','output'),(64,'LED2_ETH','l','output'),(66,'LED3_SPARE','l','output'),(1,'SW1_IN','l','input'),(2,'SW2_IN','l','input'),(3,'SW3_IN','l','input'),
 (118,'MCU_PHY_EN','r','output'),(119,'MCU_WAKE_IN','r','output'),(122,'MCU_INH','r','input')]
for n,net,sd,sh in MCU: m.stub('U1',n,net,sd,2,True,sh)
for n,net in ((105,'SWDIO'),(109,'SWCLK'),(133,'SWO')): m.stub('U1',n,net,'r',2)
m.nc('U1')
# reset
m.box(6,8,46,16,'Reset')
m.comp('SW4','Switch','SW_Push','RESET',22,15,90,fp='Button_Switch_SMD:SW_SPST_B3U-1000P',rt=(24.5,14.5),vt=(24.5,15.5),just='left')
m.comp('C40','Device','C','100n',34,15,fp=FP['C'])
m.w((14,11.5),(34,11.5),m.p('C40',1)); m.w((22,11.5),m.p('SW4',2)); m.lab((14,11.5),'NRST','l')
m.w(m.p('SW4',1),(22,19),(34,19),m.p('C40',2)); m.pwr((28,19),'GND')
# boot
m.box(6,26,46,16,'Boot select')
m.comp('JP2','Jumper','Jumper_2_Open','BOOT0 = 1',22,31,0,fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',rt=(22,29),vt=(22,32.5),just='')
R(m,'R18','10k',28,35,0); m.w((16,31),m.p('JP2',1)); m.pwr((16,31),'+3V3'); m.w(m.p('JP2',2),(34,31)); m.w((28,31),m.p('R18',1)); m.lab((34,31),'BOOT0','r'); m.w(m.p('R18',2),(28,38)); m.pwr((28,38),'GND')
m.text(36,36,'Open: run from flash\nClosed: system bootloader')
# crystal
m.box(6,44,46,18,'HSE 25 MHz')
m.comp('X1','Device','Crystal_GND24','25MHz CL=10pF',28,51,fp='Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm',rt=(30,48.2),vt=(30,49.1))
m.comp('C10','Device','C','12p C0G',18,55,fp=FP['C']); m.comp('C11','Device','C','12p C0G',38,55,fp=FP['C'])
m.w((13,51),m.p('X1',1)); m.w((18,51),m.p('C10',1)); m.lab((13,51),'OSC_IN','l'); m.w(m.p('X1',3),(43,51)); m.w((38,51),m.p('C11',1)); m.lab((43,51),'OSC_OUT','r')
m.w(m.p('X1',4),(28,59)); m.w(m.p('X1',2),(28,48),(24,48),(24,59)); m.w(m.p('C10',2),(18,59),(38,59),m.p('C11',2)); m.pwr((28,59),'GND')
# vcap
m.box(6,64,46,14,'Core regulator capacitors (do not tie to 3V3)')
for r_,x,net in (('C33',18,'VCAP1'),('C34',34,'VCAP2')):
    m.comp(r_,'Device','C','2.2u low ESR',x,72,fp=FP['C']); m.w((x-4,69),(x,69),m.p(r_,1)); m.lab((x-4,69),net,'l'); m.w(m.p(r_,2),(x,75)); m.pwr((x,75),'GND')
# swd
m.box(6,81,46,28,'SWD (Cortex 10-pin)')
m.comp('J17','Connector','Conn_ARM_JTAG_SWD_10','SWD',24,95,fp='Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD',rt=(26,88),vt=(26,89))
m.w(m.p('J17',1),(24,87)); m.pwr((24,87),'+3V3')
for n,net in ((10,'NRST'),(2,'SWDIO'),(4,'SWCLK'),(6,'SWO')): m.stub('J17',n,net,'r',2)
m.w(m.p('J17',3),(24,102)); m.p('J17',5); m.w(m.p('J17',9),(23,102),(24,102)); m.pwr((24,102),'GND'); m.nc('J17')
# decoupling
m.box(112,8,48,46,'3V3 decoupling: one 100n next to each VDD pin')
D=[f'C{i}' for i in range(20,31)]
m.caps(118,7,14,[(c,'100n') for c in D[:6]],'+3V3'); m.caps(118,7,27,[(c,'100n') for c in D[6:]]+[('C39','100n')],'+3V3')
m.caps(118,7,40,[('C38','100n'),('C31','10u'),('C32','10u')],'+3V3')
m.text(140,43,'C38: VBAT  C39: VDD33_USB\nC31, C32: bulk')
m.box(112,57,48,18,'VDDA / VREF+ filter')
m.comp('FB3','Device','FerriteBead','600R@100MHz',122,63,90,fp=FP['FB']); m.w((117,63),m.p('FB3',1)); m.pwr((117,63),'+3V3')
m.w(m.p('FB3',2),(131,63)); m.caps(131,8,63,[('C35','1u'),('C36','100n'),('C37','100n')],None); m.w((147,63),(152,63)); m.lab((152,63),'VDDA','r'); m.flag((127,63))
m.text(113,79,'Pins marked X are free for later use.\nPD4, PD5, PD6 are reserved for the optional TC10 signals.')

# =============================== 2. ETH ===============================
e=Sheet('eth','2 EVB-LAN8770-RMII socket and 50 MHz clock','A3')
e.box(6,8,60,40,'RMII series termination (place at the driving side)')
for i,(r_,a,b,v) in enumerate((('R1','RMII_TX_EN','TX_EN_R','33R'),('R2','RMII_TXD0','TXD0_R','33R'),('R3','RMII_TXD1','TXD1_R','33R'),('R6','MCU_PHY_nRST','PHY_nRST','100R'))):
    rowR(e,r_,v,34,15+i*6,a,b,ga=True)
e.text(10,42,'RXD0, RXD1, CRS_DV are strap pins on the EVB: no pull resistors or other loads here.\nR6: PD14 is open-drain, the EVB has the pull-up.')
e.box(6,52,60,48,'50 MHz clock: fit Y1 (default) OR R7, never both')
e.comp('Y1','Oscillator','ASE-xxxMHz','50MHz 3.3V CMOS 50ppm',24,72,fp='Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm',rt=(26,75.5),vt=(26,76.5))
e.comp('FB1','Device','FerriteBead','600R@100MHz',16,60,90,fp=FP['FB']); e.w((11,60),e.p('FB1',1)); e.pwr((11,60),'+3V3')
e.w(e.p('FB1',2),(24,60),e.p('Y1',4)); e.w((19,60),(19,72),e.p('Y1',1)); e.flag((24,60))
e.w((24,60),(34,60)); e.comp('C3','Device','C','100n',34,63,fp=FP['C']); e.w((34,60),e.p('C3',1)); e.w(e.p('C3',2),(34,66)); e.pwr((34,66),'GND')
e.w(e.p('Y1',2),(24,77)); e.pwr((24,77),'GND')
R(e,'R4','33R',46,68); R(e,'R5','33R',46,76)
e.w(e.p('Y1',3),(39,72)); e.w(e.p('R4',1),(39,68),(39,76),e.p('R5',1)); e.lab((30,72),'CLK50','r')
e.w(e.p('R4',2),(52,68)); e.lab((52,68),'REF_CLK','r',True,'output'); e.w(e.p('R5',2),(52,76)); e.lab((52,76),'PHY_CLK','r')
R(e,'R7','0R',46,88,dnp=True); e.w((40,88),e.p('R7',1)); e.lab((40,88),'MCO2','l',True,'input'); e.w(e.p('R7',2),(52,88)); e.lab((52,88),'CLK50','r')
e.text(10,96,'The EVB has no clock source. Both STM32 PA1 and EVB CLK are inputs.\nMatch the R4 and R5 branches.')
e.box(72,8,42,52,'EVB sockets, left column'); e.box(118,8,42,52,'EVB sockets, right column')
e.comp('J10','Connector_Generic','Conn_01x12','EVB J1-1',100,24,fp='Connector_PinSocket_1.27mm:PinSocket_1x12_P1.27mm_Vertical',rt=(102,23),vt=(102,24))
e.comp('J11','Connector_Generic','Conn_01x12','EVB J1-3',146,24,fp='Connector_PinSocket_1.27mm:PinSocket_1x12_P1.27mm_Vertical',rt=(148,23),vt=(148,24))
for n,net in ((1,'TX_EN_R'),(2,'TXD0_R'),(3,'TXD1_R'),(8,'PHY_CLK')): e.stub('J10',n,net,'l',2)
for n in (6,9): a=e.p('J10',n); e.w(a,(90,a[1]))
e.w((90,24),(90,32)); e.pwr((90,32),'GND'); a=e.p('J10',10); e.w(a,(94,a[1])); e.pwr((94,a[1]),'+3V3',90); e.nc('J10')
for n,net,g,sh in ((1,'WAKE_IN',0,''),(2,'INH',0,''),(3,'RMII_RXD1',1,'output'),(4,'RMII_RXD0',1,'output'),(6,'RMII_CRS_DV',1,'output'),(7,'MDC',1,'input'),(8,'MDIO',1,'bidirectional'),(9,'PHY_nINT',1,'output'),(10,'PHY_nRST',0,''),(11,'ENABLE',0,'')): e.stub('J11',n,net,'l',8 if n in (10,11) else 2,bool(g),sh)
e.nc('J11')
for r_,x,v in (('J12',100,'EVB J1-2'),('J13',146,'EVB J1-4')):
    e.comp(r_,'Connector_Generic','Conn_01x03',v,x,50,fp='Connector_PinSocket_1.27mm:PinSocket_1x03_P1.27mm_Vertical',rt=(x+2,49.5),vt=(x+2,50.5)); e.nc(r_)
e.text(74,57,'J12, J13: alignment only, no signals'); e.text(120,57,'All sockets 1.27 mm pitch. Measure the EVB row spacing first.')
e.box(72,64,42,22,'EVB 3V3 decoupling'); e.caps(80,10,71,[('C1','10u'),('C2','100n')],'+3V3')
e.box(118,64,42,34,'Optional TC10 sleep/wake (all DNP)')
for i,(r_,a,b,x) in enumerate((('R8','MCU_PHY_EN','ENABLE','input'),('R9','MCU_WAKE_IN','WAKE_IN','input'),('R10','MCU_INH','INH','output'))): rowR(e,r_,'0R',143,70+i*6,a,b,ga=True,sa=x,dnp=True)
R(e,'R11','100k',143,91,0,dnp=True); e.w((139,88),(143,88),e.p('R11',1)); e.lab((139,88),'INH','l'); e.w(e.p('R11',2),(143,94)); e.pwr((143,94),'GND')

# =============================== 3. USB ===============================
u=Sheet('usb_uart','3 USB serial port for PC','A3')
u.box(6,10,58,56,'USB-C device'); u.box(66,10,90,56,'USB-UART bridge')
u.comp('J14','Connector','USB_C_Receptacle_USB2.0_16P','USB4105',18,35,fp='Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal',rt=(13,26),vt=(13,27))
P14=lambda n:u.p('J14',n)
for n in ('A9','B4','B9','A12','B1','B12'): P14(n)
u.w(P14('A4'),(42,29)); u.w(P14('A7'),(25,34),(25,35)); u.w(P14('B7'),(40,35)); u.w(P14('B6'),(25,37),(25,36)); u.w(P14('A6'),(40,36))
u.stub('J14','A5','CC1','r',2); u.stub('J14','B5','CC2','r',2)
u.w(P14('A1'),(18,46)); u.w(P14('S1'),(15,46),(18,46)); u.pwr((18,46),'GND'); u.nc('J14')
u.comp('D10','Power_Protection','USBLC6-2SC6','USBLC6-2SC6',42,35,fp='Package_TO_SOT_SMD:SOT-23-6',rt=(43.5,38),vt=(43.5,39))
u.w(u.p('D10',5),(42,29)); u.w(u.p('D10',2),(42,40)); u.pwr((42,40),'GND'); u.p('D10',1); u.p('D10',3)
u.stub('D10',6,'USB_DM','r',4); u.stub('D10',4,'USB_DP','r',4)
u.lab((32,35),'USB_DM_C','r'); u.lab((32,36.0),'USB_DP_C','r'); u.lab((28,29),'USB_VBUS','r')
u.comp('FB2','Device','FerriteBead','600R@100MHz',52,29,90,fp=FP['FB']); u.w((42,29),u.p('FB2',1))
for r_,x,net in (('R14',20,'CC1'),('R15',32,'CC2')):
    R(u,r_,'5.1k',x,56,0); u.w((x-4,53),(x,53),u.p(r_,1)); u.lab((x-4,53),net,'l'); u.w(u.p(r_,2),(x,59)); u.pwr((x,59),'GND')
u.comp('U2','Interface_USB','FT232RL','FT232RL',100,45,fp='Package_SO:SSOP-28_5.3x10.2mm_P0.65mm',rt=(103,34.5),vt=(103,35.3))
u.w(u.p('FB2',2),(101,29),u.p('U2',20)); u.flag((94,29)); u.lab((60,29),'USB_5V_F','r')
u.caps(70,8,29,[('C4','4.7u'),('C5','100n')],None)
u.w(u.p('U2',4),(99,32),(97,32)); u.lab((97,32),'FT_3V3','l')
u.w(u.p('U2',17),(80,38)); u.comp('C6','Device','C','100n',84,42,fp=FP['C']); u.w((84,38),u.p('C6',1)); u.w(u.p('C6',2),(84,45)); u.pwr((84,45),'GND'); u.lab((80,38),'FT_3V3','l')
u.stub('U2',15,'USB_DP','l',2); u.stub('U2',16,'USB_DM','l',2)
u.w(u.p('U2',26),(90,52),(90,56),(102,56)); 
for n in (25,7,18,21): a=u.p('U2',n); u.w(a,(a[0],56))
u.pwr((100,56),'GND'); 
R(u,'R13','1k',120,36); R(u,'R12','1k',120,42)
u.w(u.p('U2',1),(112,38),(112,36),u.p('R13',1)); u.w(u.p('U2',5),(112,39),(112,42),u.p('R12',1)); u.nc('U2')
u.w(u.p('R13',2),(126,36)); u.lab((126,36),'MCU_RX','r',True,'output'); u.w(u.p('R12',2),(126,42)); u.lab((126,42),'MCU_TX','r',True,'input')
u.text(118,48,'115200 8N1. U2 runs from USB power;\nR12/R13 limit back-feed when one side is off.\nDo not tie USB VBUS to the board 5V or 3V3.')
u.text(8,64,'D+/D-: 90 ohm differential, short; D10 next to J14')

# =============================== 4. CAN ===============================
c=Sheet('can','4 CAN FD port','A4')
c.box(6,8,103,52,'CAN FD transceiver (FDCAN1)')
c.comp('U3','Interface_CAN_LIN','MCP2562-E-SN','MCP2562FD-E/SN',50,40,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',rt=(51.5,34.8),vt=(51.5,35.8))
c.stub('U3',1,'CAN_TX','l',2,True,'input'); c.stub('U3',4,'CAN_RX','l',2,True,'output')
a=c.p('U3',5); c.w(a,(44,41)); c.pwr((44,41),'+3V3',90)
c.w(c.p('U3',8),(34,42)); c.lab((34,42),'CAN_STBY','l',True,'input'); R(c,'R16','10k',38,45.5,0); c.w((38,42),c.p('R16',1)); c.w(c.p('R16',2),(38,48)); c.pwr((38,48),'GND')
c.w(c.p('U3',2),(50,46)); c.pwr((50,46),'GND')
c.w(c.p('U3',3),(50,24)); c.caps(20,9,24,[('C9','4.7u'),('C7','100n')],'+5V'); c.w((29,24),(50,24))
c.caps(12,9,46,[('C8','100n')],'+3V3')
c.w(c.p('U3',7),(58,39),(58,32),(88,32),(88,39),(94,39)); c.w(c.p('U3',6),(58,41),(58,50),(90,50),(90,40),(94,40))
c.lab((60,32),'CANH','r'); c.lab((60,50),'CANL','r')
c.comp('JP1','Jumper','Jumper_2_Open','TERM',68,36,90,fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',rt=(71,35.5),vt=(71,36.5),just='')
R(c,'R17','120R 1/4W',68,43,0,fp='Resistor_SMD:R_1206_3216Metric')
c.w((68,32),c.p('JP1',2)); c.w(c.p('JP1',1),c.p('R17',1)); c.w(c.p('R17',2),(68,50))
c.comp('D11','Power_Protection','NUP2105L','PESD2CAN',80,42,fp='Package_TO_SOT_SMD:SOT-23',rt=(77.5,47.6),vt=(77.5,48.5))
c.w(c.p('D11',1),(79,32)); c.w(c.p('D11',2),(85,40),(85,50)); c.w(c.p('D11',3),(80,45)); c.pwr((80,45),'GND')
c.comp('J15','Connector','Screw_Terminal_01x03','CAN',96,40,fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal',rt=(98,39.5),vt=(98,40.5))
c.p('J15',1); c.p('J15',2); c.w(c.p('J15',3),(93,41),(93,45)); c.pwr((93,45),'GND')
c.text(8,58,'Close JP1 only at the end of the bus. PD3 low (or R16) = normal mode.   J15: 1 CANH, 2 CANL, 3 GND')

# =============================== 5. POWER ===============================
q=Sheet('power','5 Power input and 3V3 regulator','A4')
q.box(6,10,103,40,'5 V input (+-5 %, 1 A) and 3.3 V LDO')
q.comp('J16','Connector','Screw_Terminal_01x02','5V IN',12,24,mir='y',fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal',rt=(13,21.5),vt=(13,22.3),just='')
q.comp('F1','Device','Polyfuse','1.1A 1206',20,24,90,fp='Fuse:Fuse_1206_3216Metric')
q.w(q.p('J16',1),q.p('F1',1)); q.w(q.p('F1',2),(57,24)); q.w(q.p('J16',2),(16,25),(16,34),(90,34)); q.pwr((26,34),'GND')
q.comp('D12','Device','D_Zener','SMAJ5.0A',28,29,270,fp='Diode_SMD:D_SMA',rt=(33,28.5),vt=(33,29.5),just='')
q.w((28,24),q.p('D12',1)); q.w(q.p('D12',2),(28,34)); q.pwr((36,24),'+5V'); q.flag((32,24)); q.flag((22,34))
def vc(r_,v,x): q.comp(r_,'Device','C',v,x,29,fp=FPX.get(r_,FP['C'])); q.w((x,24),q.p(r_,1)); q.w(q.p(r_,2),(x,34))
vc('C41','22u',41); vc('C42','100n',48)
q.comp('U4','Regulator_Linear','AZ1117-3.3','AZ1117CH-3.3',60,24,fp='Package_TO_SOT_SMD:SOT-223-3_TabPin2',rt=(58,21),vt=(58,21.9))
q.p('U4',3); q.w(q.p('U4',1),(60,34)); q.w(q.p('U4',2),(90,24)); q.pwr((70,24),'+3V3')
q.comp('C43','Device','C_Polarized','22u tantalum',74,29,fp='Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B'); q.w((74,24),q.p('C43',1)); q.w(q.p('C43',2),(74,34)); vc('C44','100n',82)
R(q,'R19','1k',90,26.5,0); q.comp('D13','Device','LED','PWR',90,30.5,90,fp='LED_SMD:LED_0603_1608Metric',rt=(91.6,30),vt=(91.6,31),just='')
q.w((90,24),q.p('R19',1)); q.w(q.p('R19',2),q.p('D13',2)); q.w(q.p('D13',1),(90,34))
q.text(8,43,'+5V: CAN transceiver and 3V3 regulator only.\nU4 dissipates (5 - 3.3) x I: about 0.7 W at 0.4 A, so give its tab a copper area.\nD12 + F1: overvoltage and reverse polarity protection.')

# =============================== 6. IO ===============================
d=Sheet('io','6 UART header, LEDs and user switches','A4')
d.box(6,8,52,30,'UART header (USART1, 3.3 V logic)')
d.comp('J18','Connector_Generic','Conn_01x04','UART',46,20,fp='Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',rt=(48,20),vt=(48,21))
R(d,'R29','0R',30,14,dnp=True); d.w((25,14),d.p('R29',1)); d.pwr((25,14),'+3V3'); d.w(d.p('R29',2),(41,14),(41,19),d.p('J18',1))
R(d,'R26','1k',30,20); d.w((20,20),d.p('R26',1)); d.lab((20,20),'UART1_TX','l',True,'input'); d.w(d.p('R26',2),d.p('J18',2)); d.lab((34,20),'UART1_TXD','r')
R(d,'R27','1k',30,24); d.w((20,24),d.p('R27',1)); d.lab((20,24),'UART1_RX','l',True,'output'); d.w(d.p('R27',2),(41,24),(41,21),d.p('J18',3)); d.lab((34,24),'UART1_RXD','r')
R(d,'R28','10k',24,27.5,0); d.w((24,24),d.p('R28',1)); d.w(d.p('R28',2),(24,31),(19,31)); d.pwr((19,31),'+3V3')
d.w(d.p('J18',4),(44,24)); d.pwr((44,24),'GND')
d.text(8,36,'J18: 1 3V3 (open, fit R29 to power a sensor), 2 TX, 3 RX, 4 GND. Not RS-232, not 5 V.')
d.box(61,8,48,30,'Status LEDs (high = on)')
for i,(ref,net,val,rr) in enumerate((('LED1','LED1_MCU','GREEN MCU','R20'),('LED2','LED2_ETH','YELLOW ETH','R21'),('LED3','LED3_SPARE','RED SPARE','R22'))):
    y=15+i*7; R(d,rr,'1k',82,y); d.w((74,y),d.p(rr,1)); d.lab((74,y),net,'l',True,'input')
    d.comp(ref,'Device','LED',val,91,y,180,fp='LED_SMD:LED_0603_1608Metric',rt=(91,y-1.9),vt=(91,y+1.7),just=''); d.w(d.p(rr,2),d.p(ref,2)); d.w(d.p(ref,1),(98,y))
d.w((98,15),(98,32)); d.pwr((98,32),'GND')
d.box(6,41,103,22,'User switches (pressed = low)')
for i in range(3):
    x=20+i*33; net=f'SW{i+1}_IN'; ref=f'SW{i+1}'; rr=f'R{23+i}'; cc=f'C{45+i}'
    R(d,rr,'10k',x,48,0); d.pwr((x,45.5),'+3V3'); d.w((x,45.5),d.p(rr,1)); d.w(d.p(rr,2),(x,52)); d.w((x-4,52),(x+10,52)); d.lab((x-4,52),net,'l',True,'output')
    d.comp(ref,'Switch','SW_Push','USER',x,55.5,90,fp='Button_Switch_SMD:SW_SPST_B3U-1000P',rt=(x+2.5,55),vt=(x+2.5,56),just='left'); d.w((x,52),d.p(ref,2)); d.w(d.p(ref,1),(x,59))
    d.comp(cc,'Device','C','100n',x+10,55.5,fp=FP['C']); d.w((x+10,52),d.p(cc,1)); d.w(d.p(cc,2),(x+10,59),(x,59)); d.pwr((x+5,59),'GND')

# =============================== 7. RS-485/422 ===============================
v=Sheet('rs485','7 RS-485/422 full duplex port','A4')
v.box(6,8,103,54,'RS-485/422 full duplex, 4-wire (USART6)')
v.comp('U5','Interface_UART','THVD1451D','THVD1451DR',44,32,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',rt=(37.5,24.6),vt=(37.5,25.5))
v.stub('U5',2,'RS422_RX','l',6,True,'output'); v.stub('U5',3,'RS422_TX','l',6,True,'input')
v.w(v.p('U5',1),(44,23)); v.pwr((44,23),'+3V3'); v.w(v.p('U5',4),(44,40)); v.pwr((44,40),'GND')
v.caps(14,10,15,[('C48','100n'),('C49','10u')],'+3V3')
v.w(v.p('U5',8),(51,29),(51,16),(86,16)); v.w(v.p('U5',7),(53,31),(53,26),(86,26))
v.w(v.p('U5',6),(53,33),(53,38),(86,38)); v.w(v.p('U5',5),(51,35),(51,48),(86,48))
v.comp('JP3','Jumper','Jumper_2_Open','RX TERM',64,18,90,fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',rt=(67,17.5),vt=(67,18.5),just='')
R(v,'R30','120R 1/4W',64,22.5,0,fp='Resistor_SMD:R_1206_3216Metric'); v.p('JP3',2); v.w(v.p('JP3',1),v.p('R30',1)); v.w(v.p('R30',2),(64,26))
for ref,y,t,b in (('D15',21,16,26),('D14',43,38,48)):
    v.comp(ref,'Diode','SM712_SOT23','SM712',78,y,fp='Package_TO_SOT_SMD:SOT-23',rt=(78,y-2.6),vt=(78,y-1.7),just='')
    x1,x2=v.p(ref,1)[0],v.p(ref,2)[0]; v.w(v.p(ref,1),(x1,t)); v.w(v.p(ref,2),(x2,b)); v.pwr(v.p(ref,3),'GND')
v.comp('J19','Connector','Screw_Terminal_01x05','RS-485/422',100,32,fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-5_1x05_P5.00mm_Horizontal',rt=(102,31.5),vt=(102,32.5))
for n,net,y in ((3,'RS422_RXP',16),(4,'RS422_RXN',26),(2,'RS422_TXN',38),(1,'RS422_TXP',48)): v.lab((86,y),net,'r'); v.stub('J19',n,net,'l',3)
v.w(v.p('J19',5),(96,34),(96,36)); v.pwr((96,36),'GND')
v.text(8,56,'J19: 1 T+ (Y), 2 T- (Z), 3 R+ (A), 4 R- (B), 5 GND. Cross over: T+/T- go to R+/R- of the other device.\nClose JP3 when this board is at the end of its receive pair. The driver is always on:\none driver per pair only, so not for multidrop slaves or 2-wire half duplex.')

SH=[q,m,e,u,c,d,v]
for s in SH: s.dump()
# =============================== root ===============================
o=[]
desc={'power':'5 V input, 3V3 LDO','mcu':'STM32H743ZIT6, decoupling, HSE, reset, boot, SWD','eth':'EVB sockets J10-J13, Y1 50 MHz, RMII termination','usb_uart':'USB-C, FT232RL, ESD','can':'MCP2562FD, termination, ESD','io':'UART header J18, LED1-LED3, SW1-SW3','rs485':'THVD1451, termination, ESD, terminal J19'}
for i,s in enumerate(SH):
    x,y=10+(i%3)*34,16+(i//3)*22
    o.append(f'(sheet (at {f(x)} {f(y)}) (size {f(28)} {f(12)}) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid {s.uuid})\n (property "Sheetname" "{s.file}" (at {f(x)} {f(y-.3)} 0) (effects (font (size 1.5 1.5)) (justify left bottom)))\n (property "Sheetfile" "{s.file}.kicad_sch" (at {f(x)} {f(y+12.3)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n (instances (project "{P}" (path "/{ROOT}" (page "{i+2}")))))')
    o.append(f'(text "{desc[s.file]}" (at {f(x+1)} {f(y+6)} 0) (effects (font (size 1.1 1.1)) (justify left bottom)) (uuid {U()}))')
o.append(f'(text "Sheets are connected by global labels and power symbols.\\nReference designators match the connection guide (PDF)." (at {f(42)} {f(62)} 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))')
open(f'{OUT}/{P}.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {ROOT})\n(paper "A4")\n{tb("LAN8770 test board")}\n(lib_symbols)\n'+'\n'.join(o)+'\n(sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{P}.kicad_pro','w').write(json.dumps({"meta":{"filename":P+".kicad_pro","version":1},"schematic":{"drawing":{"default_line_thickness":6.0}},"sheets":[[ROOT,""]]+[[s.uuid,s.file] for s in SH]},indent=2))
assert len({p[0] for p in PARTS})==len(PARTS); print(len(PARTS),'parts')
from bom import write_bom; write_bom(PARTS,os.path.dirname(OUT))
