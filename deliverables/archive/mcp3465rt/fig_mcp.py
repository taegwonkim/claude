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

# ===================== Figure 1: one channel =====================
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
# ADC
AX, AY, AW, AH = 900, 120, 240, 360
yc0, yc1 = YP + 25, YN + 25
pins = [('', 'CH0', 'L', yc0 - AY), ('', 'CH1', 'L', yc1 - AY), ('', 'REFIN+', 'L', 320),
        ('', 'SCK', 'R', 50), ('', 'SDI', 'R', 80), ('', 'SDO', 'R', 110), ('', 'CS', 'R', 150), ('', 'IRQ', 'R', 190),
        ('', 'AVDD', 'T', 60), ('', 'DVDD', 'T', 180), ('', 'AGND', 'B', 60), ('', 'DGND', 'B', 180)]
new(box, 'U_ADC1', AX, AY, AW, AH, 'MCP3465RT-E/SFX', '', 'U_ADC1', pins)
T(AX + AW / 2, AY + AH / 2 + 52, '16비트 ΔΣ · UQFN-12 2×2', 'tr', 'middle')
T(AX + AW / 2, AY + AH / 2 + 66, '핀 이름·번호는 데이터시트로 확정', 'tr', 'middle')
W((XB + 190, yc0), (AX, yc0)); W((XB + 190, yc1), (AX, yc1))
new(C, 'C_AD', (840, yc0), (840, yc1), 'C_AD', '10nF C0G', at=(852, (yc0 + yc1) / 2 + 4, 'start'))
W((AX, AY + 320), (860, AY + 320)); flag((860, AY + 320), 'REF_ADC', 'l', 'REF_ADC 3.0 V')
new(C, 'C_RF', (880, AY + 320), (880, AY + 380), 'C_RF', '0.1µF', at=(868, AY + 356, 'end')); gnd((880, AY + 380))
XR = AX + AW
for o, nm, txt in ((50, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (80, 'SPI_SDI', 'SPI_SDI ← MCU'), (110, 'SPI_SDO', 'SPI_SDO → MCU'), (150, 'ADC_CS1', 'ADC_CS1 ← U_CSD Y0')):
    W((XR, AY + o), (XR + 30, AY + o)); flag((XR + 30, AY + o), nm, 'r', txt)
W((XR, AY + 190), (XR + 20, AY + 190)); svg.append(f'<path class="x" d="M{XR+15} {AY+185}l10 10M{XR+25} {AY+185}l-10 10"/>')
T(XR + 34, AY + 194, '미사용 (상태는 SPI로 확인)', 'tr')
gnd((AX + 60, AY + AH)); gnd((AX + 180, AY + AH))
W((AX + 60, AY), (AX + 60, AY - 30)); rail((AX + 60, AY - 30), '+3V3_ADC')
W((AX + 180, AY), (AX + 180, AY - 30)); rail((AX + 180, AY - 30), '+3V3_ADC')
YD = 560
for i, (r, v, w) in enumerate((('C_AV', '0.1µF', 'ADC AVDD'), ('C_AVB', '1µF', 'ADC AVDD'), ('C_DV', '0.1µF', 'ADC DVDD'), ('C_OP', '0.1µF', 'U_BUF1 V+'))):
    x = 560 + i * 150
    new(C, r, (x, YD), (x, YD + 60), r, v, at=(x + 12, YD + 26, 'start')); rail((x, YD), '+3V3_ADC'); gnd((x, YD + 60)); T(x, YD + 100, w, 'tr', 'middle')
fig1 = render(1500, 690, '그림 1: 방식 1 (기본) — 차동 측정 CH0−CH1 = S+ − S−', regions=[(100, 40, 470, 500, '시트 3-1 ÷2 네트워크 (RB_BIAS 1.2 V로 변경)'), (480, 40, 1480, 500, '채널마다 버퍼 + ADC (× 8)'), (480, 510, 1480, 680, '디커플링 (채널마다, 핀 옆)')])
fig1 = fig1.replace('viewBox="0 0 1500 690"', 'viewBox="0 0 1500 690"', 1)

# ===================== Figure 2: shared =====================
reset()
Y2 = 110
new(box, 'U_RREF', 160, Y2 - 25, 120, 120, 'REF5030', '', 'U_RREF', [('2', 'VIN', 'L', 25), ('6', 'VOUT', 'R', 25), ('4', 'GND', 'B', 40), ('5', 'NR', 'B', 95)])
W((160, Y2), (120, Y2)); rail((120, Y2), '+9V_A'); C('C_RI', (120, Y2), (120, Y2 + 60), 'C_RI', '1µF', at=(108, Y2 + 36, 'end')); gnd((120, Y2 + 60))
gnd((200, Y2 + 95)); C('C_RN', (255, Y2 + 95), (255, Y2 + 155), 'C_RN', '1µF', at=(267, Y2 + 130, 'start')); gnd((255, Y2 + 155))
W((280, Y2), (500, Y2)); flag((500, Y2), 'REF_ADC', 'r', 'REF_ADC 3.0 V → U_ADC1–8 REFIN+')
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
# CS decoder 74LVC138
DX, DY = 930, 380
pl = [('1', 'A', 'L', 30), ('2', 'B', 'L', 60), ('3', 'C', 'L', 90), ('6', 'G1', 'L', 140), ('4', 'G2A', 'L', 170), ('5', 'G2B', 'L', 200)]
pr = [(str(15 - i) if i < 7 else '7', f'Y{i}', 'R', 30 + i * 25) for i in range(8)]
new(box, 'U_CSD', DX, DY, 150, 230, 'SN74LVC138APWR', '', 'U_CSD', pl + pr + [('16', 'VCC', 'T', 75), ('8', 'GND', 'B', 75)])
for o, nm in ((30, 'ADC_CSA0'), (60, 'ADC_CSA1'), (90, 'ADC_CSA2'), (170, 'ADC_CS_EN')):
    W((DX - 40, DY + o), (DX, DY + o)); flag((DX - 40, DY + o), nm, 'l', nm + ' ← MCU')
W((DX, DY + 140), (DX - 20, DY + 140), (DX - 20, DY + 125)); rail((DX - 20, DY + 125), '+3V3_D', 'u', 'l')
W((DX, DY + 200), (DX - 20, DY + 200), (DX - 20, DY + 212)); gnd((DX - 20, DY + 212))
for i in range(8):
    y = DY + 30 + i * 25; W((DX + 150, y), (DX + 180, y)); flag((DX + 180, y), f'ADC_CS{i+1}', 'r', f'ADC_CS{i+1} → U_ADC{i+1}')
W((DX + 75, DY), (DX + 75, DY - 20)); rail((DX + 75, DY - 20), '+3V3_D')
gnd((DX + 75, DY + 230))
new(C, 'C_CSD', (DX + 140, DY - 40), (DX + 140, DY - 0), 'C_CSD', '0.1µF', at=(DX + 152, DY - 18, 'start')) if False else None
fig2 = render(1500, 680, '그림 2: 8개 ADC 공용 회로', regions=[(60, 30, 700, 320, '공용 외부 기준 3.0 V (내부 2.4 V 기준 대신)'), (720, 30, 1480, 320, 'RB_BIAS 1.2 V (8채널 ÷2 네트워크 공용)'),
             (60, 340, 700, 670, '+3V3_ADC (ADC·버퍼 전원)'), (720, 340, 1480, 670, 'CS 디코더: MCU 핀 4개로 ADC 8개 선택')])
open('fig1.svg', 'w').write(fig1); open('fig2.svg', 'w').write(fig2)
# ===================== Figure 3: single-ended V + I =====================
reset()
YP, YN = 170, 370
flag((150, YP), 'SNS_P', 'l', 'SNS_P (J1 S+)')
W((150, YP), (200, YP))
R('RN_RB-A', (200, YP), (280, YP), 'RN_RB-A', '100kΩ 1/4', at=(240, YP + 30, 'middle'))
W((280, YP), (460, YP))
R('RN_RB-B', (330, YP), (330, YP + 70), 'RN_RB-B', '100kΩ 2/4', at=(342, YP + 30, 'start')); gnd((330, YP + 70))
C('C_RB', (412, YP), (412, YP + 70), 'C_RB', '10nF C0G', at=(422, YP + 30, 'start')); gnd((412, YP + 70))
T(470, YP - 8, 'VS_CH1 = S+/2', 'tnet', 'end')
flag((150, YN - 60), 'SNS_N', 'l', 'SNS_N (J1 S−)'); W((150, YN - 60), (180, YN - 60))
svg.append('<path class="x" d="M175 %d l10 10M185 %d l-10 10"/>' % (YN - 65, YN - 65))
T(196, YN - 56, 'ADC에 미연결 · RN_RB-C/D 미실장', 'tr')
flag((300, YN), 'I_MON_CH1', 'l', 'I_MON_CH1 (INA181 ×20, 10 V/A)')
W((300, YN), (500, YN))
T(478, YN - 8, '0–2.5 V = 0–250 mA', 'tnet', 'end')
T(160, YN + 40, '시트 2의 R_IM 1 kΩ · D_IM 클램프 · C_IM 10 nF 뒤에서 분기', 'tr')
T(160, YN + 54, 'MCU 내부 ADC 경로는 그대로 둠', 'tr')
XB = 500
new(amp2, 'U_BUF1', 'A', XB, YP + 25, 'U_BUF1A', 'OPA2333 (½)', at=(XB + 30, YP - 62, 'middle'))
W((XB + 100, YP + 25), (XB + 120, YP + 25)); W((XB + 110, YP + 25), (XB + 110, YP + 85), (XB - 14, YP + 85), (XB - 14, YP + 50), (XB, YP + 50))
rail((XB + 40, YP - 5), '+3V3_ADC', 'u', 'r'); gnd((XB + 40, YP + 55))
new(amp2, 'U_BUF1', 'B', XB, YN + 25, 'U_BUF1B', 'OPA2333 (½)', at=(XB + 30, YN - 62, 'middle'), sup=False)
W((XB + 100, YN + 25), (XB + 120, YN + 25)); W((XB + 110, YN + 25), (XB + 110, YN + 85), (XB - 14, YN + 85), (XB - 14, YN + 50), (XB, YN + 50))
W((XB - 20, YN), (XB - 20, YN + 25), (XB, YN + 25))
new(R, 'R_AP', (XB + 120, YP + 25), (XB + 190, YP + 25), 'R_AP', '100Ω', at=(XB + 155, YP - 9, 'middle'))
new(R, 'R_AN', (XB + 120, YN + 25), (XB + 190, YN + 25), 'R_AN', '100Ω', at=(XB + 155, YN - 9, 'middle'))
AX, AY, AW, AH = 900, 120, 240, 360
yc0, yc1 = YP + 25, YN + 25
pins = [('', 'CH0', 'L', yc0 - AY), ('', 'CH1', 'L', yc1 - AY), ('', 'REFIN+', 'L', 320),
        ('', 'AGND', 'B', 60), ('', 'DGND', 'B', 180), ('', 'AVDD', 'T', 60), ('', 'DVDD', 'T', 180)]
new(box, 'U_ADC1', AX, AY, AW, AH, 'MCP3465RT-E/SFX', '', 'U_ADC1', pins)
T(AX + AW / 2, AY + 238, 'MUX 교대 (SCAN):', 'tr', 'middle')
T(AX + AW / 2, AY + 252, 'CH0−AGND → 전압', 'tr', 'middle')
T(AX + AW / 2, AY + 266, 'CH1−AGND → 전류', 'tr', 'middle')
T(AX + AW / 2, AY + 290, 'SPI·CS·디커플링은 그림 1과 같음', 'tr', 'middle')
W((XB + 190, yc0), (AX, yc0)); W((XB + 190, yc1), (AX, yc1))
new(C, 'C_AD', (740, yc0), (740, yc0 + 60), 'C_AD', '10nF C0G', at=(728, yc0 + 36, 'end')); gnd((740, yc0 + 60))
new(C, 'C_AD2', (740, yc1), (740, yc1 + 60), 'C_AD2', '10nF C0G', at=(728, yc1 + 36, 'end')); gnd((740, yc1 + 60))
W((AX, AY + 320), (870, AY + 320)); flag((870, AY + 320), 'REF_ADC', 'l', 'REF_ADC 3.0 V')
gnd((AX + 60, AY + AH)); gnd((AX + 180, AY + AH))
W((AX + 60, AY), (AX + 60, AY - 30)); rail((AX + 60, AY - 30), '+3V3_ADC')
W((AX + 180, AY), (AX + 180, AY - 30)); rail((AX + 180, AY - 30), '+3V3_ADC')
fig3 = render(1500, 520, '그림 3: 방식 2 (검토안) — 단일종단 CH0 = 전압, CH1 = 전류', regions=[(100, 40, 470, 500, '전압: S+ ÷2 → AGND 기준 (S− 안 읽음)'), (480, 40, 1480, 500, '채널마다 버퍼 + ADC (× 8)')])
open('fig3.svg', 'w').write(fig3)

print('ok')
