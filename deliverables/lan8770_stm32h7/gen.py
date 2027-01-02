"""EVB-LAN8770-RMII <-> STM32H7 연결 문서 생성기: python3 gen.py -> index.html"""
o=[]
def L(*p,c='w'): o.append(f'<polyline class="{c}" points="{" ".join(f"{x},{y}" for x,y in p)}"/>')
def T(x,y,s,a='start',c=''): o.append(f'<text x="{x}" y="{y}" text-anchor="{a}" class="{c}">{s}</text>')
def B(x,y,w,h,c='box'): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{c}"/>')
def dot(x,y): o.append(f'<circle cx="{x}" cy="{y}" r="4" class="dot"/>')
def R(x,y,n,v):
    B(x-22,y-7,44,14,'part'); T(x,y-11,f'{n} {v}','middle','s')
def arrow(x,y,d):
    s=7*d; o.append(f'<polygon class="dot" points="{x+s},{y} {x-s},{y-5} {x-s},{y+5}"/>')
def gnd(x,y):
    for i,w in enumerate((12,8,4)): L((x-w,y+i*4),(x+w,y+i*4))
def cap(x,y1,y2,n,v):
    m=(y1+y2)/2; L((x,y1),(x,m-4)); L((x-12,m-4),(x+12,m-4)); L((x-12,m+4),(x+12,m+4)); L((x,m+4),(x,y2)); T(x+17,m+5,f'{n} {v}','start','s'); dot(x,y1); dot(x,y2)
def svg(w,h,label):
    global o; s=f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'+''.join(o)+'</svg>'; o=[]; return s

# ---------- Fig 1: schematic ----------
MX,EX=260,930
B(40,40,MX-40,770); B(EX,40,230,770)
T(150,68,'STM32H743VIT6','middle','h'); T(1045,68,'EVB-LAN8770-RMII','middle','h')
def mcu(y,pin,fn): T(MX-10,y+5,P(pin),'end','b'); T(52,y+5,fn,'start','s')
def evb(y,j,n,net): T(EX+10,y+5,f'{j}.{n}','start','b'); T(1150,y+5,net,'end','s')
PN={'PB11':47,'PB12':51,'PB13':52,'PC5':33,'PC4':32,'PA7':31,'PC1':16,'PA2':24,'PD15':62,'PD14':61,'PA1':23,'PC9':66,'PD8':55,'PD9':56,'PD0':81,'PD1':82,'PD3':84,'PD2':83,'PA9':68,'PA15':77,'PC10':78,'PC11':79,'PA10':69,'PE9':39,'PE11':41,'PE13':43,'PE2':1,'PE3':2,'PE4':3}  # LQFP-100
def P(p): return f'{p} ({PN[p]})' if p in PN else p
r=1
for y,pin,fn,j,n,net,d,ser,nn in [
 (100,'PB11','ETH_TX_EN','J1-1',1,'TX_EN',1,'33Ω','RMII_TX_EN'),(132,'PB12','ETH_TXD0','J1-1',2,'TXD0',1,'33Ω','RMII_TXD0'),(164,'PB13','ETH_TXD1','J1-1',3,'TXD1',1,'33Ω','RMII_TXD1'),
 (330,'PC5','ETH_RXD1','J1-3',3,'RXD1',-1,'','RMII_RXD1'),(362,'PC4','ETH_RXD0','J1-3',4,'RXD0',-1,'','RMII_RXD0'),(394,'PA7','ETH_CRS_DV','J1-3',6,'CRS_DV',-1,'','RMII_CRS_DV'),
 (426,'PC1','ETH_MDC','J1-3',7,'MDC',1,'','MDC'),(458,'PA2','ETH_MDIO','J1-3',8,'MDIO',0,'','MDIO'),(490,'PD15','GPIO 입력','J1-3',9,'nINT',-1,'','PHY_nINT'),(522,'PD14','GPIO 출력(OD)','J1-3',10,'nRST',1,'100Ω','PHY_nRST')]:
    mcu(y,pin,fn); evb(y,j,n,net)
    if ser: L((MX,y),(358,y)); R(380,y,f'R{r}' if ser=='33Ω' else 'R6',ser); L((402,y),(EX,y)); r+=ser=='33Ω'
    else: L((MX,y),(EX,y))
    T(760,y-6,nn,'middle','n')
    if d>=0: arrow(905,y,1)
    if d<=0: arrow(285,y,-1)
y=215; mcu(y,'PA1','ETH_REF_CLK'); evb(y,'J1-1',8,'CLK')
L((MX,y),(438,y),c='w clk'); R(460,y,'R4','33Ω'); L((482,y),(718,y),c='w clk'); R(740,y,'R5','33Ω'); L((762,y),(EX,y),c='w clk'); arrow(285,y,-1); arrow(905,y,1); dot(600,y)
T(350,y-7,'REF_CLK 50 MHz','middle','n'); T(835,y-7,'PHY_CLK 50 MHz','middle','n')
L((600,y),(600,245),c='w clk'); B(515,245,170,48,'osc'); T(600,265,'Y1  50 MHz 발진기','middle','b'); T(600,283,'3.3 V CMOS, ±50 ppm 이내','middle','s')
L((515,268),(470,268)); L((470,268),(470,256)); L((460,256),(480,256)); T(452,261,'+3V3','end','s')
L((685,268),(725,268),(725,276)); gnd(725,276)
T(MX+12,295,'','start')
for y,j,n,net,why in [(562,'J1-3',5,'RX_ER','PHYAD1 스트랩'),(590,'J1-3',1,'WAKE_IN','보드에서 4.7k 풀다운'),(618,'J1-3',2,'INH','VBAT 계열 출력'),(646,'J1-3',11,'ENABLE','보드에서 VBAT로 4.7k 풀업')]:
    evb(y,j,n,net); L((900,y),(EX,y)); L((894,y-6),(906,y+6)); L((894,y+6),(906,y-6)); T(884,y+5,f'미연결 — {why}','end','s')
mcu(700,'3V3','전원 출력'); mcu(750,'GND',''); mcu(782,'GND','')
evb(700,'J1-1',10,'3V3'); evb(750,'J1-1',6,'GND'); evb(782,'J1-1',9,'GND')
L((MX,700),(EX,700),c='w pwr'); L((MX,750),(EX,750)); L((MX,782),(EX,782)); L((330,750),(330,782)); dot(330,750); dot(330,782); L((860,750),(860,782)); dot(860,750); dot(860,782)
T(300,692,'+3V3','start','n'); cap(480,700,750,'C1','10 µF'); cap(600,700,750,'C2','100 nF'); cap(740,700,750,'C3','100 nF (Y1 옆)')
F1=svg(1200,830,'STM32H7과 EVB-LAN8770-RMII 사이의 전체 배선 회로도')

# ---------- Fig 2: header top view ----------
B(300,20,300,470,'pcb')
B(385,20,130,75,'part'); T(450,50,'J2  100BASE-T1','middle','b'); T(418,80,'TRXN','middle','s'); T(482,80,'TRXP','middle','s')
B(392,270,116,116,'part'); T(450,325,'LAN8770R','middle','b'); T(450,345,'U1','middle','s')
for x in (330,570):
    for i in range(3): o.append(f'<circle cx="{x}" cy="{45+i*18}" r="6" class="nc"/>')
T(290,68,'J1-2 (미사용)','end','s'); T(610,68,'J1-4 (미사용)','start','s')
B(313,105,34,48,'osc'); T(355,125,'J6','start','b'); T(355,142,'VBAT 선택','start','s'); B(553,105,34,48,'osc'); T(545,125,'J5','end','b'); T(545,142,'Master','end','s')
a=['TX_EN','TXD0','TXD1','–','–','GND','VBATR','CLK (50 MHz)','GND','3V3','–','–']; b=['WAKE_IN','INH','RXD1','RXD0','RX_ER','CRS_DV','MDC','MDIO','nINT','nRST','ENABLE','–']
u1={0,1,2,5,7,8,9}; u3={2,3,5,6,7,8,9}
for i in range(12):
    yy=180+i*26
    for x,lst,u,an,dx in ((330,a,u1,'end',-42),(570,b,u3,'start',42)):
        o.append(f'<circle cx="{x}" cy="{yy}" r="8" class="{"use" if i in u else "nc"}"/>'); T(x+(16 if x==330 else -16),yy+5,i+1,'start' if x==330 else 'end','s')
        T(x+dx,yy+5,lst[i],an,'b' if i in u else 's')
T(180,165,'J1-1','middle','h'); T(720,165,'J1-3','middle','h')
F2=svg(900,510,'EVB 윗면에서 본 J1-1, J1-3 핀 배치')

# ---------- Fig 3: test topology ----------
def blk(x,w,t,s,c='box'):
    B(x,50,w,90,c); T(x+w/2,90,t,'middle','b'); T(x+w/2,113,s,'middle','s')
blk(20,170,'STM32H743 보드','MAC, 192.168.0.10'); blk(300,190,'EVB-LAN8770-RMII','J5 닫음 = Master'); blk(660,210,'T1 미디어 컨버터','Slave로 설정'); blk(1010,170,'PC','192.168.0.20')
L((190,95),(300,95)); T(245,84,'RMII','middle','s'); L((490,88),(660,88),c='w clk'); L((490,102),(660,102),c='w clk'); T(575,76,'TRXP – TRXP','middle','s'); T(575,122,'TRXN – TRXN','middle','s')
L((870,95),(1010,95)); T(940,84,'RJ45 100BASE-TX','middle','s')
F3=svg(1200,170,'STM32H7, EVB, 미디어 컨버터, PC로 이어지는 시험 구성')

# ---------- Fig 4: carrier-board options ----------
B(30,30,190,400); T(125,58,'STM32H743VIT6','middle','h'); B(960,30,210,400); T(1065,58,'J10 / J11 소켓','middle','h')
def m2(y,p,f): T(210,y+5,P(p),'end','b'); T(42,y+5,f,'start','s')
def e2(y,p,f): T(970,y+5,p,'start','b'); T(1158,y+5,f,'end','s')
y=110; m2(y,'PC9','MCO2'); L((220,y),(298,y),c='w clk'); R(320,y,'R7','0Ω DNP'); L((342,y),(560,y),c='w clk'); dot(560,y); T(575,y-10,'CLK50 (그림 1의 Y1 출력, R4·R5 분기점)','start','n')
L((560,y),(560,150),c='w clk'); B(470,150,180,50,'osc'); T(560,172,'Y1  50 MHz','middle','b'); T(560,190,'MCO2를 쓰면 미실장','middle','s')
L((650,175),(710,175)); B(710,168,48,14,'part'); T(734,160,'FB1 600Ω@100MHz','middle','s'); L((758,175),(860,175)); T(868,180,'+3V3','start','n')
L((680,175),(680,196)); L((668,196),(692,196)); L((668,204),(692,204)); L((680,204),(680,222)); gnd(680,222); dot(680,175); T(698,205,'C3 100 nF','start','s')
L((470,175),(430,175),(430,200)); gnd(430,200)
for y,p,f,n,v,e,net in [(270,'GPIO','오픈드레인 출력','R8','0Ω DNP','J11.11','ENABLE'),(320,'GPIO','출력','R9','0Ω DNP','J11.1','WAKE_IN'),(370,'GPIO','입력','R10','0Ω DNP','J11.2','INH')]:
    m2(y,p,f); e2(y,e,net); L((220,y),(298,y)); R(320,y,n,v); L((342,y),(960,y)); T(560,y-7,'PHY_'+net,'middle','n')
