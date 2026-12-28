"""Readback figures: (1) CH1 tap from J1 S+/S- and board-side V_P, (2) per-channel buffer, (3) MCP3564R ADC A (B identical), (4) shared reference, bias, LDO."""
import sys
from lib import *
import lib

def new(fn, *a, **k):
    i, j = len(svg), len(lab)
    fn(*a, **k)
    for n in range(i, len(svg)): svg[n] = svg[n].replace('class="pt', 'class="pt nw').replace('class="ic"', 'class="ic nw"')
    for n in range(j, len(lab)): lab[n] = lab[n].replace('class="tn"', 'class="tn nw"').replace('class="ti"', 'class="ti nw"')

def nc(pt, side):
    x, y = pt; s = 1 if side == 'R' else -1
    svg.append(f'<path class="w" d="M{x} {y}H{x+s*14}"/><path class="x" d="M{x+s*14-5} {y-5}l10 10M{x+s*14+5} {y-5}l-10 10"/>')

# ===================== Figure A: CH1 =====================
reset()
flag((230, 120), 'NODE_P_CH1', 'l', 'NODE_P (R_CS 뒤, 시트 3)')
W((230, 120), (560, 120))
new(R, 'R505', (330, 120), (330, 190), 'R_MON1', '15kΩ 0.1% · 값 변경·실장', at=(346, 150, 'start'))
new(R, 'R506', (330, 190), (330, 250), 'R_MON2', '10kΩ 0.1% · 값 변경·실장', at=(346, 222, 'start')); gnd((330, 250))
W((330, 190), (300, 190)); new(C, 'C_MON', (300, 190), (300, 250), 'C_MON', '10nF C0G · 신규', at=(284, 222, 'end')); gnd((300, 250))
W((330, 120), (330, 120))
W((300, 190), (260, 190)); flag((260, 190), 'V_P_MON_CH1', 'l', 'V_P_MON_CH1 → STM32 ADC')
two('F401', (560, 120), (620, 120), 'F1', 'MF-NSMF050-2', 'F', at=(590, 78, 'middle'))
W((620, 120), (1180, 120))
T(720, 112, 'FORCE_OUT_CH1', 'tnet')
R('R501', (1040, 120), (1040, 190), 'R_SL+', '1kΩ', at=(1052, 150, 'start'))
W((1040, 190), (1040, 300))
# J1
box('J501', 1180, 90, 50, 520, '4핀', '', 'J1', [(1, 'F+', 'L', 30), (2, 'S+', 'L', 210), (3, 'S−', 'L', 450), (4, 'F−', 'L', 500)])
W((1180, 590), (1150, 590), (1150, 600)); gnd((1150, 600), 'P')
# S+ row
W((1180, 300), (560, 300)); flag((560, 300), 'SNS_P', 'l', 'SNS_P → R_S1 → INA188 IN+ (시트 3-1)')
diode('D501', (1110, 300), (1110, 350), 'D_E1', 'TPD1E10B06', kind='tvs', pa=1, pk=2, at=(1098, 372, 'end')); gnd((1110, 350), 'P')
T(1170, 292, 'SNS_P', 'tnet', 'end')
# S- row
W((1180, 540), (560, 540)); flag((560, 540), 'SNS_N', 'l', 'SNS_N → R_S2 → INA188 IN− (시트 3-1)')
R('R502', (1040, 540), (1040, 600), 'R_SL−', '1kΩ', at=(1028, 572, 'end')); gnd((1040, 600), 'P')
diode('D502', (1110, 540), (1110, 590), 'D_E2', 'TPD1E10B06', kind='tvs', pa=1, pk=2, at=(1098, 622, 'end')); gnd((1110, 590), 'P')
T(1170, 532, 'SNS_N', 'tnet', 'end')
# readback /2 network
W((960, 300), (960, 380)); W((960, 540), (960, 460))
new(R, 'RN_RB-A', (960, 380), (880, 380), 'RN_RB-A', '100kΩ ORNTA 1/4', at=(920, 336, 'middle'))
new(R, 'RN_RB-C', (960, 460), (880, 460), 'RN_RB-C', '100kΩ ORNTA 3/4', at=(920, 488, 'middle'))
W((880, 380), (760, 380)); W((880, 460), (760, 460))
new(C, 'C_RB', (840, 380), (840, 460), 'C_RB', '10nF C0G', at=(856, 414, 'start'))
new(R, 'RN_RB-B', (800, 380), (800, 330), 'RN_RB-B', '100kΩ 2/4', at=(788, 362, 'end')); W((800, 330), (780, 330)); flag((780, 330), 'RB_BIAS', 'l')
new(R, 'RN_RB-D', (800, 460), (800, 520), 'RN_RB-D', '100kΩ 4/4', at=(788, 500, 'end')); W((800, 520), (800, 530), (820, 530)); flag((820, 530), 'RB_BIAS', 'r')
T(870, 372, 'RB_P_CH1', 'tnet', 'end'); T(870, 452, 'RB_N_CH1', 'tnet', 'end')
new(box, 'U_ADCA', 595, 340, 125, 160, 'MCP3564R', '', 'U_ADCA', [('', 'CH0', 'R', 40), ('', 'CH1', 'R', 120)])
W((720, 380), (760, 380)); W((720, 460), (760, 460))
T(650, 478, 'V_LOAD = 2 ×', 'tnet', 'middle'); T(650, 494, '(CH0 − CH1)', 'tnet', 'middle')
T(657, 524, '버퍼 U502·RC는 그림 2', 'tr', 'middle')
cabA = ['<path class="cable" d="M1230 120H1420V280 M1230 300H1390V280H1420 M1230 540H1390V560H1420 M1230 590H1420V560"/>',
        '<rect class="load" x="1405" y="280" width="30" height="280" rx="3"/>',
        '<circle class="term" cx="1420" cy="280" r="4"/><circle class="term" cx="1420" cy="560" r="4"/>']
