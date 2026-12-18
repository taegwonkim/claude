"""MCP3465RT per-channel readback: figure 1 = one channel (x8), figure 2 = shared reference, bias, LDO, CS decoder."""
from lib import *
import lib

def new(fn, *a, **k):
    i, j = len(svg), len(lab)
    fn(*a, **k)
    for n in range(i, len(svg)): svg[n] = svg[n].replace('class="pt', 'class="pt nw').replace('class="ic"', 'class="ic nw"')
    for n in range(j, len(lab)): lab[n] = lab[n].replace('class="tn"', 'class="tn nw"').replace('class="ti"', 'class="ti nw"')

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
fig1 = render(1500, 690, '그림 1: 채널마다 ÷2 네트워크 + 버퍼 (×8)', regions=[(100, 40, 470, 500, '시트 3-1 ÷2 네트워크 (RB_BIAS 1.2 V)'), (480, 40, 1480, 500, '채널마다 버퍼 + RC (× 8)'), (480, 510, 1480, 680, '디커플링 (채널마다)')])

# ===================== Figure 2: ADC A =====================
reset()
AX, AY, AW, AH = 520, 90, 280, 470
chn = ['CH0', 'CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
pins = [('', n, 'L', 40 + i * 40) for i, n in enumerate(chn)] + [('', 'REFIN+/OUT', 'L', 380), ('', 'REFIN−', 'L', 430),
        ('', 'SCK', 'R', 40), ('', 'SDI', 'R', 80), ('', 'SDO', 'R', 120), ('', 'CS', 'R', 170), ('', 'IRQ/MDAT', 'R', 220), ('', 'MCLK', 'R', 280),
        ('', 'AVDD', 'T', 70), ('', 'DVDD', 'T', 210), ('', 'AGND', 'B', 70), ('', 'DGND', 'B', 210)]
new(box, 'U_ADCA', AX, AY, AW, AH, 'MCP3564R-E/ST', '', 'U_ADCA', pins)
T(AX + AW / 2, AY + AH / 2 + 52, '24비트 ΔΣ · TSSOP-20', 'tr', 'middle')
T(AX + AW / 2, AY + AH / 2 + 66, '핀 번호는 데이터시트로 확정', 'tr', 'middle')
for k in range(4):
    for j, pn in enumerate('PN'):
        y = AY + 40 + (2 * k + j) * 40
        W((AX, y), (AX - 40, y)); flag((AX - 40, y), f'ADC_{pn}_CH{k+1}', 'l', f'ADC_{pn}_CH{k+1}')
    T(AX - 140, AY + 64 + 2 * k * 40, f'채널 {k+1}', 'tr', 'end')
W((AX, AY + 380), (AX - 40, AY + 380)); flag((AX - 40, AY + 380), 'REF_ADC', 'l', 'REF_ADC 3.0 V')
new(C, 'C_RF', (AX - 60, AY + 380), (AX - 60, AY + 440), 'C_RF', '0.1µF', at=(AX - 72, AY + 416, 'end')) if False else None
W((AX, AY + 430), (AX - 20, AY + 430), (AX - 20, AY + 450)); gnd((AX - 20, AY + 450))
T(AX - 30, AY + 425, 'REFIN− → AGND', 'tr', 'end')
XR = AX + AW
for o, nm, txt in ((40, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (80, 'SPI_SDI', 'SPI_SDI ← MCU'), (120, 'SPI_SDO', 'SPI_SDO → MCU'), (170, 'ADC_CSA', 'ADC_CSA ← MCU GPIO')):
    W((XR, AY + o), (XR + 30, AY + o)); flag((XR + 30, AY + o), nm, 'r', txt)
W((XR, AY + 220), (XR + 90, AY + 220)); flag((XR + 90, AY + 220), 'ADC_IRQA', 'r', 'ADC_IRQA → MCU (데이터 준비)')
new(R, 'R_IRQ', (XR + 50, AY + 220), (XR + 50, AY + 160 + 0), 'R_IRQA', '10kΩ', at=(XR + 62, AY + 196, 'start')) if False else None
new(R, 'R_IRQA', (XR + 50, AY + 220), (XR + 50, AY + 280), 'R_IRQA', '10kΩ', at=(XR + 62, AY + 256, 'start'))
W((XR + 50, AY + 280), (XR + 50, AY + 300)); rail((XR + 50, AY + 300), '+3V3_ADC', 'd', 'r')
W((XR, AY + 280), (XR + 20, AY + 280)); svg.append(f'<path class="x" d="M{XR+15} {AY+275}l10 10M{XR+25} {AY+275}l-10 10"/>')
T(XR + 74, AY + 300, 'MCLK 미연결 (내부 클록)', 'tr')
gnd((AX + 70, AY + AH)); gnd((AX + 210, AY + AH))
W((AX + 70, AY), (AX + 70, AY - 30)); rail((AX + 70, AY - 30), '+3V3_ADC')
W((AX + 210, AY), (AX + 210, AY - 30)); rail((AX + 210, AY - 30), '+3V3_ADC')
YD = 160
for i, (r, v, w) in enumerate((('C_AV', '0.1µF', 'AVDD'), ('C_AVB', '1µF', 'AVDD'), ('C_DV', '0.1µF', 'DVDD'), ('C_RF', '0.1µF', 'REFIN+'))):
    x = 1180 + (i % 2) * 150; y = YD + (i // 2) * 200
    new(C, r, (x, y), (x, y + 60), r, v, at=(x + 12, y + 26, 'start')); rail((x, y), '+3V3_ADC' if r != 'C_RF' else 'REF_ADC'); gnd((x, y + 60)); T(x, y + 100, w, 'tr', 'middle')
T(820, 620, 'U_ADCB는 같은 회로: 채널 5–8, ADC_CSB, ADC_IRQB, R_IRQB', 'tn', 'middle')
fig2 = render(1500, 650, '그림 2: U_ADCA (채널 1–4), U_ADCB 동일', regions=[(60, 30, 1100, 600, 'U_ADCA · 차동 4쌍'), (1120, 30, 1480, 600, '디커플링 (ADC마다, 핀 옆)')])

# ===================== Figure 3: shared =====================
reset()
Y2 = 110
new(box, 'U_RREF', 160, Y2 - 25, 120, 120, 'REF5030', '', 'U_RREF', [('2', 'VIN', 'L', 25), ('6', 'VOUT', 'R', 25), ('4', 'GND', 'B', 40), ('5', 'NR', 'B', 95)])
W((160, Y2), (120, Y2)); rail((120, Y2), '+9V_A'); C('C_RI', (120, Y2), (120, Y2 + 60), 'C_RI', '1µF', at=(108, Y2 + 36, 'end')); gnd((120, Y2 + 60))
gnd((200, Y2 + 95)); C('C_RN', (255, Y2 + 95), (255, Y2 + 155), 'C_RN', '1µF', at=(267, Y2 + 130, 'start')); gnd((255, Y2 + 155))
W((280, Y2), (500, Y2)); flag((500, Y2), 'REF_ADC', 'r', 'REF_ADC 3.0 V → U_ADCA/B REFIN+')
new(C, 'C_RR1', (330, Y2), (330, Y2 + 60), 'C_RR1', '10µF', at=(342, Y2 + 36, 'start')); gnd((330, Y2 + 60))
new(C, 'C_RR2', (410, Y2), (410, Y2 + 60), 'C_RR2', '0.1µF', at=(422, Y2 + 36, 'start')); gnd((410, Y2 + 60))
BX = 930
W((BX - 15, Y2 - 20), (BX, Y2 - 20)); flag((BX - 15, Y2 - 20), 'REF_ADC', 'l')
new(R, 'R_BS1', (BX, Y2 - 20), (BX, Y2 + 40), 'R_BS1', '15kΩ 0.1%', at=(BX - 12, Y2 + 2, 'end'))
new(R, 'R_BS2', (BX, Y2 + 40), (BX, Y2 + 100), 'R_BS2', '10kΩ 0.1%', at=(BX - 12, Y2 + 70, 'end')); gnd((BX, Y2 + 100))
opamp('U_BIAS', BX + 35, Y2 + 40, 'U_BIAS', 'OPA388', top='-', at=(BX + 85, Y2 - 56, 'middle'))
W((BX, Y2 + 40), (BX + 17, Y2 + 40), (BX + 17, Y2 + 65), (BX + 35, Y2 + 65))
W((BX + 135, Y2 + 40), (BX + 150, Y2 + 40), (BX + 150, Y2 - 15), (BX + 23, Y2 - 15), (BX + 23, Y2 + 15), (BX + 35, Y2 + 15))
rail((BX + 75, Y2 + 10), '+3V3_ADC', 'u', 'r'); gnd((BX + 75, Y2 + 70))
W((BX + 150, Y2 + 40), (BX + 150, Y2 + 120), (BX + 230, Y2 + 120)); new(C, 'C_BIAS', (BX + 190, Y2 + 120), (BX + 190, Y2 + 175), 'C_BIAS', '1µF', at=(BX + 202, Y2 + 156, 'start')); gnd((BX + 190, Y2 + 175))
flag((BX + 230, Y2 + 120), 'RB_BIAS', 'r', 'RB_BIAS 1.2 V → RN_RB ×8')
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
for i, t in enumerate(('ADC_CSA ← MCU GPIO → U_ADCA CS', 'ADC_CSB ← MCU GPIO → U_ADCB CS', 'ADC_IRQA/B → MCU (데이터 준비, 10 kΩ 풀업)', 'SPI_SCLK·SDI·SDO는 두 ADC 공용', 'MCP3465RT안의 74LVC138 디코더는 필요 없음')):
    T(760, 400 + i * 26, t, 'tn' if i < 3 else 'tr')
fig3 = render(1500, 680, '그림 3: 공용 회로', regions=[(60, 30, 700, 320, '공용 외부 기준 3.0 V'), (720, 30, 1480, 320, 'RB_BIAS 1.2 V (8채널 ÷2 네트워크 공용)'),
             (60, 340, 700, 670, '+3V3_ADC (ADC·버퍼 전원)'), (720, 340, 1480, 670, 'CS: MCU GPIO 2개로 직접 (디코더 없음)')])
for n, f in ((1, fig1), (2, fig2), (3, fig3)): open(f'fig{n}.svg', 'w').write(f)
print('ok')
