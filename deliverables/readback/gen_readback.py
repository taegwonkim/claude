"""Readback figures: (A) CH1 tap from J1 S+/S- and board-side V_P, (B) AD4115 8-channel readback ADC."""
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
# readback tap (new)
W((960, 300), (960, 380)); W((960, 540), (960, 460))
new(R, 'R_RB1', (960, 380), (880, 380), 'R_RB1', '1kΩ 0.1% 25ppm · 신규', at=(920, 330, 'middle'))
new(R, 'R_RB2', (960, 460), (880, 460), 'R_RB2', '1kΩ 0.1% 25ppm · 신규', at=(920, 488, 'middle'))
W((880, 380), (760, 380)); W((880, 460), (760, 460))
new(C, 'C_RB', (820, 380), (820, 460), 'C_RB', '10nF C0G · 신규', at=(836, 414, 'start'))
T(870, 372, 'RB_P_CH1', 'tnet', 'end'); T(870, 452, 'RB_N_CH1', 'tnet', 'end')
new(box, 'U_ADC', 600, 340, 160, 160, 'AD4115 (8채널 공용)', '', 'U_ADC', [('', 'VIN0', 'R', 40), ('', 'VIN1', 'R', 120)])
T(680, 478, 'V_LOAD = VIN0 − VIN1', 'tnet', 'middle')
T(680, 524, '전원·SPI 연결은 그림 2', 'tr', 'middle')
cabA = ['<path class="cable" d="M1230 120H1420V280 M1230 300H1390V280H1420 M1230 540H1390V560H1420 M1230 590H1420V560"/>',
        '<rect class="load" x="1405" y="280" width="30" height="280" rx="3"/>',
        '<circle class="term" cx="1420" cy="280" r="4"/><circle class="term" cx="1420" cy="560" r="4"/>']
T(1250, 112, 'F+', 'tr'); T(1250, 292, 'S+', 'tr'); T(1250, 532, 'S−', 'tr'); T(1250, 582, 'F−', 'tr')
T(1395, 425, '부하', 'th', 'end'); T(1395, 442, '(BMS 셀 입력)', 'tr', 'end')
T(1320, 640, '케이블 (PCB 밖)', 'tr', 'middle')
figA = render(1480, 660, '그림 1: 채널 1 리드백 탭', ''.join(cabA),
              regions=[(220, 30, 700, 280, '보드 쪽 출력 전압 V_P (빠른 진단)'), (580, 312, 1000, 560, '부하 전압 독립 측정 (정밀 리드백)')])

# ===================== Figure B: AD4115 =====================
reset()
left = [('VIN0', 40, 'RB_P_CH1'), ('VIN1', 70, 'RB_N_CH1'), ('VIN2', 110, 'RB_P_CH2'), ('VIN3', 140, 'RB_N_CH2'),
        ('VIN14', 210, 'RB_P_CH8'), ('VIN15', 240, 'RB_N_CH8')]
pl = [('', n, 'L', o) for n, o, _ in left] + [('', 'VINCOM', 'L', 290), ('', 'REF+', 'L', 340), ('', 'REF−', 'L', 370), ('', 'AVSS', 'L', 410)]
pr = [('', 'SCLK', 'R', 40), ('', 'DIN', 'R', 70), ('', 'DOUT/RDY', 'R', 100), ('', 'CS', 'R', 130), ('', 'SYNC', 'R', 190),
      ('', 'ERROR', 'R', 250), ('', 'XTAL1', 'R', 320), ('', 'XTAL2/CLKIO', 'R', 350), ('', 'DGND', 'R', 410)]
pt_ = [('', 'AVDD', 'T', 60), ('', 'IOVDD', 'T', 260)]
pb = [('', 'REFOUT', 'B', 60), ('', 'REGCAPA', 'B', 160), ('', 'REGCAPD', 'B', 260)]
X0, Y0, BW, BH = 600, 170, 320, 440
new(box, 'U_ADC', X0, Y0, BW, BH, 'AD4115BCPZ · LFCSP-40', '', 'U_ADC', pl + pr + pt_ + pb)
T(X0 + BW / 2, Y0 + BH / 2 + 52, '24비트 ΔΣ, ±10 V 입력 (내부 분압 1 MΩ)', 'tr', 'middle')
T(X0 + BW / 2, Y0 + BH / 2 + 66, '8 차동 쌍: VIN0/1 … VIN14/15', 'tr', 'middle')
for n, o, net in left:
    y = Y0 + o; W((560, y), (X0, y)); flag((560, y), net, 'l')