L((760,370),(760,385)); B(753,385,14,34,'part'); L((760,419),(760,430)); gnd(760,430); dot(760,370); T(775,407,'R11 100 kΩ DNP','start','s')
F4=svg(1200,455,'자체 보드에 넣을 클록 선택 회로와 TC10용 옵션 회로')

# ---------- Fig 4 (문서 번호): serial port ----------
B(30,30,180,365); T(120,58,'STM32H743VIT6','middle','h'); B(420,30,220,365); T(530,58,'U2  FT232RL','middle','h'); B(1010,30,160,365); T(1090,58,'J14  USB-C','middle','h')
def pn(x,y,t,a): T(x+(10 if a=='start' else -10),y+5,t,a,'b')
B(860,85,110,90,'part'); T(915,122,'D10','middle','b'); T(915,140,'USBLC6-2SC6','middle','s'); T(915,164,'2번 = GND','middle','s')
for y,p,f,rn,u,net,d in [(110,'PD8','USART3_TX','R12','RXD  5','MCU_TX',1),(150,'PD9','USART3_RX','R13','TXD  1','MCU_RX',-1)]:
    pn(210,y,P(p),'end'); T(42,y+5,f,'start','s'); L((210,y),(268,y)); R(290,y,rn,'1kΩ'); L((312,y),(420,y)); pn(420,y,u,'start'); T(372,y-7,net,'middle','n'); arrow(400 if d>0 else 232,y,d)
for y,u,c,n in [(110,'USBD+  15','D+  A6, B6','USB_DP'),(150,'USBD−  16','D−  A7, B7','USB_DM')]:
    pn(640,y,u,'end'); L((640,y),(860,y)); L((970,y),(1010,y)); pn(1010,y,c,'start'); T(750,y-7,n,'middle','n')
y=215; pn(640,y,'VCC  20','end'); L((640,y),(815,y),c='w pwr'); B(815,y-7,48,14,'part'); T(839,y-12,'FB2 600Ω','middle','s'); L((863,y),(1010,y),c='w pwr'); pn(1010,y,'VBUS','start'); L((915,175),(915,y)); dot(915,y); T(985,y-7,'5 V','middle','n')
cap(665,y,262,'C4','4.7 µF'); gnd(665,262); cap(775,y,262,'C5','100 nF'); gnd(775,262)
for y,n,p in [(290,'R14','CC1  A5'),(335,'R15','CC2  B5')]:
    pn(1010,y,p,'start'); L((1010,y),(942,y)); R(920,y,n,'5.1kΩ'); L((898,y),(870,y),(870,y+8)); gnd(870,y+8)
pn(420,215,'VCCIO  4','start'); pn(420,250,'3V3OUT  17','start'); L((420,215),(385,215),(385,250)); L((420,250),(340,250)); dot(385,250)
L((340,250),(340,268)); L((328,268),(352,268)); L((328,276),(352,276)); L((340,276),(340,290)); gnd(340,290); T(322,276,'C6 100 nF','end','s')
pn(420,325,'GND  7, 18, 21, 25','start'); pn(420,350,'TEST  26','start'); L((420,325),(395,325),(395,375)); L((420,350),(395,350)); dot(395,350)
pn(210,375,'GND','end'); L((210,375),(420,375)); dot(395,375); L((640,375),(1010,375)); pn(1010,375,'GND','start'); L((420,375),(640,375),c='w dash')
F5=svg(1200,420,'STM32H7 USART3를 FT232RL과 USB-C를 거쳐 PC에 연결하는 시리얼 포트 회로')

# ---------- FDCAN ----------
B(20,30,180,390); T(110,58,'STM32H743VIT6','middle','h'); B(440,30,150,390); T(515,58,'U3  TCAN337G','middle','h'); B(1040,30,140,390); T(1110,58,'J15  CAN','middle','h')
for y,p,f,u,net,d in [(110,'PD1','FDCAN1_TX','TXD  1','CAN_TX',1),(170,'PD0','FDCAN1_RX','RXD  4','CAN_RX',-1),(240,'PD2','GPIO','FAULT  5','CAN_FAULT',-1),(300,'PD3','GPIO','S  8','CAN_SILENT',1)]:
    pn(200,y,P(p),'end'); T(30,y+5,f,'start','s'); pn(440,y,u,'start'); T(245,y-11,net,'middle','n'); arrow(424 if d>0 else 222,y,d)
    if y<200: L((200,y),(278,y)); R(300,y,'R38' if y==110 else 'R39','33Ω'); L((322,y),(440,y))
    else: L((200,y),(440,y))
for x,y,n in ((380,110,'R41'),(345,240,'R40')): L((x,y),(x,y-12)); B(x-7,y-36,14,24,'part'); L((x,y-36),(x,y-44)); L((x-9,y-44),(x+9,y-44)); T(x-12,y-20,n+' 10k','end','s') if n=='R40' else T(x+12,y-20,n+' 10k','start','s'); T(x,y-49,'+3V3','middle','n'); dot(x,y)
L((380,300),(380,310)); B(373,310,14,24,'part'); L((380,334),(380,340)); gnd(380,340); dot(380,300); T(392,327,'R16','start','s')
pn(440,375,'VCC  3','start'); T(214,380,'+3V3','start','n'); L((250,375),(265,375),c='w pwr'); B(265,368,40,14,'part'); T(285,362,'FB4','middle','s'); L((305,375),(440,375),c='w pwr'); cap(345,375,425,'C9',''); gnd(345,425); cap(400,375,425,'C7',''); gnd(400,425)
pn(590,385,'GND  2','end'); L((590,385),(606,385),(606,393)); gnd(606,393)
for y,u,c,n,r in [(110,'CANH  7','1  CANH','CANH','R43'),(290,'CANL  6','2  CANL','CANL','R44')]:
    pn(590,y,u,'end'); L((590,y),(708,y)); R(730,y,r,'0Ω'); L((752,y),(1040,y)); pn(1040,y,c,'start'); T(625,y-7,n+'_T','middle','n'); T(1005,y-7,n,'middle','n')
B(630,175,50,50,'nc'); T(655,205,'D18','middle','s'); L((655,110),(655,175),c='w dash'); L((655,225),(655,290),c='w dash')
B(705,175,50,50,'nc'); T(730,205,'L1','middle','s'); T(710,318,'L1, D18: 옵션 (미실장)','middle','s')
for a,b in (((695,110),(695,190)),((695,210),(695,290)),((765,110),(765,190)),((765,210),(765,290))): L(a,b,c='w dash')
for a,b,y in ((695,705,190),(695,705,210),(755,765,190),(755,765,210)): L((a,y),(b,y),c='w dash')
L((820,110),(820,118)); B(806,118,28,18,'osc'); T(840,132,'JP1','start','s'); L((820,136),(820,148)); B(813,148,14,30,'part'); T(834,168,'R17 60.4Ω','start','s'); L((820,178),(820,222)); dot(820,200)
B(813,222,14,30,'part'); T(806,242,'R42','end','s'); L((820,252),(820,264)); B(806,264,28,18,'osc'); T(840,278,'JP4','start','s'); L((820,282),(820,290)); dot(820,110); dot(820,290)
L((820,200),(880,200)); cap(880,200,245,'',''); gnd(880,245); T(896,217,'C8','start','s')
L((965,110),(965,165)); B(925,165,80,50,'part'); T(965,187,'D11','middle','b'); T(965,205,'ESD 6 pF','middle','s'); L((965,215),(965,290)); dot(965,110); dot(965,290); L((1005,190),(1022,190),(1022,198)); gnd(1022,198)
pn(1040,385,'3  GND','start'); L((1040,385),(1022,385),(1022,393)); gnd(1022,393)
F6=svg(1200,465,'STM32H743VIT6 FDCAN1을 TCAN337G 트랜시버를 거쳐 CAN 커넥터에 연결하는 회로')

# ---------- UART 헤더, LED, 스위치 ----------
B(30,30,190,600); T(125,58,'STM32H743VIT6','middle','h')
def hr(y,p,f,x1): pn(220,y,P(p),'end'); T(42,y+5,f,'start','s'); L((220,y),(x1,y))
B(790,85,150,150); T(865,75,'J18  UART 헤더','middle','b')
hr(140,'PA9','USART1_TX',468); R(490,140,'R26','1kΩ'); L((512,140),(790,140)); T(630,133,'UART1_TXD','middle','n'); arrow(770,140,1)
hr(175,'PA10','USART1_RX',468); R(490,175,'R27','1kΩ'); L((512,175),(790,175)); T(630,168,'UART1_RXD','middle','n'); arrow(240,175,-1)
dot(340,175); L((340,175),(340,212),(358,212)); B(358,205,44,14,'part'); T(410,217,'R28 10kΩ → +3V3','start','s')
L((790,105),(660,105)); R(638,105,'R29','0Ω DNP'); L((616,105),(580,105)); T(572,110,'+3V3','end','n')
for y,t in ((105,'1  3V3 (기본 개방)'),(140,'2  TX'),(175,'3  RX'),(210,'4  GND')): pn(790,y,t,'start')
L((790,210),(740,210),(740,218)); gnd(740,218)
T(965,140,'상대 장치의 RX로','start','s'); T(965,175,'상대 장치의 TX에서','start','s')
for i,(p,f,rr,ld,t,k) in enumerate((('PE9','LED1_MCU','R20','LED1','LED1 녹색','MCU 동작'),('PE11','LED2_ETH','R21','LED2','LED2 황색','Ethernet 상태'),('PE13','LED3_SPARE','R22','LED3','LED3 적색','여분'))):
    y=280+i*45; hr(y,p,f,468); R(490,y,rr,'1kΩ'); L((512,y),(600,y)); o.append(f'<polygon class="part" points="600,{y-9} 600,{y+9} 618,{y}"/>'); L((618,y-10),(618,y+10)); L((618,y),(690,y)); T(720,y+5,f'{t}: {k}','start','s')
    if i<2: dot(690,y)
L((690,280),(690,392)); gnd(690,392)
for i,(p,rr,cc) in enumerate((('PE2','R23','C45'),('PE3','R24','C46'),('PE4','R25','C47'))):
    y=470+i*62; n=i+1; hr(y,p,f'SW{n}_IN',900); T(300,y-7,f'SW{n}_IN','middle','n')
    dot(420,y); L((420,y),(420,y-20)); L((420,y-20),(438,y-20)); B(438,y-27,44,14,'part'); T(490,y-15,f'{rr} 10kΩ → +3V3','start','s')
    dot(700,y); L((700,y),(700,y+12)); L((688,y+12),(712,y+12)); L((688,y+19),(712,y+19)); L((700,y+19),(700,y+28)); gnd(700,y+28); T(720,y+24,f'{cc} 100 nF','start','s')
    o.append(f'<circle cx="904" cy="{y}" r="4" class="nc"/><circle cx="944" cy="{y}" r="4" class="nc"/>'); L((902,y-12),(946,y-12)); L((924,y-12),(924,y-20)); L((948,y),(1000,y),(1000,y+8)); gnd(1000,y+8); T(1025,y+5,f'SW{n}','start','b')
F7=svg(1200,650,'USART1 UART 헤더, LED 3개, 택트 스위치 3개를 STM32H743VIT6에 연결하는 회로')