T(1250, 112, 'F+', 'tr'); T(1250, 292, 'S+', 'tr'); T(1250, 532, 'S−', 'tr'); T(1250, 582, 'F−', 'tr')
T(1395, 425, '부하', 'th', 'end'); T(1395, 442, '(BMS 셀 입력)', 'tr', 'end')
T(1320, 640, '케이블 (PCB 밖)', 'tr', 'middle')
figA = render(1480, 660, '그림 1: 채널 1 리드백 탭', ''.join(cabA),
              regions=[(220, 30, 700, 280, '보드 쪽 출력 전압 V_P (빠른 진단)'), (580, 312, 1000, 560, '정밀 리드백')])

def amp2(ref, unit, x0, yc, dn, val, at=None, sup=True):
    """Dual op-amp unit, + input on top. A: 3 +, 2 -, 1 out; B: 5 +, 6 -, 7 out; supply 8 V+, 4 V- on unit A."""
    lib.dn_of[ref] = dn
    pp, pn, po = (3, 2, 1) if unit == 'A' else (5, 6, 7)
    svg.append(f'<path class="ic" d="M{x0} {yc-50}V{yc+50}L{x0+100} {yc}Z"/>')
    for num, sign, yy in ((pp, '+', yc - 25), (pn, '-', yc + 25)):
        P(ref, num, (x0, yy)); T(x0 + 8, yy + 5, '−' if sign == '-' else '+', 'tps', 'middle'); T(x0 - 4, yy - 4, str(num), 'tpn', 'end')
    P(ref, po, (x0 + 100, yc)); T(x0 + 104, yc - 5, str(po), 'tpn')
    if sup:
        P(ref, 8, (x0 + 40, yc - 30)); P(ref, 4, (x0 + 40, yc + 30)); T(x0 + 45, yc - 33, '8', 'tpn'); T(x0 + 45, yc + 41, '4', 'tpn')
    tx, ty, anc = at or (x0 + 30, yc - 72, 'middle')
    T(tx, ty, dn, 'tn', anc); T(tx, ty + 13, val, 'tv', anc); T(tx, ty + 25, ref, 'tr', anc)


