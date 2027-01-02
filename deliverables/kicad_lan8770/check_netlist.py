"""KiCad 넷리스트를 손으로 적은 연결표와 비교한다: python3 check_netlist.py LAN8770_H743_Board.net
연결표는 생성기와 따로 적었다. 넷 하나에 붙은 핀 집합이 정확히 같아야 통과한다."""
import re,sys,os
t=open(sys.argv[1]).read()
def blocks(t,key):
    i=0
    while (i:=t.find('('+key,i))>=0:
        d=0;q=False
        for j in range(i,len(t)):
            c=t[j]
            if c=='"' and t[j-1]!='\\': q=not q
            if not q:
                d+=(c=='(')-(c==')')
                if d==0: break
        yield t[i:j+1]; i=j
got={}; 
for b in blocks(t,'net '):
    got[re.search(r'\(name "([^"]*)"',b)[1].split('/')[-1]]={f'{a}.{p}' for a,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"',b)}
fps=dict(re.findall(r'\(comp \(ref "([^"]+)"\).*?\(footprint "([^"]+)"\)',t,re.S)); refs=set(re.findall(r'\(comp \(ref "([^"]+)"',t))
E='''GND D17.2 D18.3 C52.2 C53.2 U1.10 U1.26 U1.49 U1.74 U1.99 U1.19 SW4.1 C40.2 R18.2 X1.2 X1.4 C10.2 C11.2 C33.2 C34.2 J17.3 J17.5 J17.9 C20.2 C21.2 C22.2 C23.2 C24.2 C38.2 C31.2 C32.2 C35.2 C36.2 C37.2 Y1.2 C3.2 J10.6 J10.9 C1.2 C2.2 R11.2 J14.A1 J14.A12 J14.B1 J14.B12 J14.S1 D10.2 R14.2 R15.2 C4.2 C5.2 C6.2 U2.7 U2.18 U2.21 U2.25 U2.26 R16.2 U3.2 C9.2 C7.2 C8.2 D11.3 J15.3 J16.2 D12.2 Q1.1 C50.2 R32.2 J20.A12 J20.B12 J20.S1 R33.2 R34.2 D16.2 C51.2 U6.1 C41.2 C42.2 U4.1 C43.2 C44.2 D13.1 J18.4 C48.2 C49.2 D15.3 LED1.1 LED2.1 LED3.1 SW1.1 SW2.1 SW3.1 C45.2 C46.2 C47.2 U5.5 R45.2 R48.2 J19.3
+3V3 D17.5 U1.6 U1.11 U1.27 U1.50 U1.75 U1.100 JP2.1 J17.1 C20.1 C21.1 C22.1 C23.1 C24.1 C38.1 C31.1 C32.1 FB3.1 FB1.1 J10.10 C1.1 C2.1 FB4.1 R40.1 R41.1 U4.2 C43.1 C44.1 R19.1 U5.8 C48.1 C49.1 R29.1 R28.2 R23.1 R24.1 R25.1 R46.1 R47.1
+5V U6.2 U6.7 C41.1 C42.1 U4.3
* J16.1 F1.1
* F1.2 Q1.3
EXT_5V Q1.2 D12.1 C50.1 R31.1 U6.3 U6.5
PR1 R31.2 R32.1 U6.4
PWR_VBUS J20.A9 J20.B9 F2.1
PWR_USB_5V F2.2 D16.1 C51.1 U6.6
PWR_CC1 J20.A5 R33.1
PWR_CC2 J20.B5 R34.1
* R19.2 D13.2
VDDA U1.21 U1.20 FB3.2 C35.1 C36.1 C37.1
NRST U1.14 SW4.2 C40.1 J17.10 D17.6
BOOT0 U1.94 JP2.2 R18.1
OSC_IN U1.12 X1.1 C10.1
OSC_OUT U1.13 X1.3 C11.1
VCAP1 U1.48 C33.1
VCAP2 U1.73 C34.1
SWDIO U1.72 R35.1
SWDIO_C R35.2 J17.2 D17.1
SWCLK U1.76 R36.1
SWCLK_C R36.2 J17.4 D17.3
SWO U1.89 R37.1
SWO_C R37.2 J17.6 D17.4
RMII_TX_EN U1.47 R1.1
RMII_TXD0 U1.51 R2.1
RMII_TXD1 U1.52 R3.1
TX_EN_R R1.2 J10.1
TXD0_R R2.2 J10.2
TXD1_R R3.2 J10.3
RMII_RXD0 U1.32 J11.4
RMII_RXD1 U1.33 J11.3
RMII_CRS_DV U1.31 J11.6
MDC U1.16 J11.7
MDIO U1.24 J11.8
PHY_nINT U1.62 J11.9
MCU_PHY_nRST U1.61 R6.1
PHY_nRST R6.2 J11.10
* FB1.2 Y1.4 Y1.1 C3.1
CLK50 Y1.3 R4.1 R5.1 R7.2
REF_CLK R4.2 U1.23
PHY_CLK R5.2 J10.8
MCO2 U1.66 R7.1
MCU_PHY_EN U1.85 R8.1
ENABLE R8.2 J11.11
MCU_WAKE_IN U1.86 R9.1
WAKE_IN R9.2 J11.1
MCU_INH U1.87 R10.1
INH R10.2 J11.2 R11.1
USB_VBUS J14.A4 J14.A9 J14.B4 J14.B9 D10.5 FB2.1
USB_5V_F FB2.2 U2.20 C4.1 C5.1
USB_DM_C J14.A7 J14.B7 D10.1
USB_DP_C J14.A6 J14.B6 D10.3
USB_DM D10.6 U2.16
USB_DP D10.4 U2.15
CC1 J14.A5 R14.1
CC2 J14.B5 R15.1
FT_3V3 U2.17 U2.4 C6.1
* U2.1 R13.1
MCU_RX R13.2 U1.56
* U2.5 R12.1
MCU_TX R12.2 U1.55
CAN_TX U1.82 R38.1
CAN_TXD R38.2 U3.1 R41.2
CAN_RXD U3.4 R39.2
CAN_RX R39.1 U1.81
CAN_FAULT U1.83 U3.5 R40.2
CAN_SILENT U1.84 U3.8 R16.1
CAN_3V3 FB4.2 U3.3 C7.1 C9.1
CANH_T U3.7 D18.1 R43.1 L1.1
CANL_T U3.6 D18.2 R44.1 L1.4
CANH R43.2 L1.2 D11.1 C52.1 JP1.2 J15.1
CANL R44.2 L1.3 D11.2 C53.1 JP4.1 J15.2
* JP1.1 R17.1
* R17.2 R42.1 C8.1
* R42.2 JP4.2
UART1_TX U1.68 R26.1
UART1_TXD R26.2 J18.2
UART1_RX U1.69 R27.1 R28.1
UART1_RXD R27.2 J18.3
* R29.2 J18.1
LED1_MCU U1.39 R20.1
LED2_ETH U1.41 R21.1
LED3_SPARE U1.43 R22.1
* R20.2 LED1.2
* R21.2 LED2.2
* R22.2 LED3.2
SW1_IN U1.1 R23.2 SW1.2 C45.1
SW2_IN U1.2 R24.2 SW2.2 C46.1
SW3_IN U1.3 R25.2 SW3.2 C47.1
RS485_TX U1.78 U5.4
RS485_RX U1.79 U5.1 R46.2
RS485_DE U1.77 U5.2 U5.3 R45.1
RS485_A U5.6 R47.2 R30.2 D15.1 J19.1
RS485_B U5.7 R48.1 JP3.2 D15.2 J19.2
* JP3.1 R30.1'''
bad=0; n=0; used=set()
for l in E.split('\n'):
    name,*p=l.split(); p=set(p); n+=len(p)
    hit=[k for k,v in got.items() if v&p]
    if len(hit)!=1 or got[hit[0]]!=p or (name!='*' and hit[0]!=name): bad+=1; print('불일치',name,hit,'없음',p-set().union(*(got[h] for h in hit)),'초과',set().union(*(got[h] for h in hit))-p)
    used|=set(hit)
for k,v in got.items():
    if k not in used and len(v)>1: bad+=1; print('연결표에 없는 넷',k,v)
F='/usr/share/kicad/footprints/'
if os.path.isdir(F):
    for r in sorted(refs):
        lib,_,fp=fps.get(r,'').partition(':'); path=f'{F}{lib}.pretty/{fp}.kicad_mod'
        if not os.path.exists(path): bad+=1; print('풋프린트 없음',r,fps.get(r)); continue
        pads=set(re.findall(r'\(pad "?([^" ]+)"? ',open(path).read())); pins={x.split('.')[1] for v in got.values() for x in v if x.startswith(r+'.')}
        if pins-pads: bad+=1; print('패드 번호 불일치',r,pins-pads)
print(f'부품 {len(refs)}개, 넷 {len(E.splitlines())}개, 핀 연결 {n}개 비교, 문제 {bad}건'); sys.exit(bool(bad))
