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
CUSTOM='LAN8770_Custom'
def tps2116():
    # KiCad 7 라이브러리에 없는 부품. 핀 번호는 TI SLVSFG1A의 DRL(SOT-583) 핀 표를 따른다
    P=[('power_in','VIN1',3,-10.16,7.62,0),('input','MODE',5,-10.16,5.08,0),('input','PR1',4,-10.16,2.54,0),('power_in','VIN2',6,-10.16,-5.08,0),('power_out','VOUT',2,10.16,7.62,180),('passive','VOUT',7,10.16,5.08,180),('open_collector','ST',8,10.16,-5.08,180),('power_in','GND',1,0,-12.7,90)]
    e='(effects (font (size 1.27 1.27)))'
    return ('(symbol "TPS2116DRL" (in_bom yes) (on_board yes)\n    (property "Reference" "U" (at 0 11.43 0) '+e+')\n    (property "Value" "TPS2116DRL" (at 0 13.97 0) '+e+')\n    (property "Footprint" "Package_TO_SOT_SMD:SOT-583-8" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n    (property "Datasheet" "https://www.ti.com/lit/ds/symlink/tps2116.pdf" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      '    (symbol "TPS2116DRL_0_1" (rectangle (start -7.62 10.16) (end 7.62 -10.16) (stroke (width 0.254) (type default)) (fill (type background))))\n    (symbol "TPS2116DRL_1_1"\n'
      +'\n'.join(f'      (pin {t} line (at {x} {y} {a}) (length 2.54) (name "{n}" {e}) (number "{k}" {e}))' for t,n,k,x,y,a in P)+'))')
def libsym(lib,n):
    if lib==CUSTOM: return tps2116()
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
def tb(t): return f'(title_block (title "{t}") (date "2027-01-02") (rev "0.9") (comment 1 "STM32H743VIT6 + EVB-LAN8770-RMII") (comment 2 "Not yet verified on hardware"))'
FPX={'C49':'Capacitor_SMD:C_0805_2012Metric','C1':'Capacitor_SMD:C_0805_2012Metric','C4':'Capacitor_SMD:C_0805_2012Metric','C9':'Capacitor_SMD:C_0805_2012Metric','C31':'Capacitor_SMD:C_0805_2012Metric','C32':'Capacitor_SMD:C_0805_2012Metric','C50':'Capacitor_SMD:C_0805_2012Metric','C51':'Capacitor_SMD:C_0805_2012Metric','C41':'Capacitor_SMD:C_1206_3216Metric'}
def R(s,ref,val,x,y,rot=90,dnp=False,fp=None): s.comp(ref,'Device','R',val,x,y,rot,fp=fp or FP['R'],dnp=dnp)
def rowR(s,ref,val,x,y,a,b,ga=False,gb=False,sa='input',sb='output',dnp=False):
    """라벨 - 저항 - 라벨"""
    R(s,ref,val,x,y,dnp=dnp); s.w((x-4,y),s.p(ref,1)); s.w(s.p(ref,2),(x+4,y)); s.lab((x-4,y),a,'l',ga,sa); s.lab((x+4,y),b,'r',gb,sb)

# =============================== 1. MCU ===============================
m=Sheet('mcu','1 MCU, clock, reset, SWD','A3')
m.comp('U1','MCU_ST_STM32H7','STM32H743VITx','STM32H743VIT6',79,60,fp='Package_QFP:LQFP-100_14x14mm_P0.5mm',rt=(86,30.5),vt=(86,31.5))
VDD=[11,27,50,75,100]
for n in [6]+VDD: a=m.p('U1',n); m.w(a,(a[0],28))
m.w((77,28),(82,28)); m.pwr((79,28),'+3V3')
a=m.p('U1',21); m.w(a,(83,28.5),(86,28.5)); m.lab((86,28.5),'VDDA','r')
for n in (10,19): a=m.p('U1',n); m.w(a,(a[0],90))
m.w((79,90),(80,90)); m.pwr((79,90),'GND')
for n in (26,49,74,99): m.p('U1',n)
for n,net in ((14,'NRST'),(94,'BOOT0'),(20,'VDDA'),(12,'OSC_IN'),(13,'OSC_OUT'),(48,'VCAP1'),(73,'VCAP2')): m.stub('U1',n,net,'l')
MCU=[(47,'RMII_TX_EN','r','output'),(51,'RMII_TXD0','r','output'),(52,'RMII_TXD1','r','output'),(23,'REF_CLK','r','input'),(33,'RMII_RXD1','r','input'),(32,'RMII_RXD0','r','input'),(31,'RMII_CRS_DV','r','input'),
 (16,'MDC','r','output'),(24,'MDIO','r','bidirectional'),(62,'PHY_nINT','l','input'),(61,'MCU_PHY_nRST','l','output'),(66,'MCO2','r','output'),(55,'MCU_TX','l','output'),(56,'MCU_RX','l','input'),(82,'CAN_TX','l','output'),(81,'CAN_RX','l','input'),(84,'CAN_SILENT','l','output'),(83,'CAN_FAULT','l','input'),
 (68,'UART1_TX','r','output'),(69,'UART1_RX','r','input'),(77,'RS485_DE','r','output'),(78,'RS485_TX','r','output'),(79,'RS485_RX','r','input'),(39,'LED1_MCU','l','output'),(41,'LED2_ETH','l','output'),(43,'LED3_SPARE','l','output'),(1,'SW1_IN','l','input'),(2,'SW2_IN','l','input'),(3,'SW3_IN','l','input'),
 (85,'MCU_PHY_EN','l','output'),(86,'MCU_WAKE_IN','l','output'),(87,'MCU_INH','l','input')]
for n,net,sd,sh in MCU: m.stub('U1',n,net,sd,2,True,sh)
for n,net in ((72,'SWDIO'),(76,'SWCLK'),(89,'SWO')): m.stub('U1',n,net,'r',2)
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
for n,net in ((10,'NRST'),(2,'SWDIO_C'),(4,'SWCLK_C'),(6,'SWO_C')): m.stub('J17',n,net,'r',2)
m.w(m.p('J17',3),(24,102)); m.p('J17',5); m.w(m.p('J17',9),(23,102),(24,102)); m.pwr((24,102),'GND'); m.nc('J17')
m.box(56,94,56,17,'SWD series resistors and ESD')
for r_,y,n in (('R35',98.5,'SWDIO'),('R36',102,'SWCLK'),('R37',105.5,'SWO')): rowR(m,r_,'22R',67,y,n,n+'_C')
m.comp('D17','Power_Protection','USBLC6-4SC6','USBLC6-4SC6',98,102,fp='Package_TO_SOT_SMD:SOT-23-6',rt=(101,105),vt=(101,106))
for n,net in ((1,'SWDIO_C'),(3,'SWCLK_C'),(4,'SWO_C'),(6,'NRST')): m.stub('D17',n,net,'l',2)
m.pwr(m.p('D17',5),'+3V3'); m.pwr(m.p('D17',2),'GND')
m.text(58,110,'R35, R36, D17 next to J17. R37 next to U1.')
# decoupling
m.box(112,8,48,46,'3V3 decoupling: one 100n next to each VDD pin')
D=[f'C{i}' for i in range(20,25)]
m.caps(118,7,16,[(c,'100n') for c in D],'+3V3')
m.caps(118,7,33,[('C38','100n'),('C31','10u'),('C32','10u')],'+3V3')
m.text(140,43,'C38: VBAT\nC31, C32: bulk')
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
u.text(118,48,'115200 8N1. U2 runs from USB power;\nR12/R13 limit back-feed when one side is off.\nDo not tie J14 VBUS to the board 5V or 3V3.')
u.text(8,64,'D+/D-: 90 ohm differential, short; D10 next to J14')

# =============================== 4. CAN ===============================
c=Sheet('can','4 CAN FD port','A3')
c.box(6,8,44,58,'MCU side: TXD, RXD, FAULT, S and supply filter')
R(c,'R38','33R',24,15); c.w((14,15),c.p('R38',1)); c.lab((14,15),'CAN_TX','l',True,'input'); c.w(c.p('R38',2),(33,15)); c.lab((33,15),'CAN_TXD','r')
R(c,'R39','33R',24,21); c.w((33,21),c.p('R39',2)); c.lab((33,21),'CAN_RXD','r'); c.w(c.p('R39',1),(14,21)); c.lab((14,21),'CAN_RX','l',True,'output')
for r_,x,net,gl in (('R41',16,'CAN_TXD',False),('R40',32,'CAN_FAULT',True)):
    R(c,r_,'10k',x,30,0); c.w((x,28),c.p(r_,1)); c.pwr((x,28),'+3V3'); c.w(c.p(r_,2),(x,33),(x+2,33)); c.lab((x+2,33),net,'r',gl,'output')
R(c,'R16','10k',16,41,0); c.w((18,38),(16,38),c.p('R16',1)); c.lab((18,38),'CAN_SILENT','r',True,'input'); c.w(c.p('R16',2),(16,43)); c.pwr((16,43),'GND')
c.comp('FB4','Device','FerriteBead','600R@100MHz',17,53,90,fp=FP['FB']); c.w((11,53),c.p('FB4',1)); c.pwr((11,53),'+3V3')
c.w(c.p('FB4',2),(26,53)); c.caps(26,8,53,[('C9','10u'),('C7','100n')],None); c.w((34,53),(39,53)); c.lab((39,53),'CAN_3V3','r'); c.flag((22,53))
c.text(8,62,'R38 next to U1. R39, R41, C7 next to U3.\nR40: FAULT is open-drain. R16: S low = normal mode.')
c.box(52,8,106,58,'CAN FD transceiver (FDCAN1) and bus protection')
c.comp('U3','Interface_CAN_LIN','TCAN337G','TCAN337GDR',70,36,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',rt=(58,41.5),vt=(58,42.4))
c.stub('U3',1,'CAN_TXD','l',2); c.stub('U3',4,'CAN_RXD','l',2); c.stub('U3',5,'CAN_FAULT','l',2,True,'output'); c.stub('U3',8,'CAN_SILENT','l',2,True,'input')
c.w(c.p('U3',3),(70,30),(68,30)); c.lab((68,30),'CAN_3V3','l'); c.w(c.p('U3',2),(70,42)); c.pwr((70,42),'GND')
TR,BR=26,46
R(c,'R43','0R',96,TR); R(c,'R44','0R',96,BR)
c.w(c.p('U3',7),(77,35),(77,TR),c.p('R43',1)); c.w(c.p('U3',6),(77,37),(77,BR),c.p('R44',1)); c.lab((78,TR),'CANH_T','r'); c.lab((78,BR),'CANL_T','r')
c.comp('L1','Device','L_Ferrite_Coupled_1243','1812CAN-104',96,36,fp='Inductor_SMD:L_CommonModeChoke_Coilcraft_1812CAN',dnp=True,rt=(96,31.6),vt=(96,32.6),just='')
c.w(c.p('L1',1),(91,35),(91,TR)); c.w(c.p('L1',2),(101,35),(101,TR)); c.w(c.p('L1',4),(91,37),(91,BR)); c.w(c.p('L1',3),(101,37),(101,BR))
c.w(c.p('R43',2),(144,TR),(144,35)); c.w(c.p('R44',2),(145,BR),(145,36)); c.lab((109,TR),'CANH','r'); c.lab((109,BR),'CANL','r')
for r_,x,d_ in (('D18',83,True),('D11',132,False)):
    c.comp(r_,'Power_Protection','NUP2105L','PESD2CANFD24V-T',x,36,fp='Package_TO_SOT_SMD:SOT-23',dnp=d_,rt=(x-5.7,40.6),vt=(x-5.7,41.5))
    a=c.p(r_,1); b=c.p(r_,2); c.w(a,(a[0],TR)); c.w(b,(b[0]+3,b[1]),(b[0]+3,BR)); c.pwr(c.p(r_,3),'GND')
for r_,y in (('C52',TR),('C53',BR)): c.comp(r_,'Device','C','33p C0G',105,y+3,fp=FP['C'],dnp=True); c.w((105,y),c.p(r_,1)); c.w(c.p(r_,2),(105,y+6)); c.pwr((105,y+6),'GND')
for r_,y in (('JP1',29),('JP4',43)): c.comp(r_,'Jumper','Jumper_2_Open','TERM',117,y,90,fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',rt=(120,y-.5),vt=(120,y+.5),just='')
for r_,y in (('R17',33),('R42',39)): R(c,r_,'60R4 1/4W',117,y,0,fp='Resistor_SMD:R_1206_3216Metric')
c.w((117,TR),c.p('JP1',2)); c.w(c.p('JP1',1),c.p('R17',1)); c.w(c.p('R17',2),c.p('R42',1)); c.w(c.p('R42',2),c.p('JP4',2)); c.w(c.p('JP4',1),(117,BR))
c.comp('C8','Device','C','4.7n',124,39,fp=FP['C']); c.w((117,36),(124,36),c.p('C8',1)); c.w(c.p('C8',2),(124,42)); c.pwr((124,42),'GND')
c.comp('J15','Connector','Screw_Terminal_01x03','CAN',150,36,fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal',rt=(152,35.5),vt=(152,36.5))
c.w((144,35),c.p('J15',1)); c.w((145,36),c.p('J15',2)); c.w(c.p('J15',3),(147,37),(147,41)); c.pwr((147,41),'GND')
c.text(54,56,'Bus pins of U3: absolute maximum -14 V to +14 V. Do not use on 24 V systems.\nClose JP1 and JP4 together, only at the end of the bus. J15: 1 CANH, 2 CANL, 3 GND\nOptional choke: remove R43 and R44, then fit L1 and D18 together.\nC52, C53: optional bus filter.')

# =============================== 5. POWER ===============================
q=Sheet('power','5 Power inputs and 3V3 regulator','A3')
def vc(r_,v,x,y): q.comp(r_,'Device','C',v,x,y+5,fp=FPX.get(r_,FP['C'])); q.w((x,y),q.p(r_,1)); q.w(q.p(r_,2),(x,y+10))
def tvs(r_,x,y): q.comp(r_,'Device','D_Zener','SMAJ5.0A',x,y+5,270,fp='Diode_SMD:D_SMA',rt=(x+1.5,y+4.5),vt=(x+1.5,y+5.5)); q.w((x,y),q.p(r_,1)); q.w(q.p(r_,2),(x,y+10))
# 외부 5 V
q.box(6,8,70,26,'External 5 V input (J16)')
q.comp('J16','Connector','Screw_Terminal_01x02','5V IN',12,17,mir='y',fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal',rt=(13,14.5),vt=(13,15.3),just='')
q.comp('F1','Device','Polyfuse','1.1A 1206',20,17,90,fp='Fuse:Fuse_1206_3216Metric')
q.comp('Q1','Transistor_FET','AO3401A','AO3401A',29,18,90,fp='Package_TO_SOT_SMD:SOT-23',rt=(29,14),vt=(29,15),just='')
d_,s_=q.p('Q1',3),q.p('Q1',2); g_=q.p('Q1',1)
q.w(q.p('J16',1),q.p('F1',1)); q.w(q.p('F1',2),(24,17),(24,d_[1]),d_)
q.w(q.p('J16',2),(16,18),(16,27),(60,27)); q.w(g_,(g_[0],27)); q.pwr((20,27),'GND'); q.flag((18,27))
q.w(s_,(34,s_[1]),(34,17),(70,17)); q.lab((70,17),'EXT_5V','r'); q.flag((42,17))
tvs('D12',37,17); vc('C50','4.7u',50,17)
R(q,'R31','33k',60,19.5,0); q.w((60,17),q.p('R31',1)); R(q,'R32','10k',60,24.5,0); q.w(q.p('R31',2),q.p('R32',1)); q.w(q.p('R32',2),(60,27)); q.w((60,22),(64,22)); q.lab((64,22),'PR1','r')
q.text(8,32,'5 V regulated only, never above 5.5 V. Q1 blocks reversed polarity.\nJ16: 1 +5V, 2 GND')
# USB 전원
q.box(6,38,70,36,'USB-C input, power only (J20)')
q.comp('J20','Connector','USB_C_Receptacle_PowerOnly_6P','USB4125',16,52,fp='Connector_USB:USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal',rt=(13,43),vt=(13,44))
for n in ('A9','B9','A12','B12'): q.p('J20',n)
va=q.p('J20','A9'); q.comp('F2','Device','Polyfuse','1.1A 1206',32,va[1],90,fp='Fuse:Fuse_1206_3216Metric')
Y=va[1]; q.w(va,q.p('F2',1)); q.lab((23,Y),'PWR_VBUS','r'); q.w(q.p('F2',2),(70,Y)); q.lab((70,Y),'PWR_USB_5V','r'); q.flag((48,Y))
for n,r_,x in (('A5','R33',28),('B5','R34',33)):
    a=q.p('J20',n); R(q,r_,'5.1k',x,60,0); q.w(a,(x,a[1]),q.p(r_,1)); q.w(q.p(r_,2),(x,64)); q.lab((23,a[1]),{'A5':'PWR_CC1','B5':'PWR_CC2'}[n],'r')
ga,gs=q.p('J20','A12'),q.p('J20','S1'); q.w(ga,(ga[0],64)); q.w(gs,(gs[0],64),(56,64)); q.pwr((20,64),'GND')
def drop(r_,x): q.w(q.p(r_,2),(x,64))
q.comp('D16','Device','D_Zener','SMAJ5.0A',43,Y+5,270,fp='Diode_SMD:D_SMA',rt=(44.5,Y+4.5),vt=(44.5,Y+5.5)); q.w((43,Y),q.p('D16',1)); drop('D16',43)
q.comp('C51','Device','C','4.7u',56,Y+5,fp=FPX['C51']); q.w((56,Y),q.p('C51',1)); drop('C51',56)
q.text(8,70,'Power only: no data lines. Use a 5 V charger rated 1 A or more.\nR33, R34: a USB-C source gives 5 V only when it sees these.\nDo not join this VBUS with J14.')
# 자동 선택
q.box(80,8,78,26,'Automatic source selection (external 5 V first)')
q.comp('U6',CUSTOM,'TPS2116DRL','TPS2116DRL',104,20,fp='Package_TO_SOT_SMD:SOT-583-8',rt=(104,14.4),vt=(104,15.3),just='')
q.w(q.p('U6',3),(94,17)); q.lab((94,17),'EXT_5V','l'); q.w(q.p('U6',5),(97,18),(97,17)); q.stub('U6',4,'PR1','l',2); q.stub('U6',6,'PWR_USB_5V','l',2)
q.w(q.p('U6',1),(104,27)); q.w((104,27),(132,27)); q.pwr((104,27),'GND'); q.w(q.p('U6',2),(144,17)); q.w(q.p('U6',7),(110,18),(110,17)); q.pwr((144,17),'+5V')
vc('C41','22u',120,17); vc('C42','100n',132,17); q.nc('U6')
q.text(82,32,'EXT_5V above about 4.3 V: external 5 V is used. Otherwise USB. Both may be connected; no back-feed.')
# LDO
q.box(80,38,78,36,'3.3 V LDO')
q.pwr((86,50),'+5V'); q.comp('U4','Regulator_Linear','AZ1117-3.3','AZ1117CH-3.3',100,50,fp='Package_TO_SOT_SMD:SOT-223-3_TabPin2',rt=(98,47),vt=(98,47.9))
q.w((86,50),q.p('U4',3)); q.w(q.p('U4',1),(100,60)); q.w((100,60),(144,60)); q.pwr((100,60),'GND'); q.w(q.p('U4',2),(144,50)); q.pwr((110,50),'+3V3')
q.comp('C43','Device','C_Polarized','22u tantalum',116,55,fp='Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B'); q.w((116,50),q.p('C43',1)); q.w(q.p('C43',2),(116,60)); vc('C44','100n',130,50)
R(q,'R19','1k',144,52.5,0); q.comp('D13','Device','LED','PWR',144,56.5,90,fp='LED_SMD:LED_0603_1608Metric',rt=(145.6,56),vt=(145.6,57),just='')
q.w((144,50),q.p('R19',1)); q.w(q.p('R19',2),q.p('D13',2)); q.w(q.p('D13',1),(144,60))
q.text(82,70,'+5V: 3V3 regulator only.\nU4 dissipates (5 - 3.3) x I: about 0.7 W at 0.4 A, so give its tab a copper area.')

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

# =============================== 7. RS-485 ===============================
v=Sheet('rs485','7 RS-485 half duplex port','A4')
v.box(6,8,103,57,'RS-485 half duplex, 2-wire (UART4)')
v.comp('U5','Interface_UART','ST485EBDR','ST1480ABDR',40,32,fp='Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',rt=(32.5,25.6),vt=(32.5,26.5))
v.stub('U5',1,'RS485_RX','l',5,True,'output'); v.stub('U5',4,'RS485_TX','l',5,True,'input'); v.stub('U5',3,'RS485_DE','l',5,True,'input')
a,b_=v.p('U5',2),v.p('U5',3); v.w(a,(a[0]-2,a[1]),(a[0]-2,b_[1]))
a=v.p('U5',8); v.w(a,(a[0],a[1]-1.5)); v.pwr((a[0],a[1]-1.5),'+3V3'); a=v.p('U5',5); v.w(a,(a[0],a[1]+1.5)); v.pwr((a[0],a[1]+1.5),'GND')
v.caps(14,10,15,[('C48','100n'),('C49','10u')],'+3V3')
R(v,'R46','10k',14,43.5,0); v.pwr((14,41),'+3V3'); v.w((14,41),v.p('R46',1)); v.w(v.p('R46',2),(14,46.5),(16,46.5)); v.lab((16,46.5),'RS485_RX','r',True,'output')
R(v,'R45','2.2k',14,54,0); v.w((16,51),(14,51),v.p('R45',1)); v.lab((16,51),'RS485_DE','r',True,'input'); v.w(v.p('R45',2),(14,57)); v.pwr((14,57),'GND')
TB,BA=20,44; a=v.p('U5',7); v.w(a,(48,a[1]),(48,TB),(86,TB)); a=v.p('U5',6); v.w(a,(48,a[1]),(48,BA),(86,BA))
v.lab((86,TB),'RS485_B','r'); v.lab((86,BA),'RS485_A','r')
R(v,'R48','680R 1/4W',54,23.5,0,dnp=True,fp='Resistor_SMD:R_1206_3216Metric'); v.w((54,TB),v.p('R48',1)); v.w(v.p('R48',2),(54,26.5)); v.pwr((54,26.5),'GND')
R(v,'R47','680R 1/4W',54,39.5,0,dnp=True,fp='Resistor_SMD:R_1206_3216Metric'); v.pwr((54,36),'+3V3'); v.w((54,36),v.p('R47',1)); v.w(v.p('R47',2),(54,BA))
v.comp('JP3','Jumper','Jumper_2_Open','TERM',67,24,90,fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',rt=(70,23.5),vt=(70,24.5),just='')
R(v,'R30','120R 1/4W',67,32,0,fp='Resistor_SMD:R_1206_3216Metric'); v.w((67,TB),v.p('JP3',2)); v.w(v.p('JP3',1),v.p('R30',1)); v.w(v.p('R30',2),(67,BA))
v.comp('D15','Diode','SM712_SOT23','SM712',80,32,fp='Package_TO_SOT_SMD:SOT-23',rt=(80,29.4),vt=(80,30.3),just='')
v.w(v.p('D15',2),(v.p('D15',2)[0],TB)); v.w(v.p('D15',1),(v.p('D15',1)[0],BA)); v.pwr(v.p('D15',3),'GND')
v.comp('J19','Connector','Screw_Terminal_01x03','RS-485',100,32,fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3_1x03_P5.00mm_Horizontal',rt=(102,31.5),vt=(102,32.5))
v.stub('J19',1,'RS485_A','l',3); v.stub('J19',2,'RS485_B','l',3); a=v.p('J19',3); v.w(a,(a[0]-1,a[1]),(a[0]-1,a[1]+2)); v.pwr((a[0]-1,a[1]+2),'GND')
v.text(30,52,'J19: 1 A (+), 2 B (-), 3 GND. Connect A to A and B to B.\nRE and DE are tied: DE high = send, DE low = receive. Only one device may send at a time.\nR45 keeps the driver off during MCU reset (PA15 has an internal pull-up then).\nClose JP3 only at the two ends of the bus.\nR47, R48: optional bias, fit on one device only.\nBus pins of U5: absolute maximum -14 V to +14 V.')

SH=[q,m,e,u,c,d,v]
for s in SH: s.dump()
# =============================== root ===============================
o=[]
desc={'power':'External 5 V or USB-C power, auto select, 3V3 LDO','mcu':'STM32H743VIT6, decoupling, HSE, reset, boot, SWD','eth':'EVB sockets J10-J13, Y1 50 MHz, RMII termination','usb_uart':'USB-C, FT232RL, ESD','can':'TCAN337G, split termination, ESD','io':'UART header J18, LED1-LED3, SW1-SW3','rs485':'ST1480AB, termination, ESD, terminal J19'}
for i,s in enumerate(SH):
    x,y=10+(i%3)*34,16+(i//3)*22
    o.append(f'(sheet (at {f(x)} {f(y)}) (size {f(28)} {f(12)}) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0)) (uuid {s.uuid})\n (property "Sheetname" "{s.file}" (at {f(x)} {f(y-.3)} 0) (effects (font (size 1.5 1.5)) (justify left bottom)))\n (property "Sheetfile" "{s.file}.kicad_sch" (at {f(x)} {f(y+12.3)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n (instances (project "{P}" (path "/{ROOT}" (page "{i+2}")))))')
    o.append(f'(text "{desc[s.file]}" (at {f(x+1)} {f(y+6)} 0) (effects (font (size 1.1 1.1)) (justify left bottom)) (uuid {U()}))')
o.append(f'(text "Sheets are connected by global labels and power symbols.\\nReference designators match the connection guide (PDF)." (at {f(42)} {f(62)} 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))')
open(f'{OUT}/{P}.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema)\n(uuid {ROOT})\n(paper "A4")\n{tb("LAN8770 test board")}\n(lib_symbols)\n'+'\n'.join(o)+'\n(sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{P}.kicad_pro','w').write(json.dumps({"meta":{"filename":P+".kicad_pro","version":1},"schematic":{"drawing":{"default_line_thickness":6.0}},"sheets":[[ROOT,""]]+[[s.uuid,s.file] for s in SH]},indent=2))
open(f'{OUT}/{CUSTOM}.kicad_sym','w').write('(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n  '+tps2116()+'\n)\n')
open(f'{OUT}/sym-lib-table','w').write(f'(sym_lib_table\n  (version 7)\n  (lib (name "{CUSTOM}")(type "KiCad")(uri "${{KIPRJMOD}}/{CUSTOM}.kicad_sym")(options "")(descr "TPS2116"))\n)\n')
assert len({p[0] for p in PARTS})==len(PARTS); print(len(PARTS),'parts')
from bom import write_bom; write_bom(PARTS,os.path.dirname(OUT))