# ===================== Figure 1: per-channel front end =====================
reset()
YP, YN = 170, 370
flag((150, YP), 'SNS_P', 'l', 'SNS_P (J1 S+)'); flag((150, YN), 'SNS_N', 'l', 'SNS_N (J1 S−)')
W((150, YP), (200, YP)); W((150, YN), (200, YN))
R('RN_RB-A', (200, YP), (280, YP), 'RN_RB-A', '100kΩ 1/4', at=(240, YP + 30, 'middle'))
R('RN_RB-C', (200, YN), (280, YN), 'RN_RB-C', '100kΩ 3/4', at=(240, YN + 30, 'middle'))
W((280, YP), (460, YP)); W((280, YN), (460, YN))
R('RN_RB-B', (330, YP), (330, YP - 60), 'RN_RB-B', '100kΩ 2/4', at=(342, YP - 34, 'start')); W((330, YP - 60), (350, YP - 60)); flag((350, YP - 60), 'RB_BIAS', 'r', 'RB_BIAS 1.2 V')
R('RN_RB-D', (330, YN), (330, YN + 60), 'RN_RB-D', '100kΩ 4/4', at=(342, YN + 24, 'start')); W((330, YN + 60), (330, YN + 95), (350, YN + 95)); flag((350, YN + 95), 'RB_BIAS', 'r', 'RB_BIAS 1.2 V')
C('C_RB', (390, YP), (390, YN), 'C_RB', '10nF C0G', at=(402, (YP + YN) / 2 + 4, 'start'))
T(478, YP - 8, 'RB_P_CH1', 'tnet', 'end'); T(478, YN - 8, 'RB_N_CH1', 'tnet', 'end')
# buffers (dual op-amp)
XB = 500
W((460, YP), (XB, YP)); W((460, YN), (XB, YN))
new(amp2, 'U_BUF1', 'A', XB, YP + 25, 'U_BUF1A', 'OPA2333 (½)', at=(XB + 30, YP - 62, 'middle'))
W((XB + 100, YP + 25), (XB + 120, YP + 25)); W((XB + 110, YP + 25), (XB + 110, YP + 85), (XB - 14, YP + 85), (XB - 14, YP + 50), (XB, YP + 50))
rail((XB + 40, YP - 5), '+3V3_ADC', 'u', 'r'); gnd((XB + 40, YP + 55))
new(amp2, 'U_BUF1', 'B', XB, YN + 25, 'U_BUF1B', 'OPA2333 (½)', at=(XB + 30, YN - 62, 'middle'), sup=False)
W((XB + 100, YN + 25), (XB + 120, YN + 25)); W((XB + 110, YN + 25), (XB + 110, YN + 85), (XB - 14, YN + 85), (XB - 14, YN + 50), (XB, YN + 50))
new(R, 'R_AP', (XB + 120, YP + 25), (XB + 190, YP + 25), 'R_AP', '100Ω', at=(XB + 155, YP - 9, 'middle'))
new(R, 'R_AN', (XB + 120, YN + 25), (XB + 190, YN + 25), 'R_AN', '100Ω', at=(XB + 155, YN - 9, 'middle'))

X2 = XB + 190
W((X2, YP + 25), (X2 + 120, YP + 25)); W((X2, YN + 25), (X2 + 120, YN + 25))
new(C, 'C_AD', (X2 + 50, YP + 25), (X2 + 50, YN + 25), 'C_AD', '10nF C0G', at=(X2 + 62, (YP + YN) / 2 + 29, 'start'))
flag((X2 + 120, YP + 25), 'ADC_P_CH1', 'r', 'ADC_P_CH1 → U_ADCA CH0')
flag((X2 + 120, YN + 25), 'ADC_N_CH1', 'r', 'ADC_N_CH1 → U_ADCA CH1')
T(X2 + 140, (YP + YN) / 2 + 10, '채널 n → ADC 입력 쌍', 'tr')
T(X2 + 140, (YP + YN) / 2 + 26, 'CH1–4 → U_ADCA (CH0/1, 2/3, 4/5, 6/7)', 'tr')
T(X2 + 140, (YP + YN) / 2 + 42, 'CH5–8 → U_ADCB (같은 순서)', 'tr')
T(X2 + 140, (YP + YN) / 2 + 58, '쌍은 붙여서 배선, AGND 위로', 'tr')
YD = 560
for i, (r, v, w) in enumerate((('C_OP', '0.1µF', 'U_BUF1 V+'),)):
    x = 560 + i * 150
    new(C, r, (x, YD), (x, YD + 60), r, v, at=(x + 12, YD + 26, 'start')); rail((x, YD), '+3V3_ADC'); gnd((x, YD + 60)); T(x, YD + 100, w, 'tr', 'middle')