# ---------- RS-485 반이중 ----------
B(20,30,190,340); T(115,58,'STM32H743VIT6','middle','h'); B(440,30,150,340); T(515,58,'U5  ST1480AB','middle','h'); B(1050,30,130,340); T(1115,58,'J19  RS-485','middle','h')
for y,p,f,u,net,d_ in [(130,'PC11','UART4_RX','RO  1','RS485_RX',-1),(200,'PA15','UART4_DE','','RS485_DE',1),(270,'PC10','UART4_TX','DI  4','RS485_TX',1)]:
    pn(210,y,P(p),'end'); T(30,y+5,f,'start','s'); T(262,y-9,net,'middle','n'); L((210,y),(440 if u else 410,y))
    if u: pn(440,y,u,'start'); arrow(424 if d_>0 else 232,y,d_)
L((410,185),(410,215)); dot(410,200)
for y,u in ((185,'RE  2'),(215,'DE  3')): L((410,y),(440,y)); pn(440,y,u,'start')
L((350,130),(350,118)); B(343,94,14,24,'part'); L((350,94),(350,86)); L((341,86),(359,86)); T(362,110,'R46 10k','start','s'); T(350,80,'+3V3','middle','n'); dot(350,130)
L((340,200),(340,208)); B(333,208,14,24,'part'); L((340,232),(340,240)); gnd(340,240); T(326,225,'R45 2.2k','end','s'); dot(340,200)
pn(440,320,'VCC  8','start'); L((440,320),(300,320),c='w pwr'); T(292,325,'+3V3','end','n'); cap(360,320,345,'',''); gnd(360,345); T(345,348,'C48, C49','end','s')
pn(590,330,'GND  5','end'); L((590,330),(610,330),(610,338)); gnd(610,338)
for y,u,c_,n in [(110,'B  7','2  B (−)','RS485_B'),(270,'A  6','1  A (+)','RS485_A')]:
    pn(590,y,u,'end'); L((590,y),(1050,y)); pn(1050,y,c_,'start'); T(632,y-9,n,'middle','n')
pn(1050,330,'3  GND','start'); L((1050,330),(1030,330),(1030,338)); gnd(1030,338)
L((690,110),(690,120),c='w dash'); B(683,120,14,24,'nc'); L((690,144),(690,152),c='w dash'); gnd(690,152); T(704,137,'R48','start','s')
L((690,270),(690,252),c='w dash'); B(683,228,14,24,'nc'); L((690,228),(690,218),c='w dash'); L((681,218),(699,218)); T(690,211,'+3V3','middle','n'); T(704,245,'R47','start','s')
T(725,300,'R47, R48: 680 Ω 옵션 (미실장)','middle','s')
L((820,110),(820,124)); B(806,124,28,18,'osc'); T(842,138,'JP3 종단','start','s'); L((820,142),(820,175)); B(813,175,14,32,'part'); T(836,196,'R30 120Ω','start','s'); L((820,207),(820,270)); dot(820,110); dot(820,270)
L((955,110),(955,165)); B(910,165,90,46,'part'); T(955,185,'D15','middle','b'); T(955,203,'SM712','middle','s'); L((955,211),(955,270)); dot(955,110); dot(955,270); L((1000,188),(1022,188),(1022,196)); gnd(1022,196)
F8=svg(1200,390,'STM32H743VIT6 UART4를 ST1480AB 반이중 트랜시버를 거쳐 RS-485 단자대에 연결하는 회로')

# ---------- 전원 입력 ----------
B(20,60,120,90); T(80,50,'J16  외부 5 V','middle','b'); T(130,95,'1  +5V','end','b'); T(130,135,'2  GND','end','b')
B(20,240,120,130); T(80,230,'J20  USB-C (전원만)','middle','b'); T(130,275,'VBUS','end','b'); T(130,315,'CC1, CC2','end','b'); T(130,355,'GND','end','b')
L((140,90),(640,90),c='w pwr'); B(173,83,44,14,'part'); T(195,76,'F1','middle','s'); B(240,75,70,30,'part'); T(275,95,'Q1','middle','b'); T(275,122,'역극성 차단','middle','s')
L((140,130),(165,130),(165,138)); gnd(165,138)
cap(325,90,150,'D12','TVS'); gnd(325,150); cap(405,90,150,'C50','4.7 µF'); gnd(405,150)
dot(530,90); L((530,90),(530,104)); B(523,104,14,28,'part'); T(544,123,'R31 33kΩ','start','s'); L((530,132),(530,170)); dot(530,150); L((530,150),(640,150)); B(523,170,14,28,'part'); T(544,189,'R32 10kΩ','start','s'); L((530,198),(530,206)); gnd(530,206)
L((140,270),(640,270),c='w pwr'); B(173,263,44,14,'part'); T(195,256,'F2','middle','s'); cap(325,270,330,'D16','TVS'); gnd(325,330); cap(405,270,330,'C51','4.7 µF'); gnd(405,330)
L((140,310),(173,310)); B(173,303,44,14,'part'); L((217,310),(240,310),(240,318)); gnd(240,318); T(195,340,'R33, R34 5.1kΩ','middle','s'); L((140,350),(155,350),(155,358)); gnd(155,358)
B(640,60,170,250); T(725,48,'U6  TPS2116','middle','b')
for y,t in ((90,'VIN1  3'),(120,'MODE  5'),(150,'PR1  4'),(270,'VIN2  6')): T(650,y+5,t,'start','b')
dot(622,90); L((622,90),(622,120),(640,120))
T(800,95,'2, 7  VOUT','end','b'); T(800,235,'8  ST (미연결)','end','s'); T(800,295,'1  GND','end','b'); L((810,290),(830,290),(830,298)); gnd(830,298)
L((810,90),(1000,90),c='w pwr'); T(905,80,'+5V','middle','n'); cap(860,90,150,'C41, C42',''); gnd(860,150)
B(1000,60,180,70,'part'); T(1090,90,'U4  AZ1117','middle','b'); T(1090,111,'3.3 V: MCU, EVB, U3, U5 등','middle','s')
F9=svg(1200,390,'외부 5 V 단자 J16과 전원 전용 USB-C J20을 TPS2116이 자동으로 골라 5 V와 3.3 V를 만드는 회로')