T(500, Y0 + 182, '⋮  CH3–CH7 → VIN4–VIN13', 'tr', 'end')
W((X0, Y0 + 290), (560, Y0 + 290), (560, Y0 + 305)); gnd((560, Y0 + 305))
nc((X0, Y0 + 340), 'L'); nc((X0, Y0 + 370), 'L')
T(578, Y0 + 359, '미사용 (내부 2.5 V 기준)', 'tr', 'end')
W((X0, Y0 + 410), (560, Y0 + 410), (560, Y0 + 425)); gnd((560, Y0 + 425))
# SPI
XR = X0 + BW
for o, nm, txt in ((40, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (70, 'SPI_SDI', 'SPI_SDI ← MCU'), (100, 'SPI_SDO', 'SPI_SDO → MCU (데이터·RDY)'), (130, 'ADC_CS', 'ADC_CS ← MCU')):
    W((XR, Y0 + o), (980, Y0 + o)); flag((980, Y0 + o), nm, 'r', txt)
W((XR, Y0 + 190), (1300, Y0 + 190)); flag((1300, Y0 + 190), 'ADC_SYNC', 'r', 'ADC_SYNC ← MCU (선택)')
new(R, 'R_SY', (1240, Y0 + 190), (1240, Y0 + 130), 'R_SY', '10kΩ', at=(1254, Y0 + 152, 'start')); rail((1240, Y0 + 130), '+3V3_D')
W((XR, Y0 + 250), (1300, Y0 + 250)); flag((1300, Y0 + 250), 'ADC_ERR', 'r', 'ADC_ERR → MCU GPIO')
new(R, 'R_ER', (1180, Y0 + 250), (1180, Y0 + 310), 'R_ER', '10kΩ', at=(1194, Y0 + 280, 'start')); rail((1180, Y0 + 310), '+3V3_D', 'd')
nc((XR, Y0 + 320), 'R'); nc((XR, Y0 + 350), 'R')
T(XR + 24, Y0 + 340, '내부 발진기 사용', 'tr')
W((XR, Y0 + 410), (960, Y0 + 410), (960, Y0 + 425)); gnd((960, Y0 + 425))
# power
W((X0 + 60, Y0), (X0 + 60, 70)); rail((X0 + 60, 70), '+5V_A')
W((X0 + 60, 100), (480, 100))
new(C, 'C_AV1', (580, 100), (580, 140), 'C_AV1', '10µF X7R', at=(562, 112, 'end')); gnd((580, 140))
new(C, 'C_AV2', (480, 100), (480, 140), 'C_AV2', '0.1µF X7R', at=(462, 112, 'end')); gnd((480, 140))
W((X0 + 260, Y0), (X0 + 260, 70)); rail((X0 + 260, 70), '+3V3_D')
W((X0 + 260, 100), (1060, 100))
new(C, 'C_IO1', (960, 100), (960, 140), 'C_IO1', '0.1µF X7R', at=(976, 112, 'start')); gnd((960, 140))
new(C, 'C_IO2', (1060, 100), (1060, 140), 'C_IO2', '1µF X7R', at=(1076, 112, 'start')); gnd((1060, 140))
YB = Y0 + BH
for o, ref, val in ((60, 'C_RO', '0.1µF'), (160, 'C_RA', '1µF'), (260, 'C_RD', '1µF')):
    x = X0 + o
    new(C, ref, (x, YB), (x, YB + 60), ref, val, at=(x + 16, YB + 30, 'start')); gnd((x, YB + 60))
figB = render(1520, 720, '그림 2: AD4115 8채널 리드백 ADC', regions=[(380, 30, 1500, 700, '시트 3-2 (개정안) · 보드 1장에 1개')])
figB = figB.replace('viewBox="0 0 1520 720"', 'viewBox="300 0 1220 720"', 1)
open('figA.svg', 'w').write(figA); open('figB.svg', 'w').write(figB)
print('ok')