fig1 = render(1500, 690, '그림 2: 채널마다 ÷2 네트워크 + 버퍼 (×8)', regions=[(100, 40, 470, 500, '시트 3-1 ÷2 네트워크 (RB_BIAS 1.2 V)'), (480, 40, 1480, 500, '채널마다 버퍼 + RC (× 8)'), (480, 510, 1480, 680, '디커플링 (채널마다)')])

# ===================== Figure 2: ADC A =====================
reset()
AX, AY, AW, AH = 520, 90, 280, 470
chn = ['CH0', 'CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
pins = [(str(5 + i), n, 'L', 40 + i * 40) for i, n in enumerate(chn)] + [('4', 'REFIN+/OUT', 'L', 380), ('3', 'REFIN−', 'L', 430),
        ('14', 'SCK', 'R', 40), ('15', 'SDI', 'R', 80), ('16', 'SDO', 'R', 120), ('13', 'CS', 'R', 170), ('17', 'IRQ/MDAT', 'R', 220), ('18', 'MCLK', 'R', 280),
        ('1', 'AVDD', 'T', 70), ('20', 'DVDD', 'T', 210), ('2', 'AGND', 'B', 70), ('19', 'DGND', 'B', 210)]
new(box, 'U_ADCA', AX, AY, AW, AH, 'MCP3564R-E/ST', '', 'U_ADCA', pins)
T(AX + AW / 2, AY + AH / 2 + 52, '24비트 ΔΣ · TSSOP-20', 'tr', 'middle')
T(AX + AW / 2, AY + AH / 2 + 66, '핀 번호: DS20006391C 표 3-1', 'tr', 'middle')
for k in range(4):
    for j, pn in enumerate('PN'):
        y = AY + 40 + (2 * k + j) * 40
        W((AX, y), (AX - 40, y)); flag((AX - 40, y), f'ADC_{pn}_CH{k+1}', 'l', f'ADC_{pn}_CH{k+1}')
    T(AX - 140, AY + 64 + 2 * k * 40, f'채널 {k+1}', 'tr', 'end')
W((AX, AY + 380), (AX - 40, AY + 380)); flag((AX - 40, AY + 380), 'REF_ADC', 'l', 'REF_ADC 3.0 V')
W((AX, AY + 430), (AX - 20, AY + 430), (AX - 20, AY + 450)); gnd((AX - 20, AY + 450))
T(AX - 30, AY + 425, 'REFIN− → AGND', 'tr', 'end')
XR = AX + AW
for o, nm, txt in ((40, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (80, 'SPI_SDI', 'SPI_SDI ← MCU'), (120, 'SPI_SDO', 'SPI_SDO → MCU'), (170, 'ADC_CSA', 'ADC_CSA ← MCU GPIO')):
    W((XR, AY + o), (XR + 30, AY + o)); flag((XR + 30, AY + o), nm, 'r', txt)
W((XR, AY + 220), (XR + 30, AY + 220)); flag((XR + 30, AY + 220), 'ADC_IRQA', 'r', 'ADC_IRQA → MCU (푸시풀)')
W((XR, AY + 280), (XR + 50, AY + 280))
new(R, 'R_MCLKA', (XR + 50, AY + 280), (XR + 50, AY + 340), 'R_MCLKA', '10kΩ', at=(XR + 62, AY + 316, 'start')); gnd((XR + 50, AY + 340))
T(XR + 20, AY + 395, 'CLK_SEL = 10: 내부 RC 클록', 'tr')
T(XR + 20, AY + 409, '설정 전(기본 00)에는 입력이라', 'tr')
T(XR + 20, AY + 423, 'MCLK가 떠 있지 않게 풀다운', 'tr')
gnd((AX + 70, AY + AH)); gnd((AX + 210, AY + AH))
W((AX + 70, AY), (AX + 70, AY - 30)); rail((AX + 70, AY - 30), '+3V3_ADC')
W((AX + 210, AY), (AX + 210, AY - 30)); rail((AX + 210, AY - 30), '+3V3_ADC')
caps = (('C_AVA', '0.1µF', 'AVDD 1번 핀', '+3V3_ADC'), ('C_AVBA', '1µF', 'AVDD', '+3V3_ADC'), ('C_DVA', '0.1µF', 'DVDD 20번 핀', '+3V3_ADC'),
        ('C_DVBA', '10µF', 'DVDD', '+3V3_ADC'), ('C_RFA', '0.1µF', 'REFIN+ 4번 핀', 'REF_ADC'), ('C_RFBA', '10µF', 'REFIN+', 'REF_ADC'))
for i, (r, v, w, rl) in enumerate(caps):
    x = 1190 + (i % 2) * 150; y = 100 + (i // 2) * 165
    new(C, r, (x, y), (x, y + 60), r, v, at=(x + 12, y + 26, 'start')); rail((x, y), rl); gnd((x, y + 60)); T(x, y + 98, w, 'tr', 'middle')
T(820, 620, 'U_ADCB는 같은 회로: 채널 5–8, ADC_CSB, ADC_IRQB, R_MCLKB, 디커플링 같음', 'tn', 'middle')
fig2 = render(1500, 650, '그림 3: U_ADCA (채널 1–4), U_ADCB 동일', regions=[(60, 30, 1100, 600, 'U_ADCA · 차동 4쌍 (SCAN = 0x0F00)'), (1120, 30, 1480, 600, '디커플링 (ADC마다, 데이터시트 권장)')])

# ===================== Figure 3: shared =====================
reset()
Y2 = 110
new(box, 'U_RREF', 160, Y2 - 25, 120, 120, 'REF5030', '', 'U_RREF', [('2', 'VIN', 'L', 25), ('6', 'VOUT', 'R', 25), ('4', 'GND', 'B', 40), ('5', 'NR', 'B', 95)])
W((160, Y2), (120, Y2)); rail((120, Y2), '+9V_A'); C('C_RI', (120, Y2), (120, Y2 + 60), 'C_RI', '1µF', at=(108, Y2 + 36, 'end')); gnd((120, Y2 + 60))
gnd((200, Y2 + 95)); C('C_RN', (255, Y2 + 95), (255, Y2 + 155), 'C_RN', '1µF', at=(267, Y2 + 130, 'start')); gnd((255, Y2 + 155))
W((280, Y2), (500, Y2)); flag((500, Y2), 'REF_ADC', 'r', 'REF_ADC 3.0 V → U_ADCA/B REFIN+')
new(R, 'R_RR1', (330, Y2), (330, Y2 + 45), 'R_RR1', '1Ω (옵션)', at=(342, Y2 + 18, 'start')); W((330, Y2 + 45), (330, Y2 + 55))
new(C, 'C_RR1', (330, Y2 + 55), (330, Y2 + 110), 'C_RR1', '10µF', at=(342, Y2 + 82, 'start')); gnd((330, Y2 + 110))
new(C, 'C_RR2', (430, Y2), (430, Y2 + 60), 'C_RR2', '0.1µF', at=(442, Y2 + 36, 'start')); gnd((430, Y2 + 60))
BX = 930
W((BX - 15, Y2 - 20), (BX, Y2 - 20)); flag((BX - 15, Y2 - 20), 'REF_ADC', 'l')
new(R, 'R_BS1', (BX, Y2 - 20), (BX, Y2 + 40), 'R_BS1', '15kΩ 0.1%', at=(BX - 12, Y2 + 2, 'end'))
new(R, 'R_BS2', (BX, Y2 + 40), (BX, Y2 + 100), 'R_BS2', '10kΩ 0.1%', at=(BX - 12, Y2 + 70, 'end')); gnd((BX, Y2 + 100))
opamp('U_BIAS', BX + 35, Y2 + 40, 'U_BIAS', 'OPA388', top='-', at=(BX + 85, Y2 - 56, 'middle'))
W((BX, Y2 + 40), (BX + 17, Y2 + 40), (BX + 17, Y2 + 65), (BX + 35, Y2 + 65))
W((BX + 135, Y2 + 40), (BX + 150, Y2 + 40), (BX + 150, Y2 - 15), (BX + 23, Y2 - 15), (BX + 23, Y2 + 15), (BX + 35, Y2 + 15))
rail((BX + 75, Y2 + 10), '+3V3_ADC', 'u', 'r'); gnd((BX + 75, Y2 + 70))
W((BX + 150, Y2 + 40), (BX + 150, Y2 + 120)); new(R, 'R_ISO', (BX + 150, Y2 + 120), (BX + 210, Y2 + 120), 'R_ISO', '100Ω', at=(BX + 180, Y2 + 82, 'middle'))
W((BX + 210, Y2 + 120), (BX + 280, Y2 + 120)); new(C, 'C_BIAS', (BX + 245, Y2 + 120), (BX + 245, Y2 + 175), 'C_BIAS', '1µF', at=(BX + 257, Y2 + 156, 'start')); gnd((BX + 245, Y2 + 175))
flag((BX + 280, Y2 + 120), 'RB_BIAS', 'r', 'RB_BIAS 1.2 V → RN_RB ×8')
# LDO
Y3 = 420
new(box, 'U_LDOA', 220, Y3 - 25, 140, 130, 'TLV76733DGNR', '', 'U_LDOA', [('8', 'IN', 'L', 25), ('5', 'EN', 'L', 75), ('1', 'OUT', 'R', 25), ('2', 'SNS', 'R', 60), ('4', 'GND', 'B', 70)])
W((220, Y3), (140, Y3)); rail((140, Y3), '+5V_A'); W((180, Y3), (180, Y3 + 50), (220, Y3 + 50))
new(C, 'C_LI', (140, Y3), (140, Y3 + 60), 'C_LI', '1µF', at=(128, Y3 + 36, 'end')); gnd((140, Y3 + 60))
gnd((290, Y3 + 105))
W((360, Y3), (560, Y3)); W((360, Y3 + 35), (380, Y3 + 35), (380, Y3))
flag((560, Y3), '+3V3_ADC', 'r', '+3V3_ADC → ADC·버퍼')
new(C, 'C_LO', (420, Y3), (420, Y3 + 60), 'C_LO', '1µF', at=(432, Y3 + 36, 'start')); gnd((420, Y3 + 60))
new(C, 'C_LB', (490, Y3), (490, Y3 + 60), 'C_LB', '10µF', at=(502, Y3 + 36, 'start')); gnd((490, Y3 + 60))
for i, t in enumerate(('ADC_CSA ← MCU GPIO → U_ADCA CS', 'ADC_CSB ← MCU GPIO → U_ADCB CS', 'ADC_IRQA/B → MCU (IRQ_MODE = 01 푸시풀, 풀업 없음)', 'SPI_SCLK·SDI·SDO는 두 ADC 공용', '두 ADC 모두 SPI 주소 01 → CS로만 구분')):
    T(760, 400 + i * 26, t, 'tn' if i < 3 else 'tr')
fig3 = render(1500, 680, '그림 4: 공용 회로', regions=[(60, 30, 700, 320, '공용 외부 기준 3.0 V'), (720, 30, 1480, 320, 'RB_BIAS 1.2 V (8채널 ÷2 네트워크 공용)'),
             (60, 340, 700, 670, '+3V3_ADC (ADC·버퍼 전원)'), (720, 340, 1480, 670, 'CS: MCU GPIO 2개로 직접 (디코더 없음)')])
open('figA.svg', 'w').write(figA)
for n, f in ((2, fig1), (3, fig2), (4, fig3)): open(f'fig{n}.svg', 'w').write(f)
print('ok')