def tbl(head,rows): return '<div class="scroll"><table><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
wires=tbl(['신호','EVB 핀 (실크)','STM32H743VIT6 핀 (번호)','방향','직렬 저항','비고'],[
['TX_EN','J1-1.1 (TXE)','PB11 (47) / AF11','MCU → PHY','33 Ω',''],
['TXD0','J1-1.2 (TX0)','PB12 (51) / AF11','MCU → PHY','33 Ω',''],
['TXD1','J1-1.3 (TX1)','PB13 (52) / AF11','MCU → PHY','33 Ω','FDCAN2는 PB12/PB13 대신 PB5/PB6 사용'],
['REF_CLK','J1-1.8 (CLK)','PA1 (23) / AF11','발진기 → 양쪽','33 Ω × 2','<strong>EVB에 클록원이 없음</strong>'],
['RXD1','J1-3.3 (RX1)','PC5 (33) / AF11','PHY → MCU','EVB에 22 Ω','PHYAD0 스트랩 겸용'],
['RXD0','J1-3.4 (RX0)','PC4 (32) / AF11','PHY → MCU','EVB에 22 Ω','MODE3 스트랩 겸용'],
['CRS_DV','J1-3.6 (CDV)','PA7 (31) / AF11','PHY → MCU','EVB에 22 Ω','MODE1 스트랩 겸용'],
['MDC','J1-3.7 (MDC)','PC1 (16) / AF11','MCU → PHY','–','EVB에 4.7 kΩ 풀업'],
['MDIO','J1-3.8 (MIO)','PA2 (24) / AF11','양방향','–','EVB에 4.7 kΩ 풀업'],
['nINT','J1-3.9 (INT)','PD15 (62) / GPIO','PHY → MCU','–','오픈드레인, Low 활성. EVB에 4.7 kΩ 풀업'],
['nRST','J1-3.10 (RST)','PD14 (61) / GPIO','MCU → PHY','100 Ω','오픈드레인. EVB에 10 kΩ + 0.1 µF'],
['3V3','J1-1.10 (3V3)','3V3','전원','–','10 µF + 100 nF 추가'],
['GND','J1-1.6, J1-1.9','GND','전원','–','<strong>두 핀 모두</strong> 연결'],
['RX_ER','J1-3.5 (RXE)','미연결','–','–','STM32H7의 RMII는 RX_ER을 쓰지 않음'],
['WAKE_IN / INH / ENABLE','J1-3.1 / 2 / 11','미연결','–','–','TC10 시험 때만 사용. INH는 오픈소스 출력이라 그때 외부 풀다운 필요'],
['VBATR','J1-1.7 (VBT)','미연결','–','–','R28이 미실장이라 보드 안에서도 끊겨 있음']])
straps=tbl(['항목','설정 부품','값','의미'],[
['MODE0','J5, R9 1 kΩ / R10 4.7 kΩ','J5 닫음 = 1, 열림 = 0','Master / Slave'],
['MODE1 (CRS_DV)','R13 풀업','1','Autonomous: 소프트웨어 명령 없이 링크 시도'],
['MODE3:2 (RXD0, RXD3)','R15 풀업, R14 풀다운','10','50 MHz REFCLKIN'],
['PHYAD1:0 (RX_ER, RXD1)','R20 풀업, R17 풀다운','10','PHY 주소 2 (스트랩은 2비트)'],
['VBAT','J6','닫음','VBAT를 3.3 V에서 공급. ENABLE도 High가 됨']])
clk=tbl(['방식','구성','판단'],[
['<strong>A. 외부 50 MHz 발진기</strong>','Y1 하나로 PA1과 EVB CLK를 함께 구동 (그림 1)','<strong>권장.</strong> MCU 설정과 무관하게 동작하고 문제를 분리하기 쉬움'],
['B. STM32 MCO2 (PC9)','PLL2로 50 MHz를 만들어 R7을 거쳐 같은 분기점에 공급. Y1은 미실장 (그림 3)','원가 절감용 대안. HSE가 크리스털이나 정밀 발진기일 때만. PLL 지터가 PHY 요구 조건에 맞는지 확인 필요']])
bom=tbl(['기호','값','용도','실장'],[
['J10, J11','1.27 mm 1×12 암소켓','EVB J1-1, J1-3','실장'],
['J12, J13','1.27 mm 1×3 암소켓','EVB J1-2, J1-4 (신호 없음, 정렬용)','권장'],
['Y1','Abracon ASE-50.000MHZ-LC-T (50 MHz, 3.3 V CMOS, ±50 ppm)','RMII 공통 클록','실장'],
['FB1','600 Ω @ 100 MHz','Y1 전원 필터','실장'],
['R1–R5','33 Ω','TX 3선, 클록 2가지 소스 종단','실장'],
['R6','100 Ω','nRST 직렬','실장'],
['C1 / C2 / C3','10 µF / 100 nF / 100 nF','EVB 3V3, Y1 디커플링','실장'],
['R7','0 Ω','MCO2 클록 선택','DNP'],
['R8, R9, R10','0 Ω','ENABLE, WAKE_IN, INH (TC10)','DNP'],
['R11','100 kΩ','INH 풀다운 (TC10)','DNP'],
['U2','FT232RL (SSOP-28)','USB–UART 변환','실장'],
['J14 / D10','USB-C 2.0 소켓 / USBLC6-2SC6','PC 연결 / ESD 보호','실장'],
['R12, R13','1 kΩ','UART 직렬, 역전류 제한','실장'],
['R14, R15','5.1 kΩ','USB-C CC1, CC2 풀다운','실장'],
['FB2, C4 / C5 / C6','600 Ω @ 100 MHz, 4.7 µF / 100 nF / 100 nF','U2 전원 필터','실장'],
['U3','TCAN337GDR (SOIC-8)','CAN FD 트랜시버 (3.3 V, 5 Mbps)','실장'],
['R38, R39','33 Ω','CAN TXD, RXD 직렬 저항','실장'],
['R40, R41','10 kΩ','FAULT 풀업, TXD 풀업','실장'],
['J15 / D11','3핀 단자대 / PESD2CANFD24V-T','CAN 연결 / ESD 보호','실장'],
['R16','10 kΩ','S 풀다운 (기본값: 정상 동작)','실장'],
['R17, R42, C8, JP1, JP4','60.4 Ω 1/4 W ×2, 4.7 nF, 2핀 점퍼 ×2','버스 분할 종단','실장'],
['FB4, C7, C9','600 Ω @ 100 MHz, 100 nF, 10 µF','U3 전원 필터','실장'],
['R43, R44','0 Ω ×2','초크 대신 연결','실장'],
['L1, D18 / C52, C53','1812CAN-104, PESD2CANFD24V-T / 33 pF ×2','EMC 시험에서 필요할 때의 초크와 보호 / 버스 필터','DNP'],
['X1, C10, C11','ECS-250-10-33B-CWN-TR (25 MHz, CL 10 pF), 12 pF ×2','MCU HSE','실장'],
['J18','2.54 mm 1×4 핀헤더','일반 UART (USART1)','실장'],
['R26, R27','1 kΩ','UART 직렬, 역전류 제한','실장'],
['R28','10 kΩ','UART RX 풀업 (선이 빠졌을 때 오수신 방지)','실장'],
['R29','0 Ω','J18로 3.3 V 내보내기','DNP'],
['LED1 / LED2 / LED3','녹색 / 황색 / 적색 0603','MCU 동작 / Ethernet / 여분','실장'],
['R20–R22','1 kΩ','LED 전류 제한 (약 1.3 mA)','실장'],
['SW1–SW3','SMD 택트 스위치 (B3U-1000P, SW4와 동일)','사용자 스위치','실장'],
['R23–R25, C45–C47','10 kΩ, 100 nF','스위치 풀업, 채터링 감소','실장'],
['U5','ST1480ABDR (SOIC-8)','RS-485 반이중 트랜시버','실장'],
['J19 / D15','3핀 단자대 / SM712','RS-485 연결 / ESD 보호','실장'],
['R45 / R46','2.2 kΩ / 10 kΩ','DE 풀다운 (리셋 중 송신 금지) / RX 풀업','실장'],
['R47, R48','680 Ω 1/4 W ×2','버스 바이어스 옵션','DNP'],
['R30, JP3','120 Ω 1/4 W, 2핀 점퍼','버스 종단','실장'],
['C48, C49','100 nF, 10 µF','U5 디커플링','실장'],
['J16, F1, Q1, D12, C50','2핀 단자대, PPTC 1.1 A, AO3401A, SMAJ5.0A, 4.7 µF','외부 5 V 입력과 보호, 역극성 차단','실장'],
['J20, R33, R34, F2, D16, C51','USB-C 6핀 소켓, 5.1 kΩ ×2, PPTC 1.1 A, SMAJ5.0A, 4.7 µF','USB 전원 입력과 보호','실장'],
['U6, R31, R32','TPS2116DRL, 33 kΩ, 10 kΩ','전원 자동 선택, 전환 전압 설정','실장'],
['U4, C41–C44','AZ1117CH-3.3, 22 µF ×2 (C43은 탄탈), 100 nF ×2','5 V → 3.3 V, U6 출력 디커플링','실장'],
['D13, R19','녹색 LED, 1 kΩ','전원 표시','실장'],
['J17 / SW4, C40 / JP2, R18','SWD 10핀 / 리셋 스위치, 100 nF / BOOT0 점퍼, 10 kΩ','디버그, 리셋, 부트','실장'],
['R35–R37 / D17','22 Ω ×3 / USBLC6-4SC6','SWD 직렬 저항 / SWD와 NRST의 ESD 보호','실장']])
rs_t=tbl(['J19 핀','이름 (U5 핀)','상대 장치에 연결할 곳'],[
['1','A, + (6번)','A (+)'],['2','B, − (7번)','B (−)'],['3','GND (5번)','GND']])
pw_t=tbl(['연결한 전원','보드가 쓰는 전원'],[['J16만','외부 5 V'],['J20만','USB 5 V'],['둘 다','외부 5 V. 약 4.3 V 아래로 떨어지거나 빠지면 USB로 전환'],['J14만 (PC 통신용)','켜지지 않음. U2만 동작']])
import csv,pathlib
_b=list(csv.reader(open(pathlib.Path(__file__).resolve().parents[1]/'kicad_lan8770/LAN8770_H743_Board_BOM.csv',encoding='utf-8-sig')))[1:]
bom_all=tbl(['번호','기호','1대','2대','값','사양','품번 예시','실장'],[[r[0],r[1],r[2],r[3],r[4],r[5],r[7],r[8]] for r in _b]).replace('<table>','<table class="bom">')
n_fit=sum(int(r[2]) for r in _b if r[8]=='실장'); n_dnp=sum(int(r[2]) for r in _b)-n_fit
io_t=tbl(['부품','STM32 핀 (번호)','동작','펌웨어 이름'],[
['J18.2 / J18.3','PA9 (68) / PA10 (69)','USART1 TX / RX, AF7, 115200 8N1','<code>huart1</code>'],
['LED1 녹색','PE9 (39)','1초 주기 점멸 = 정상, 빠른 점멸(1초에 5번) = 오류, 멈춤 = 펌웨어 정지','<code>LED1_MCU</code>'],
['LED2 황색','PE11 (41)','꺼짐 = 링크 없음, 켜짐 = 링크 연결, 깜박임 = 송수신 중','<code>LED2_ETH</code>'],
['LED3 적색','PE13 (43)','여분. <code>IO_Led3(1)</code>로 켬','<code>LED3_SPARE</code>'],
['SW1 / SW2 / SW3','PE2 (1) / PE3 (2) / PE4 (3)','누르면 Low. 외부 풀업이 있으므로 내부 풀업은 필요 없음','<code>SW1_IN</code> – <code>SW3_IN</code>']])
mcu_t=tbl(['핀 (번호)','연결'],[
['VDD (11, 27, 50, 75, 100)','3.3 V. 핀마다 100 nF, 전체에 10 µF 이상 추가'],
['VSS (10, 26, 49, 74, 99)','GND'],
['VCAP (48, 73)','각각 2.2 µF 저ESR 세라믹을 GND로. <strong>3.3 V에 연결 금지</strong>'],
['VDDA (21), VREF+ (20), VSSA (19)','3.3 V를 페라이트 비드로 걸러 공급, 1 µF + 100 nF / VSSA는 GND'],
['VBAT (6)','3.3 V, 100 nF'],
['NRST (14), BOOT0 (94)','NRST는 100 nF를 GND로 / BOOT0는 10 kΩ 풀다운'],
['PH0 (12), PH1 (13)','HSE 25 MHz 크리스털과 부하 커패시터'],
['PA13 (72), PA14 (76)','SWDIO, SWCLK']])
can_t=tbl(['항목','CubeMX 설정'],[
['클록','HSE 25 MHz → PLL2 M=5, N=80, <strong>Q=5</strong> → 80 MHz. FDCAN 클록 소스 = PLL2Q'],
['프레임 형식','FD mode with BitRate Switching'],
['Nominal 500 kbps','Prescaler 1, Seg1 127, Seg2 32, SJW 32 (샘플 포인트 80%)'],
['Data 2 Mbps','Prescaler 1, Seg1 31, Seg2 8, SJW 8 (샘플 포인트 80%)'],
['메시지 RAM','Rx FIFO0 8개, Tx FIFO 8개, 요소 크기 모두 64바이트']])
faults=tbl(['증상','먼저 볼 곳'],[
['COM 포트가 안 보임','USB 케이블이 충전 전용인지, R14·R15(CC 풀다운), D+/D− 뒤바뀜, FTDI 드라이버'],
['포트는 있으나 출력이 없거나 깨짐','TX/RX 교차, 115200 8N1, STM32 클록 설정, U2 VCCIO(3.3 V)'],
['CAN tx_err 증가, 수신 없음','상대가 없거나 속도 불일치. CANH/CANL 뒤바뀜, 종단 저항(약 60 Ω), U3의 3.3 V와 S(PD3) Low 확인'],
['CAN 2.0은 되나 FD는 실패','상대가 CAN FD 미지원, Data 속도나 샘플 포인트 불일치'],
['HAL_ETH_Init()이 타임아웃','PA1에 50 MHz가 없음. MAC의 DMA 리셋은 REF_CLK가 있어야 끝남'],
['PHY ID가 0xFFFF','MDIO/MDC 배선, nRST 레벨, 3V3, PHY 주소. J6이 열려 VBAT·ENABLE이 없는 경우'],
['PHY ID가 다른 값','같은 MDIO 버스에 다른 PHY가 있거나 읽기 오류. 배선과 MDC 속도 확인'],
['ID는 정상, 링크 없음','양쪽 J5 설정과 T1 배선부터 확인. 양쪽이 모두 Master이거나 모두 Slave. 상대가 100BASE-T1이 아님. TRXP/TRXN 뒤바뀜. 클록 오차'],
['링크는 되나 수신 없음 / CRC 오류','RMII 배선 길이, GND 부족, PA1과 CLK의 배선 길이 차이'],
['송신은 되나 ping 실패','D-Cache와 디스크립터 배치(MPU), MAC이 100M 전이중으로 고정되었는지'],
['리셋마다 모드나 주소가 바뀜','RXD0, RXD1, CRS_DV에 MCU 풀업/풀다운이 켜져 스트랩을 밀고 있음']])
code='''/* CubeMX: ETH = RMII, 핀은 표와 같이 지정, PHY = User PHY
 * PD14 = Output Open-Drain, 초기값 Low / PD15 = Input
 * RMII 핀은 모두 GPIO_NOPULL, Very High speed                       */
#define PHY_ID1        0x02
#define PHY_ID2        0x03
#define T1_MODE_STAT   0x11      /* bit0 = link up */

static uint32_t phy_addr = 0xFF;

/* 1) MX_ETH_Init()보다 먼저 호출 */
void LAN8770_HwReset(void)
{
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_RESET);
  HAL_Delay(20);                 /* 전원과 50 MHz 안정 대기 (여유값) */
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_14, GPIO_PIN_SET);
  HAL_Delay(50);                 /* RC 상승 약 1 ms + PHY 기동 (여유값) */
}

/* 2) MX_ETH_Init() 다음에 호출: 주소 검색과 ID 확인 */
HAL_StatusTypeDef LAN8770_Find(ETH_HandleTypeDef *heth)
{
  uint32_t id1, id2;
  for (uint32_t a = 0; a < 32; a++) {
    if (HAL_ETH_ReadPHYRegister(heth, a, PHY_ID1, &id1) != HAL_OK) continue;
    if (HAL_ETH_ReadPHYRegister(heth, a, PHY_ID2, &id2) != HAL_OK) continue;
    if (id1 == 0x0007 && (id2 & 0xFFF0) == 0xC150) { phy_addr = a; return HAL_OK; }
  }
  return HAL_ERROR;
}

/* 3) 주기적으로 호출: 링크가 올라오면 MAC을 100M 전이중으로 시작 */
void LAN8770_Poll(ETH_HandleTypeDef *heth)
{
  static uint8_t up = 0;
  uint32_t v;
  if (phy_addr > 31 ||
      HAL_ETH_ReadPHYRegister(heth, phy_addr, T1_MODE_STAT, &v) != HAL_OK) return;
  uint8_t now = v & 1u;
  if (now && !up) {
    ETH_MACConfigTypeDef mac = {0};
    HAL_ETH_GetMACConfig(heth, &mac);
    mac.Speed = ETH_SPEED_100M;
    mac.DuplexMode = ETH_FULLDUPLEX_MODE;
    HAL_ETH_SetMACConfig(heth, &mac);
    HAL_ETH_Start_IT(heth);      /* LwIP 사용 시 netif_set_link_up()도 호출 */
  } else if (!now && up) {
    HAL_ETH_Stop_IT(heth);
  }
  up = now;
}

/* 4) 시리얼 모니터: USART3 (PD8 TX, PD9 RX), 115200 8N1
 *    CubeMX에서 huart3를 Asynchronous로 생성, main.c에 #include <stdio.h> */
extern UART_HandleTypeDef huart3;

int __io_putchar(int ch)         /* CubeIDE(GCC)의 printf 출력 연결 */
{
  uint8_t c = (uint8_t)ch;
  HAL_UART_Transmit(&huart3, &c, 1, 10);
  return ch;
}

void LAN8770_Monitor(ETH_HandleTypeDef *heth)   /* while(1)에서 호출 */
{
  static uint32_t last = 0;
  uint32_t id1 = 0, id2 = 0, st = 0;
  if (HAL_GetTick() - last < 1000) return;      /* 1초 간격 */
  last = HAL_GetTick();
  if (phy_addr > 31) { printf("[%lu] PHY not found\\r\\n", (unsigned long)last); return; }
  if (HAL_ETH_ReadPHYRegister(heth, phy_addr, PHY_ID1, &id1) != HAL_OK ||
      HAL_ETH_ReadPHYRegister(heth, phy_addr, PHY_ID2, &id2) != HAL_OK ||
      HAL_ETH_ReadPHYRegister(heth, phy_addr, T1_MODE_STAT, &st) != HAL_OK) {
    printf("[%lu] MDIO error\\r\\n", (unsigned long)last);
    return;
  }
  printf("[%lu] addr=%lu id=%04lX:%04lX link=%s crc_err=%lu align_err=%lu\\r\\n",
         (unsigned long)last, (unsigned long)phy_addr,
         (unsigned long)id1, (unsigned long)id2, (st & 1u) ? "UP" : "DOWN",
         (unsigned long)heth->Instance->MMCRCRCEPR,
         (unsigned long)heth->Instance->MMCRAEPR);
}

/* 5) CAN FD: FDCAN1 (PD0 RX, PD1 TX), 500 kbps / 2 Mbps */
extern FDCAN_HandleTypeDef hfdcan1;

HAL_StatusTypeDef CAN_Start(void)              /* MX_FDCAN1_Init() 다음에 1회 */
{
  HAL_GPIO_WritePin(GPIOD, GPIO_PIN_3, GPIO_PIN_RESET);      /* S = Low: 정상 동작 */
  if (HAL_FDCAN_ConfigGlobalFilter(&hfdcan1, FDCAN_ACCEPT_IN_RX_FIFO0,
        FDCAN_ACCEPT_IN_RX_FIFO0, FDCAN_REJECT_REMOTE, FDCAN_REJECT_REMOTE) != HAL_OK)
    return HAL_ERROR;
  /* 2 Mbps 데이터 구간의 송신 지연 보상: offset = Prescaler x Seg1 */
  if (HAL_FDCAN_ConfigTxDelayCompensation(&hfdcan1, 31, 0) != HAL_OK) return HAL_ERROR;
  if (HAL_FDCAN_EnableTxDelayCompensation(&hfdcan1) != HAL_OK) return HAL_ERROR;
  return HAL_FDCAN_Start(&hfdcan1);
}

void CAN_Monitor(void)                         /* while(1)에서 호출 */
{
  static uint32_t last = 0;
  static uint8_t tx[8];
  uint8_t rx[64];
  FDCAN_RxHeaderTypeDef rh;

  while (HAL_FDCAN_GetRxFifoFillLevel(&hfdcan1, FDCAN_RX_FIFO0) > 0) {
    if (HAL_FDCAN_GetRxMessage(&hfdcan1, FDCAN_RX_FIFO0, &rh, rx) != HAL_OK) break;
    printf("CAN RX id=0x%lX data0=%02X\\r\\n", (unsigned long)rh.Identifier, rx[0]);
  }
  if (HAL_GetTick() - last < 1000) return;
  last = HAL_GetTick();

  FDCAN_ProtocolStatusTypeDef ps;
  FDCAN_ErrorCountersTypeDef ec;
  HAL_FDCAN_GetProtocolStatus(&hfdcan1, &ps);
  HAL_FDCAN_GetErrorCounters(&hfdcan1, &ec);
  /* fault_pin: U3 FAULT의 현재 레벨(PD2). 고장 때의 레벨은 보드에서 확인 */
  printf("CAN tx_err=%lu rx_err=%lu bus_off=%lu fault_pin=%d\\r\\n", (unsigned long)ec.TxErrorCnt,
         (unsigned long)ec.RxErrorCnt, (unsigned long)ps.BusOff,
         (int)HAL_GPIO_ReadPin(GPIOD, GPIO_PIN_2));
  if (ps.BusOff) {                             /* Bus-Off 복구 시작 */
    CLEAR_BIT(hfdcan1.Instance->CCCR, FDCAN_CCCR_INIT);
    return;
  }

  FDCAN_TxHeaderTypeDef th = {0};
  th.Identifier = 0x123;
  th.IdType = FDCAN_STANDARD_ID;
  th.TxFrameType = FDCAN_DATA_FRAME;
  th.DataLength = FDCAN_DLC_BYTES_8;
  th.ErrorStateIndicator = FDCAN_ESI_ACTIVE;
  th.BitRateSwitch = FDCAN_BRS_ON;
  th.FDFormat = FDCAN_FD_CAN;
  th.TxEventFifoControl = FDCAN_NO_TX_EVENTS;
  tx[0]++;
  if (HAL_FDCAN_GetTxFifoFreeLevel(&hfdcan1) > 0)
    HAL_FDCAN_AddMessageToTxFifoQ(&hfdcan1, &th, tx);
}'''.replace('&','&amp;').replace('<','&lt;')
html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LAN8770 STM32H7 연결 가이드</title>
<meta name="claude:search" content="EVB-LAN8770-RMII 100BASE-T1 평가 보드를 STM32H743VIT6에 RMII로 연결해 시험하는 하드웨어 가이드. 배선 회로도, 핀 연결표, 50 MHz 클록 구성, 점퍼, 자체 보드용 소켓·옵션 회로, 초기화 코드, PC 시리얼 모니터와 CAN FD 포트 회로, 단계별 시험과 고장 진단을 담은 한국어 기술 문서.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/pretendard.min.css">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0f1217);--ink:light-dark(#10131a,#e9ecf2);--mut:light-dark(#4d5563,#a9b1bf);--blue:light-dark(#0b4f8a,#7dbcf0);--red:light-dark(#c1121f,#ff7b83);--pale:light-dark(#e6eef6,#1a2431);--line:light-dark(#c5ccd6,#3a4453)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 Pretendard,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;word-break:keep-all;overflow-wrap:break-word;overflow-x:clip}}
main{{max-width:1200px;margin:auto;padding:36px max(20px,3vw) 64px}}h1{{font-size:clamp(30px,4.4vw,46px);line-height:1.15;margin:0 0 14px;text-wrap:balance}}h2{{font-size:26px;line-height:1.3;margin:56px 0 12px;padding-top:18px;border-top:2px solid var(--ink)}}h3{{font-size:19px;margin:28px 0 8px}}p,li{{max-width:46em}}p{{margin:0 0 12px}}li{{margin-bottom:8px}}a{{color:var(--blue)}}
.key{{background:var(--pale);margin:22px 0;padding:18px 22px}}.key ul,.key ol{{margin:0;padding-left:1.3em}}.key li:last-child{{margin:0}}
figure{{margin:22px 0}}figcaption{{color:var(--mut);font-size:15px;margin-top:8px}}.scroll,pre{{overflow-x:auto}}svg{{display:block;width:100%;min-width:860px;height:auto}}
table{{border-collapse:collapse;width:100%;font-size:15px;line-height:1.45;margin:12px 0}}th{{text-align:left;border-bottom:2px solid var(--ink);padding:8px 12px 8px 0;white-space:nowrap}}td{{border-bottom:1px solid var(--line);padding:8px 12px 8px 0;vertical-align:top;min-width:86px}}.bom td:nth-child(1),.bom td:nth-child(3),.bom td:nth-child(4),.bom td:nth-child(8){{min-width:0;white-space:nowrap}}.bom td:nth-child(2){{width:20%}}.bom td:nth-child(6){{width:34%;min-width:180px}}
pre{{background:var(--pale);padding:18px;font:13.5px/1.55 ui-monospace,Menlo,Consolas,"DejaVu Sans Mono",Pretendard,monospace}}code{{font-family:ui-monospace,Menlo,Consolas,"DejaVu Sans Mono",monospace;font-size:.92em;overflow-wrap:anywhere}}
button{{font:inherit;min-height:44px;padding:0 18px;border:0;background:var(--blue);color:var(--bg);cursor:pointer}}button:focus-visible{{outline:3px solid var(--red);outline-offset:2px}}
text{{fill:var(--ink);font-size:14px}}.h{{font-size:18px;font-weight:700}}.b{{font-weight:600}}.s{{font-size:13px;fill:var(--mut)}}.n{{font-size:13px;fill:var(--blue);font-weight:600}}
.w{{fill:none;stroke:var(--ink);stroke-width:1.6}}.w.clk{{stroke:var(--red);stroke-width:2.4}}.w.dash{{stroke-dasharray:4 4;opacity:.35}}.w.pwr{{stroke-width:2.6}}.box{{fill:var(--pale);stroke:var(--ink);stroke-width:1.8}}.part{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}.osc{{fill:var(--bg);stroke:var(--red);stroke-width:2}}.pcb{{fill:var(--pale);stroke:var(--blue);stroke-width:2}}.dot{{fill:var(--ink)}}.use{{fill:var(--blue)}}.nc{{fill:var(--bg);stroke:var(--mut);stroke-width:1.5}}
@media print{{@page{{size:A4;margin:13mm}}main{{padding:0}}button{{display:none}}svg{{min-width:0}}.scroll,pre{{overflow:visible}}pre{{white-space:pre-wrap;font-size:10.5px}}body{{font-size:13px}}table{{font-size:11.5px}}tr,figure,.key{{break-inside:avoid}}h2,h3{{break-after:avoid}}h2{{margin-top:34px}}#sw,#pins{{break-before:page;border:0}}thead{{display:table-header-group}}}}
</style></head><body><main>
<h1>EVB-LAN8770-RMII를 STM32H743VIT6에 연결하기</h1>
<p>RMII 7선, 관리 버스 2선, 리셋·인터럽트, 3.3 V 전원으로 연결합니다. 여기에 <strong>50 MHz 클록을 외부에서 넣어 주어야</strong> 동작합니다. 설계 중인 MCU 보드의 소켓에 EVB를 모듈처럼 꽂아 쓰는 구성입니다. PC 모니터링용 USB 시리얼 포트, CAN FD 포트, 일반 UART 헤더, RS-485 반이중 포트, LED 3개, 스위치 3개를 함께 넣었습니다.</p>
<div class="key"><ul>
<li><strong>EVB에는 클록원이 없습니다.</strong> 50 MHz 하나를 EVB CLK(J1-1.8)와 STM32 PA1에 함께 넣으세요.</li>
<li><strong>J1 헤더는 1.27 mm 피치입니다.</strong> 보드에 1.27 mm 피치 암소켓을 넣으세요. 2.54 mm 소켓은 맞지 않습니다.</li>
<li><strong>J6은 꼭 닫으세요.</strong> J5는 닫으면 Master, 열면 Slave이며 상대편과 반대여야 합니다.</li>
<li><strong>상대도 100BASE-T1이어야 합니다.</strong> PC의 RJ45에는 직접 연결할 수 없습니다.</li>
<li><strong>핀부터 확보하세요.</strong> PA1, PA2, PC1, PA7, PC4, PC5는 대체 핀이 없으므로 다른 기능에 배정하지 마세요.</li></ul></div>
<figure><div class="scroll">{F1}</div><figcaption>그림 1. 전체 연결 회로도. 빨간 선은 50 MHz 클록입니다. Y1, R1–R6, C1–C3는 추가할 부품이고, 화살표는 신호 방향입니다.</figcaption></figure>

<h2 id="pins">연결표</h2>
{wires}
<p>TX와 클록의 33 Ω은 반사를 줄이는 소스 종단 시작값입니다. 구동하는 쪽(MCU, Y1) 가까이에 두고 파형을 보며 22–47 Ω에서 조정합니다.</p>
<figure><div class="scroll">{F2}</div><figcaption>그림 2. EVB를 <strong>윗면(부품면)</strong>에서 본 핀 배치. 파란 핀만 연결합니다. 헤더 핀은 아랫면으로 나와 있어, 뒤집어 보면 좌우가 바뀝니다.</figcaption></figure>
<h3>MCU 기본 회로 (STM32H743VIT6, LQFP-100)</h3>
{mcu_t}
<p>위 표의 핀 번호는 KiCad 라이브러리로 확인했습니다. 커패시터 값과 전원 구성은 ST AN4938의 기준 회로로 최종 확인하세요.</p>
<h3>다른 MCU로 바꿀 때</h3>
<ul><li><strong>STM32H753VIT6:</strong> 핀 배치가 모두 같고 암호화 기능이 추가된 제품입니다.</li>
<li><strong>STM32H723VGT6, STM32H733VGT6:</strong> LQFP-100의 핀 배치가 같습니다 (KiCad 라이브러리 비교). 메모리 구성이 달라 Ethernet 버퍼 주소와 클록 설정을 다시 정해야 합니다.</li>
<li><strong>STM32H735VGT6:</strong> 핀 번호와 전원 핀이 달라 <strong>같은 PCB에는 쓸 수 없습니다.</strong></li>
<li><strong>STM32H743ZIT6 (144핀):</strong> 칩 기능은 같지만 PCB와 핀 번호가 다릅니다. LCD나 외부 SDRAM을 추가할 때 고려하세요.</li></ul>

<h2>자체 보드에 넣을 회로</h2>
<p>그림 1을 기본 회로로 넣고, 그림 3의 옵션은 패드만 만들어 두세요. 기본 시험에서는 R7–R11을 모두 비워 둡니다.</p>
<figure><div class="scroll">{F4}</div><figcaption>그림 3. 클록 선택과 TC10 옵션. DNP는 미실장입니다. Y1과 R7은 <strong>둘 중 하나만</strong> 실장합니다. J10은 EVB의 J1-1, J11은 J1-3과 맞물립니다.</figcaption></figure>
{bom}
<h3>소켓 배치</h3>
<ul><li>EVB는 부품면이 위로 오게 꽂힙니다. 따라서 그림 2의 좌우 배치를 <strong>뒤집지 말고 그대로</strong> 자체 보드 윗면에 놓으면 됩니다.</li>
<li>User Guide에는 치수가 없습니다. 실크 그림의 비율로 계산하면 J1-1과 J1-3의 열 간격은 약 17.8 mm입니다. 이 값은 추정이므로 <strong>실물을 재거나 Microchip의 PCB 파일로 확인한 뒤</strong> 풋프린트를 확정하세요.</li>
<li>J1-2와 J1-4(각 3핀, 신호 없음)도 아랫면으로 핀이 나와 있습니다. 1×3 소켓을 함께 넣으면 한 칸 밀려 꽂히는 실수를 막고 고정도 좋아집니다. 넣지 않으려면 그 자리의 부품과 배선을 비워 두세요.</li>
<li>모듈 외곽선, 1번 핀, J2 단자대 방향을 실크로 표시하세요. J2가 보드 가장자리를 향하게 놓으면 T1 케이블을 연결하기 쉽습니다.</li>
<li>모듈 아랫면에도 부품이 있고 J2, J5, J6의 핀이 튀어나와 있습니다. 모듈 밑에는 키 큰 부품과 노출된 패드를 두지 말고, 소켓 높이와 핀 삽입 깊이는 실물로 확인하세요.</li></ul>
<h3>PCB 배치와 배선</h3>
<ul><li>MCU와 소켓은 가깝게 두고 RMII 배선은 50 mm 이내를 목표로 합니다. 단선 임피던스는 50 Ω, 바로 아래층은 끊김 없는 GND로 합니다.</li>
<li>Y1은 MCU와 J10 사이에 두고 R4, R5를 Y1 출력 바로 옆에 붙입니다. 두 클록 가지의 길이 차이는 10 mm 이내로 맞춥니다.</li>
<li>R1–R3은 MCU 쪽에 둡니다. RX 신호의 22 Ω은 EVB에 있으므로 추가하지 않습니다.</li>
<li>RXD0, RXD1, CRS_DV, RX_ER 넷에는 풀업·풀다운이나 다른 부품을 달지 마세요. 스트랩 값이 바뀝니다.</li>
<li>CLK50, nRST, MDC, MDIO, 3V3, GND에 테스트 포인트를 <strong>모듈 외곽 바깥에</strong> 두세요. 모듈을 꽂으면 밑에 있는 점은 측정할 수 없습니다. 클록 측정용 GND는 바로 옆에 둡니다.</li>
<li>3.3 V는 MCU의 VDD와 EVB에 같은 전원으로 공급합니다. EVB 소모 전류는 데이터시트로 확인하고 전원 용량에 더하세요.</li></ul>
<p>길이와 저항값은 일반적인 설계 시작값이며 Microchip이 지정한 값이 아닙니다.</p>

<h2>PC 모니터링용 시리얼 포트</h2>
<p>USART3를 USB–UART 변환 칩에 연결해 USB-C 케이블 하나로 PC에서 상태를 봅니다. PD8, PD9는 RMII 핀과 겹치지 않습니다. PC에서는 가상 COM 포트로 나타납니다.</p>
<figure><div class="scroll">{F5}</div><figcaption>그림 4. 시리얼 포트 회로. TX와 RX는 교차 연결입니다. 표시하지 않은 U2의 나머지 핀은 비워 둡니다.</figcaption></figure>
<ul><li><strong>통신 설정:</strong> 115200 bps, 8비트, 패리티 없음, 정지 1비트, 흐름 제어 없음.</li>
<li><strong>전원 분리:</strong> U2는 USB의 5 V로만 동작합니다. <strong>J14의 VBUS를 보드의 5 V나 3.3 V에 연결하지 마세요.</strong> 연결하면 PC와 보드 전원이 충돌합니다.</li>
<li><strong>역전류:</strong> 한쪽 전원만 켜졌을 때 신호선으로 흐르는 전류를 R12, R13이 약 3 mA 이하로 제한합니다.</li>
<li><strong>배선:</strong> USB D+/D−는 90 Ω 차동쌍으로 짧게 하고, D10을 커넥터 바로 옆에 둡니다. J14는 모듈에 가리지 않는 보드 가장자리에 배치합니다.</li>
<li><strong>디버거와 별개입니다.</strong> 이 포트는 상태 출력용이므로 펌웨어 다운로드용 SWD 헤더(PA13, PA14, NRST, 3V3, GND)도 따로 넣으세요.</li></ul>

<h2>CAN FD 포트</h2>
<p>FDCAN1을 PD0, PD1에 배정했습니다. RMII, 시리얼 핀과 겹치지 않으며 LAN8770과 동시에 사용할 수 있습니다. 일반 CAN 2.0 장치와도 연결할 수 있습니다.</p>
<figure><div class="scroll">{F6}</div><figcaption>그림 5. CAN FD 포트 회로. C8은 4.7 nF이고 C52, C53(미실장)은 생략했습니다. UART와 달리 TX는 TXD, RX는 RXD로 같은 이름끼리 연결합니다.</figcaption></figure>
<ul><li><strong>전원:</strong> U3는 3.3 V만 씁니다. FB4, C9, C7로 걸러 공급하고 C7은 3번 핀 바로 옆에 둡니다.</li>
<li><strong>MCU 쪽:</strong> R38은 MCU 옆, R39는 U3 옆에 둡니다. 신호를 보내는 쪽에서 반사를 줄이기 위해서입니다. R41은 MCU가 리셋 중일 때도 TXD를 High로 유지해 버스를 막지 않게 합니다.</li>
<li><strong>종단:</strong> 60.4 Ω 두 개와 4.7 nF로 나눈 분할 종단이며 공통 모드 잡음을 줄입니다. 이 보드가 버스 끝에 있으면 <strong>JP1과 JP4를 함께</strong> 닫고, 중간에 있으면 둘 다 엽니다.</li>
<li><strong>버스 전압 한계:</strong> U3의 버스 핀은 ±14 V까지만 견딥니다. D11은 정전기용이라 계속 걸리는 과전압은 막지 못합니다. 24 V 전원이 버스에 닿을 수 있는 장비에는 쓰지 마세요.</li>
<li><strong>초크는 기본으로 넣지 않습니다.</strong> 공통 모드 초크는 버스가 단락될 때 높은 과도 전압을 만들 수 있습니다. EMC 시험에서 필요하면 R43, R44를 빼고 L1과 D18을 함께 실장합니다.</li>
<li><strong>S (PD3):</strong> Low가 정상 동작, High가 수신 전용입니다. R16이 기본값을 Low로 잡으므로 PD3를 설정하지 않아도 통신됩니다.</li>
<li><strong>FAULT (PD2):</strong> TXD나 RXD가 너무 오래 Low일 때, 과열일 때, 전원이 낮을 때 바뀝니다. 데이터시트 발췌의 극성 설명이 엇갈리므로 정상 상태의 레벨을 보드에서 먼저 확인하세요. 통신 오류 판단은 FDCAN 오류 카운터를 기준으로 합니다.</li>
<li><strong>배선:</strong> J15, D11, 종단, U3 순서로 놓고 CANH와 CANL은 나란히 짧게 배선합니다. RMII와 50 MHz 클록에서 떨어뜨리세요.</li>
<li><strong>두 번째 포트:</strong> 필요하면 FDCAN2를 PB5(91, RX), PB6(92, TX)에 추가할 수 있습니다. PB12, PB13은 RMII와 겹치므로 피하세요.</li></ul>
<h3>FDCAN 설정</h3>
{can_t}
<p>연결할 장치의 속도에 맞춰 바꾸세요. 두 장치의 Nominal, Data 속도가 모두 같아야 하고 샘플 포인트도 비슷해야 합니다. Q=5는 50 MHz 대안(방식 B, P=8)과 같은 PLL2 설정이라 함께 쓸 수 있습니다.</p>
<h3>CAN 시험</h3>
<ol><li>FDCAN 모드를 Internal LoopBack으로 바꿔 혼자 보내고 받습니다. 여기서 실패하면 클록이나 비트 타이밍 설정 문제입니다.</li>
<li>전원을 끄고 CANH–CANL 저항을 잽니다. 양 끝 종단이 모두 있으면 약 60 Ω입니다.</li>
<li>Normal 모드로 바꾸고 CAN FD를 지원하는 USB-CAN 어댑터를 연결합니다. 상대가 없으면 응답(ACK)이 없어 송신 오류가 쌓이는 것이 정상입니다.</li>
<li>ID 0x123 메시지가 어댑터에 1초마다 보이는지, 어댑터에서 보낸 메시지가 시리얼 화면에 나오는지 확인합니다.</li></ol>

<h2>일반 UART, LED, 스위치</h2>
<p>모두 비어 있던 핀에 배정했습니다. RMII, USB 시리얼, CAN FD와 동시에 쓸 수 있습니다.</p>
<figure><div class="scroll">{F7}</div><figcaption>그림 6. UART 헤더, LED, 스위치 회로. LED는 High에서 켜지고, 스위치는 누르면 Low입니다.</figcaption></figure>
{io_t}
<h3>UART 헤더 J18</h3>
<ul><li><strong>3.3 V 신호입니다.</strong> RS-232(±수 V) 장치나 5 V 장치를 직접 연결하지 마세요. RS-232에는 MAX3232 같은 변환 칩이 필요합니다.</li>
<li><strong>TX와 RX는 교차로 연결합니다.</strong> J18의 TX(2번)는 상대의 RX로, RX(3번)는 상대의 TX로 갑니다. GND(4번)도 꼭 연결하세요.</li>
<li><strong>1번 핀은 기본으로 비어 있습니다.</strong> 센서처럼 전원을 받아 쓰는 장치에만 R29(0 Ω)를 실장해 3.3 V를 내보내세요. 상대가 자체 전원을 쓰면 비워 두어야 전원끼리 충돌하지 않습니다.</li>
<li><strong>펌웨어 다운로드에도 쓸 수 있습니다.</strong> PA9, PA10은 STM32 내장 부트로더의 USART1 핀입니다. JP2를 닫고 리셋한 뒤 3.3 V USB-UART 어댑터와 STM32CubeProgrammer로 연결합니다. 사용 전에 ST AN2606에서 칩 버전별 조건을 확인하세요.</li>
<li>R26, R27의 1 kΩ은 한쪽 전원만 켜졌을 때 흐르는 전류를 줄입니다. 1 Mbps를 넘겨 쓰려면 100 Ω으로 낮추고 파형을 확인하세요.</li></ul>
<h3>LED와 스위치</h3>
<ul><li><strong>LED 밝기:</strong> Vf 2 V 기준 약 1.3 mA입니다. 어두우면 470 Ω(약 2.8 mA)으로 바꾸세요. 청색, 백색이나 Vf가 3 V에 가까운 녹색 LED는 3.3 V에서 매우 어두우므로 피합니다.</li>
<li><strong>색 구분:</strong> 이 보드에는 전원 LED D13(녹색)도 있습니다. 실크에 PWR, MCU, ETH, USER를 표시하세요.</li>
<li><strong>스위치:</strong> 10 kΩ과 100 nF가 채터링을 줄이고, 펌웨어가 20 ms 동안 한 번 더 확인합니다.</li>
<li><strong>인터럽트:</strong> 필요하면 PE2, PE3, PE4를 EXTI2, 3, 4로 바꿀 수 있습니다. PHY_nINT(PD15, EXTI15)와 겹치지 않습니다.</li>
<li><strong>리셋 스위치는 SW4입니다.</strong> 사용자 스위치를 SW1–SW3으로 맞추면서 번호를 바꿨습니다.</li></ul>
<h3>스위치 기능 넣기</h3>
<p>함께 제공한 펌웨어의 <code>main.c</code> USER CODE 4에 아래처럼 쓰면 됩니다. 지금은 아무 기능도 배정하지 않았습니다.</p>
<pre>void IO_OnKey(uint8_t n)          /* n = 1, 2, 3: 누를 때 한 번 호출 */
{{
  if (n == 1) IO_Led3(1);         /* SW1: LED3 켜기 */
  if (n == 2) IO_Led3(0);         /* SW2: LED3 끄기 */
}}</pre>

<h2>RS-485 반이중 포트</h2>
<p>UART4(PC10, PC11, PA15)에 ST ST1480ABDR을 연결한 2선식 포트입니다. 한 쌍의 선으로 번갈아 보내고 받습니다. 송신과 수신의 전환은 UART4의 DE 기능이 자동으로 하므로 펌웨어에서 핀을 직접 바꿀 필요가 없습니다.</p>
<figure><div class="scroll">{F8}</div><figcaption>그림 7. RS-485 반이중 포트 회로. D15는 J19 바로 옆에 둡니다.</figcaption></figure>
{rs_t}
<ul><li><strong>한 번에 한 장치만 보냅니다.</strong> 두 장치가 함께 보내면 데이터가 깨집니다. 한쪽이 묻고 다른 쪽이 답하는 방식으로 쓰세요.</li>
<li><strong>종단:</strong> 버스 양 끝의 장치에서만 120 Ω을 연결합니다. 1:1 연결이면 양쪽 모두 JP3을 닫습니다.</li>
<li><strong>자기 송신은 되돌아오지 않습니다.</strong> RE와 DE를 묶어서 송신 중에는 수신이 꺼집니다. 이때 R46이 RX를 High로 유지합니다.</li>
<li><strong>R45는 2.2 kΩ을 그대로 쓰세요.</strong> PA15는 리셋 직후 JTDI 핀이라 내부 풀업이 걸립니다. 저항이 크면 리셋 중에 송신이 켜져 버스를 막을 수 있습니다. 디버거는 JTAG이 아닌 SWD로 연결합니다.</li>
<li><strong>바이어스 저항 R47, R48은 기본으로 넣지 않습니다.</strong> U5는 선이 빠지거나 단락되거나 신호가 없을 때 수신 출력을 High로 유지합니다. 그래도 대기 중에 잘못된 데이터가 들어오면 한 장치에만 실장하세요.</li>
<li><strong>버스 전압 한계:</strong> U5의 버스 핀은 ±14 V까지만 견딥니다. D15는 정전기용이라 계속 걸리는 과전압은 막지 못합니다.</li>
<li><strong>통신이 안 되면 A와 B를 바꿔 보세요.</strong> 제조사마다 A/B 표기가 반대인 경우가 있습니다.</li>
<li><strong>GND를 함께 연결하세요.</strong> 이 포트는 절연되어 있지 않습니다. 두 장치의 접지 전위차가 크거나 장거리 옥외 배선이면 절연형 트랜시버가 필요합니다.</li>
<li><strong>배선:</strong> A와 B를 꼬임쌍선 한 쌍으로 연결하고, PCB에서는 120 Ω 차동쌍으로 나란히 배선합니다.</li></ul>
<h3>CubeMX 설정과 RS-485 시험</h3>
<ol><li>UART4를 Asynchronous로 켜고 <strong>Hardware Flow Control (RS485)</strong>를 선택합니다. DE 극성은 High, Assertion Time과 Deassertion Time은 16(1비트)으로 둡니다. 핀이 PC10, PC11, PA15인지 확인합니다.</li>
<li>보드 2대나 USB-RS485 변환기 1개를 준비합니다. 반이중이라 한 보드의 선을 되돌려 잇는 시험은 할 수 없습니다.</li>
<li>A끼리, B끼리, GND끼리 연결하고 양 끝에 종단을 둡니다.</li>
<li>받는 쪽에서 <code>HAL_UART_Receive(&amp;huart4, buf, 5, 5000)</code>을 먼저 시작하고, 보내는 쪽에서 <code>HAL_UART_Transmit(&amp;huart4, (uint8_t *)"hello", 5, 100)</code>을 부릅니다. 그다음 방향을 바꿔 시험합니다. 속도, 패리티, 정지 비트는 양쪽을 같게 맞춥니다.</li></ol>

<h2>전원 입력: 외부 5 V 또는 USB-C</h2>
<p>보드는 J16에 연결한 외부 5 V 전원이나 전원 전용 USB-C 소켓 J20으로 켭니다. 하나만 연결해도 되고 둘 다 연결해도 됩니다. U6이 자동으로 골라 주므로 스위치나 점퍼를 조작할 필요가 없습니다.</p>
<figure><div class="scroll">{F9}</div><figcaption>그림 8. 전원 입력과 자동 선택 회로.</figcaption></figure>
{pw_t}
<ul><li><strong>J16에는 안정화된 5 V만 연결하세요.</strong> 5.5 V를 넘기면 안 됩니다. U6의 절대 최대 입력은 6 V이고, D12는 순간적인 과전압만 줄입니다. 12 V 어댑터를 잘못 꽂으면 부품이 손상됩니다. 전원공급기를 쓸 때는 5.0 V로 맞춘 뒤 연결하세요.</li>
<li><strong>극성:</strong> J16은 1번이 +, 2번이 GND입니다. 반대로 연결하면 Q1이 전류를 막습니다.</li>
<li><strong>USB 전원:</strong> 5 V 1 A 이상 충전기를 J20에 연결합니다. PC의 USB 포트는 500 mA만 줄 수도 있어 권장하지 않습니다. J20에는 데이터선이 없습니다.</li>
<li><strong>전환 전압:</strong> R31, R32로 약 4.3 V(부품 편차 포함 약 3.9–4.7 V)에 맞췄습니다. 외부 전원이 이 값 근처까지 처지면 두 전원 사이를 오갈 수 있으니 짧고 굵은 전선을 쓰세요.</li>
<li><strong>J14와 J20은 역할이 다릅니다.</strong> J14는 PC 통신용이며 보드에 전원을 주지 않습니다. PC 시험에는 J14를 PC에 연결하고, 전원은 J16이나 J20으로 따로 넣습니다. 두 VBUS를 서로 연결하지 마세요.</li>
<li><strong>PCB:</strong> C50과 C51은 U6의 입력 핀 옆에, C41은 출력 핀 옆에 둡니다. 5 V 경로는 1 A 기준으로 폭 1 mm 이상 또는 구리면으로 배선합니다.</li></ul>
<h3>전원 시험</h3>
<ol><li>J16에만 5.0 V를 넣고 +5V와 3.3 V를 잽니다. 전류 제한은 처음에 0.5 A로 둡니다.</li>
<li>J16을 빼고 J20만 연결해 같은 값을 확인합니다.</li>
<li>둘 다 연결한 뒤 J16을 뺐다 꽂습니다. MCU가 리셋되지 않고 LED1이 계속 점멸해야 합니다. 오실로스코프로 3.3 V가 흔들리는지도 봅니다.</li>
<li>J20만 연결한 상태에서 J16 단자에 전압이 나오지 않는지 확인합니다.</li></ol>

<h2>50 MHz 클록 만들기</h2>
<p>STM32H7의 RMII REF_CLK(PA1)는 <strong>입력</strong>이고, LAN8770도 이 보드에서 REFCLKIN <strong>입력</strong>으로 설정되어 있습니다. 양쪽 모두 클록을 받는 쪽이므로 하나의 공통 클록이 필요합니다. LAN8770에도 50 MHz 출력(REFCLK, 14번 핀)이 있지만 이 EVB에서는 연결되어 있지 않습니다.</p>
{clk}
<p><strong>방식 B 설정 예 (HSE 25 MHz):</strong> PLL2 M=5, N=80, P=8 → 25 ÷ 5 × 80 ÷ 8 = 50 MHz. MCO2 소스는 PLL2P, 분주 1, PC9는 AF0입니다. HSI는 정확도가 부족해 쓸 수 없습니다. 클록 출력은 <code>LAN8770_HwReset()</code>보다 먼저 시작해야 합니다.</p>
<p>발진기에서 PA1과 CLK로 가는 두 가지의 길이를 비슷하게 맞추세요. 배치 기준은 위의 “PCB 배치와 배선”에 있습니다.</p>

<h2>점퍼와 보드 설정</h2>
{straps}
<p>RXD0, RXD1, CRS_DV, RX_ER은 리셋이 풀릴 때 설정값(스트랩)으로 읽힙니다. STM32 쪽 내부 풀업/풀다운을 끄고, 리셋 중에 이 핀들을 출력으로 구동하지 마세요.</p>
<p><strong>J6을 열고 외부 VBAT를 쓸 때:</strong> LAN8770의 VBAT는 <strong>2.5–3.3 V</strong> 전원 입력입니다. 이름이 VBAT라도 12 V 차량 배터리를 직접 연결하면 안 됩니다. ENABLE, INH, WAKE_IN은 모두 VBAT 전원 영역에 속합니다.</p>
<h2>시험 구성</h2>
<figure><div class="scroll">{F3}</div><figcaption>그림 9. 권장 시험 구성. 미디어 컨버터 대신 두 번째 EVB와 MCU 조합을 써도 됩니다. 한쪽은 Master, 다른 쪽은 Slave로 둡니다.</figcaption></figure>
<p>T1 구간은 100 Ω 꼬임쌍선 한 쌍으로 연결하며, Product Brief의 지원 거리는 15 m 이상입니다. 처음에는 1 m 이내로 시험하세요.</p>
<h3>준비물</h3>
<p>100BASE-T1 ↔ 100BASE-TX 미디어 컨버터, 꼬임쌍선, 오실로스코프(대역폭 200 MHz 이상 권장)</p>

<h2>시험 순서</h2>
<ol>
<li><strong>전원 넣기 전.</strong> 3V3–GND 단락이 없는지, J6이 닫혀 있는지, Y1과 R7 중 하나만 실장되었는지 확인합니다.</li>
<li><strong>전원.</strong> J16이나 J20으로 5 V를 넣고 J1-1.10에서 3.3 V를 확인합니다. 소모 전류가 보드의 3V3 공급 능력 안에 있는지도 봅니다.</li>
<li><strong>클록.</strong> PA1과 J1-1.8에서 50 MHz, 3.3 V 진폭을 확인합니다. <strong>여기서 통과하지 못하면 다음 단계로 가지 마세요.</strong></li>
<li><strong>리셋.</strong> 클록이 안정된 뒤 nRST를 Low에서 High로 올립니다. 발진기 기동이 보드의 RC 리셋(약 1 ms)보다 늦을 수 있으므로 펌웨어에서 반드시 한 번 더 리셋합니다.</li>
<li><strong>시리얼.</strong> J14를 PC에 연결하고 터미널(PuTTY, Tera Term 등)을 115200 8N1로 엽니다. 1초마다 상태가 출력되면 이후 단계는 이 화면으로 확인할 수 있습니다.</li>
<li><strong>MDIO.</strong> 주소 0–31을 검색합니다. 예상 주소는 2이고, 레지스터 2 = <code>0x0007</code>, 레지스터 3 = <code>0xC15x</code>가 읽혀야 합니다.</li>
<li><strong>링크.</strong> T1 상대를 연결하고 레지스터 <code>0x11</code>의 bit 0이 1이 되는지 봅니다. LED(D1)는 판단 기준으로 쓰지 마세요. 기판에는 “LINK”로 적혀 있지만 이 핀의 기본 기능은 인터럽트(IRQ_N)입니다.</li>
<li><strong>통신.</strong> PC에서 <code>ping 192.168.0.10</code>을 실행하고, 이후 iperf로 장시간 시험하며 MAC의 CRC 오류 카운터를 확인합니다.</li></ol>

<h2 id="sw">초기화 코드 (STM32 HAL)</h2>
<p>CubeMX가 넣는 LAN8742 드라이버는 자동 협상과 LAN8742 전용 상태 레지스터를 사용하므로 그대로 쓸 수 없습니다. 아래 코드로 바꾸세요. 문법만 검사했고 실보드에서는 시험하지 않은 예시입니다.</p>
<button id="copy" type="button">코드 복사</button><pre id="code">{code}</pre>
<ul><li>호출 순서: <code>LAN8770_HwReset()</code> → <code>MX_ETH_Init()</code> → <code>LAN8770_Find()</code> → <code>LAN8770_Poll()</code>과 <code>LAN8770_Monitor()</code>, <code>CAN_Monitor()</code> 반복. <code>CAN_Start()</code>는 <code>MX_FDCAN1_Init()</code> 다음에 한 번 호출합니다. <code>MX_USART3_UART_Init()</code>은 맨 앞에서 호출합니다.</li>
<li>정상일 때의 출력 형식: <code>[12000] addr=2 id=0007:C15x link=UP crc_err=0 align_err=0</code></li>
<li><code>printf</code>는 전송이 끝날 때까지 기다리므로 인터럽트 안에서는 호출하지 마세요.</li>
<li>H743에서는 DMA 디스크립터와 버퍼를 D2 SRAM(예: SRAM3, 0x30040000)에 두고 MPU로 캐시를 끄세요. DTCM에 두면 Ethernet DMA가 접근하지 못합니다.</li>
<li>이 코드는 스트랩 기본값으로 배선과 링크를 확인하는 최소 구성입니다. AN3576은 레지스터 순서를 직접 만들지 말고 <strong>검증된 드라이버를 기반으로</strong> 하라고 권합니다. 본격 시험에는 LAN8770을 지원하고 OS에 의존하지 않는 C 코드인 Microchip <strong>MEPA API</strong>를 이식하거나, AFE·DSP 초기화 값이 들어 있는 Linux <code>microchip_t1.c</code>를 참고하세요.</li></ul>

<h2>전체 부품표 (BOM)</h2>
<p>KiCad 회로도에서 자동으로 뽑았습니다. 보드 한 대에 실장 {n_fit}개, 미실장 {n_dnp}개이고, PC 간 시험에는 두 대 분량이 필요합니다. 풋프린트는 함께 드린 엑셀 파일에 있습니다. 품번은 예시이므로 재고와 데이터시트를 확인한 뒤 확정하세요.</p>
{bom_all}
<p>별도 준비(2대 시험): EVB-LAN8770-RMII 2개, 100 Ω 꼬임쌍선 1쌍, USB-C 케이블 2개, 5 V 1 A 이상 전원 2개(J16용 어댑터 또는 J20용 USB-C 충전기와 케이블), ST-LINK</p>

<h2>안 될 때</h2>
{faults}

<h2>User Guide에서 주의할 점</h2>
<ul>
<li><strong>클록 설명이 서로 다릅니다.</strong> 3.1.2절은 “25 MHz 크리스털 사용”이라고 적었지만, 그림 A-1 회로도와 부품표에는 크리스털이 없습니다. 1.2절(“50 MHz reference clock from MCU to PHY”)과 스트랩(MODE3:2 = 10)이 회로와 일치하고, Product Brief도 RMII에는 REFCLKIN 50 MHz가 필요하다고 명시하므로 이 문서는 50 MHz 입력을 따랐습니다.</li>
<li><strong>2.2절의 “EVB-LAN7800 RMII”</strong>는 EVB-LAN8770-RMII의 오기로 보입니다. J5, J6 설명은 이 보드의 회로와 일치합니다.</li>
</ul>
<h3>직접 확인이 필요한 항목</h3>
<ul><li>Product Brief에는 전기적 특성과 레지스터 표가 없습니다. 최소 리셋 시간, REFCLKIN 허용 오차와 지터, 입력 레벨, 소모 전류는 LAN8770 정식 데이터시트로 확인하세요. 코드의 20 ms와 50 ms, 발진기 ±50 ppm은 보수적으로 잡은 값입니다.</li>
<li>회로도를 확정하기 전에 CubeMX에서 이 문서의 핀 배정을 그대로 입력해 충돌이 없는지 확인하세요. TCAN337G의 핀 배치, FAULT 극성, 버스 전압 정격(±14 V)과 L1의 권선 배치도 데이터시트로 대조하세요.</li></ul>
<h3>근거 자료</h3>
<ul><li>Microchip DS50002978A, EVB-LAN8770-RMII User’s Guide: 그림 A-1(회로도), 표 B-1(부품표), 그림 C-1/C-2</li>
<li>Microchip DS00002550C, LAN8770 Product Brief: 표 2-2, 2-3 (핀 배치, REFCLKIN, VBAT, INH, IRQ_N, 스트랩)</li><li>Microchip DS00003576E, AN3576: PHY 소프트웨어 선택 (MEPA API, Linux 드라이버)</li><li>Microchip DS00004469, LAN8870/8871/8872 Product Brief: RGMII/SGMII 전용이라 배선에는 적용하지 않음. LAN8870은 100BASE-T1을 지원하므로 시험 상대로는 쓸 수 있음</li>
<li>stm32h7xx-hal 0.16.0의 <code>ethernet-nucleo-h743zi2.rs</code>(RMII 핀 9개), <code>mco.rs</code>(PC9 = MCO2), <code>serial.rs</code>(PD8/PD9 = USART3 AF7)</li>
<li>TI <a href="https://www.ti.com/lit/ds/symlink/tcan337g.pdf">TCAN33x 데이터시트</a>(5 Mbps, 3.0–3.6 V, 버스 핀 ±14 V, FAULT, 분할 종단), <a href="https://www.ti.com/lit/an/slla271/slla271.pdf">SLLA271</a>(초크와 과도 전압), <a href="https://assets.nexperia.com/documents/data-sheet/PESD2CANFD24V-T.pdf">Nexperia PESD2CANFD24V-T</a>(6 pF)와 <a href="https://www.st.com/resource/en/application_note/an4938-getting-started-with-stm32h74xig-and-stm32h75xig-mcu-hardware-development-stmicroelectronics.pdf">ST AN4938</a>(VCAP): 검색 발췌로 확인</li>
<li>KiCad 7 심볼 라이브러리 STM32H743VITx, FT232RL(핀 번호), <a href="https://www.digikey.ca/en/resources/datasheets/ftdi/ft232r">FTDI FT232R 데이터시트</a>(버스 전원 구성, VCCIO, TEST: 검색 발췌로 확인)</li>
<li>Linux 6.8 <code>drivers/net/phy/microchip_t1.c</code>: PHY ID 0x0007C150, 레지스터 0x11 bit 0 = 링크</li></ul>
</main><script>{{const b=document.getElementById('copy');b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(document.getElementById('code').textContent);b.textContent='복사했습니다'}}catch{{b.textContent='코드를 직접 선택해 복사하세요'}}}})}}</script></body></html>'''
open('index.html','w').write(html)
