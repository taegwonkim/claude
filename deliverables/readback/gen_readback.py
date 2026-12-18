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
# readback /2 network
W((960, 300), (960, 380)); W((960, 540), (960, 460))
new(R, 'RN_RB-A', (960, 380), (880, 380), 'RN_RB-A', '100kΩ ORNTA 1/4', at=(920, 336, 'middle'))
new(R, 'RN_RB-C', (960, 460), (880, 460), 'RN_RB-C', '100kΩ ORNTA 3/4', at=(920, 488, 'middle'))
W((880, 380), (760, 380)); W((880, 460), (760, 460))
new(C, 'C_RB', (840, 380), (840, 460), 'C_RB', '10nF C0G', at=(856, 414, 'start'))
new(R, 'RN_RB-B', (800, 380), (800, 330), 'RN_RB-B', '100kΩ 2/4', at=(788, 362, 'end')); W((800, 330), (780, 330)); flag((780, 330), 'RB_BIAS', 'l')
new(R, 'RN_RB-D', (800, 460), (800, 520), 'RN_RB-D', '100kΩ 4/4', at=(788, 500, 'end')); W((800, 520), (800, 530), (820, 530)); flag((820, 530), 'RB_BIAS', 'r')
T(870, 372, 'RB_P_CH1', 'tnet', 'end'); T(870, 452, 'RB_N_CH1', 'tnet', 'end')
new(box, 'U_ADC', 600, 340, 160, 160, 'ADS1258 (8채널 공용)', '', 'U_ADC', [('', 'AIN0', 'R', 40), ('', 'AIN1', 'R', 120)])
T(680, 478, 'V_LOAD = 2 × (AIN0 − AIN1)', 'tnet', 'middle')
T(680, 524, '버퍼·기준·SPI는 그림 2', 'tr', 'middle')
cabA = ['<path class="cable" d="M1230 120H1420V280 M1230 300H1390V280H1420 M1230 540H1390V560H1420 M1230 590H1420V560"/>',
        '<rect class="load" x="1405" y="280" width="30" height="280" rx="3"/>',
        '<circle class="term" cx="1420" cy="280" r="4"/><circle class="term" cx="1420" cy="560" r="4"/>']
T(1250, 112, 'F+', 'tr'); T(1250, 292, 'S+', 'tr'); T(1250, 532, 'S−', 'tr'); T(1250, 582, 'F−', 'tr')
T(1395, 425, '부하', 'th', 'end'); T(1395, 442, '(BMS 셀 입력)', 'tr', 'end')
T(1320, 640, '케이블 (PCB 밖)', 'tr', 'middle')
figA = render(1480, 660, '그림 1: 채널 1 리드백 탭', ''.join(cabA),
              regions=[(220, 30, 700, 280, '보드 쪽 출력 전압 V_P (빠른 진단)'), (580, 312, 1000, 560, '정밀 리드백')])

# ===================== Figure B: ADS1258 =====================
reset()
left = [('AIN0', 40, 'RB_P_CH1'), ('AIN1', 70, 'RB_N_CH1'), ('AIN2', 110, 'RB_P_CH2'), ('AIN3', 140, 'RB_N_CH2'),
        ('AIN14', 210, 'RB_P_CH8'), ('AIN15', 240, 'RB_N_CH8'), ('AINCOM', 290, 'RB_BIAS'), ('VREFP', 330, 'REF_RB'),
        ('MUXOUTP', 400, 'MUX_P'), ('MUXOUTN', 430, 'MUX_N'), ('ADCINP', 460, 'ADC_INP'), ('ADCINN', 490, 'ADC_INN')]
PN = {'AIN3': '1', 'AIN2': '2', 'AIN1': '3', 'AIN0': '4', 'AVSS': '5', 'AVDD': '6', 'PLLCAP': '7', 'XTAL1': '8', 'XTAL2': '9', 'PWDN': '10', 'RESET': '11', 'CLKSEL': '12', 'CLKIO': '13', 'SCLK': '22', 'DIN': '23', 'DOUT': '24', 'DRDY': '25', 'START': '26', 'CS': '27', 'DVDD': '28', 'DGND': '29', 'VREFN': '30', 'VREFP': '31', 'AINCOM': '32', 'AIN15': '33', 'AIN14': '34', 'ADCINN': '41', 'ADCINP': '42', 'MUXOUTN': '43', 'MUXOUTP': '44', 'EP': '49'}
pl = [(PN[n], n, 'L', o) for n, o, _ in left] + [('30', 'VREFN', 'L', 360)]
pr = [(PN[n], n, sd, o) for _, n, sd, o in [('', 'SCLK', 'R', 40), ('', 'DIN', 'R', 70), ('', 'DOUT', 'R', 100), ('', 'CS', 'R', 130), ('', 'START', 'R', 170), ('', 'DRDY', 'R', 200),
      ('', 'PWDN', 'R', 240), ('', 'RESET', 'R', 270), ('', 'CLKSEL', 'R', 310), ('', 'XTAL1', 'R', 350), ('', 'XTAL2', 'R', 380), ('', 'PLLCAP', 'R', 430)]]
X0, Y0, BW, BH = 640, 170, 320, 530
new(box, 'U_ADC', X0, Y0, BW, BH, 'ADS1258IRTCR · VQFN-48', '', 'U_ADC', pl + pr + [('6', 'AVDD', 'T', 60), ('28', 'DVDD', 'T', 260), ('5', 'AVSS', 'B', 80), ('49', 'EP', 'B', 160), ('29', 'DGND', 'B', 240)])
T(X0 + BW / 2, Y0 + BH / 2 + 52, '16 입력 = 8 고정 차동 쌍', 'tr', 'middle')
T(X0 + BW / 2, Y0 + BH / 2 + 66, 'DIFFn = AIN(2n) − AIN(2n+1)', 'tr', 'middle')
T(X0 + BW / 2, Y0 + BH / 2 + 80, 'EP 49 = AVSS · GPIO 미사용', 'tr', 'middle')
for n, o, net in left:
    y = Y0 + o; W((600, y), (X0, y)); flag((600, y), net, 'l')
T(540, Y0 + 182, '⋮  CH3–CH7 → AIN4–AIN13', 'tr', 'end')
W((X0, Y0 + 360), (615, Y0 + 360), (615, Y0 + 372)); gnd((615, Y0 + 372))
gnd((X0 + 80, Y0 + BH)); gnd((X0 + 160, Y0 + BH)); gnd((X0 + 240, Y0 + BH))
XR = X0 + BW
for o, nm, txt in ((40, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (70, 'SPI_SDI', 'SPI_SDI ← MCU'), (100, 'SPI_SDO', 'SPI_SDO → MCU'), (130, 'ADC_CS', 'ADC_CS ← MCU'),
                   (170, 'ADC_START', 'ADC_START ← MCU'), (200, 'ADC_DRDY', 'ADC_DRDY → MCU'),
                   (350, 'ADC_X1', 'ADC_X1'), (380, 'ADC_X2', 'ADC_X2')):
    W((XR, Y0 + o), (1020, Y0 + o)); flag((1020, Y0 + o), nm, 'r', txt)
W((XR, Y0 + 240), (1320, Y0 + 240)); flag((1320, Y0 + 240), 'ADC_PWDN', 'r', 'ADC_PWDN ← MCU (선택)')
new(R, 'R_PD', (1220, Y0 + 240), (1220, Y0 + 180), 'R_PD', '10kΩ', at=(1234, Y0 + 200, 'start')); rail((1220, Y0 + 180), '+3V3_D')
W((XR, Y0 + 270), (1320, Y0 + 270)); flag((1320, Y0 + 270), 'ADC_RST', 'r', 'ADC_RST ← MCU (선택)')
new(R, 'R_RS', (1270, Y0 + 270), (1270, Y0 + 330), 'R_RS', '10kΩ', at=(1284, Y0 + 300, 'start')); rail((1270, Y0 + 330), '+3V3_D', 'd')
W((XR, Y0 + 310), (1000, Y0 + 310), (1000, Y0 + 322)); gnd((1000, Y0 + 322)); T(1014, Y0 + 318, 'Low = 수정 + PLL', 'tr')
W((1180, Y0 + 470), (1200, Y0 + 470)); new(two, 'Y_ADC', (1200, Y0 + 470), (1280, Y0 + 470), 'Y_ADC', '32.768 kHz', 'X', at=(1240, Y0 + 428, 'middle'))
W((1280, Y0 + 470), (1300, Y0 + 470)); flag((1180, Y0 + 470), 'ADC_X1', 'l'); flag((1300, Y0 + 470), 'ADC_X2', 'r')
new(C, 'C_X1', (1190, Y0 + 470), (1190, Y0 + 530), 'C_X1', '4.7pF C0G', at=(1178, Y0 + 500, 'end')); gnd((1190, Y0 + 530))
new(C, 'C_X2', (1290, Y0 + 470), (1290, Y0 + 530), 'C_X2', '4.7pF C0G', at=(1302, Y0 + 500, 'start')); gnd((1290, Y0 + 530))
W((XR, Y0 + 430), (1000, Y0 + 430)); new(C, 'C_PLL', (1000, Y0 + 430), (1000, Y0 + 490), 'C_PLL', '22nF C0G', at=(1014, Y0 + 466, 'start')); gnd((1000, Y0 + 490))
# power
W((X0 + 60, Y0), (X0 + 60, 70)); rail((X0 + 60, 70), '+5V_A')
W((X0 + 60, 100), (500, 100))
new(C, 'C_AV1', (600, 100), (600, 140), 'C_AV1', '10µF X7R', at=(582, 112, 'end')); gnd((600, 140))
new(C, 'C_AV2', (500, 100), (500, 140), 'C_AV2', '0.1µF X7R', at=(482, 112, 'end')); gnd((500, 140))
W((X0 + 260, Y0), (X0 + 260, 70)); rail((X0 + 260, 70), '+3V3_D')
W((X0 + 260, 100), (1100, 100))
new(C, 'C_DV1', (1000, 100), (1000, 140), 'C_DV1', '0.1µF X7R', at=(1016, 112, 'start')); gnd((1000, 140))
new(C, 'C_DV2', (1100, 100), (1100, 140), 'C_DV2', '1µF X7R', at=(1116, 112, 'start')); gnd((1100, 140))
# buffers MUXOUT -> ADCIN
def rbbuf(ref, x0, yc, nin, nout, rr):
    new(opamp, ref, x0, yc, ref, 'OPA388', top='-', at=(x0 + 50, yc - 92, 'middle'))
    rail((x0 + 40, yc - 30), '+5V_A', 'u', 'r'); gnd((x0 + 40, yc + 30))
    W((x0, yc + 25), (x0 - 20, yc + 25)); flag((x0 - 20, yc + 25), nin, 'l')
    W((x0 + 100, yc), (x0 + 120, yc))
    W((x0 + 110, yc), (x0 + 110, yc - 60), (x0 - 12, yc - 60), (x0 - 12, yc - 25), (x0, yc - 25))
    new(R, rr, (x0 + 120, yc), (x0 + 120, yc + 60), rr, '49.9Ω', at=(x0 + 134, yc + 16, 'start'))
    W((x0 + 120, yc + 60), (x0 + 130, yc + 60)); flag((x0 + 130, yc + 60), nout, 'r')
YR = 905
rbbuf('U_BP', 440, YR, 'MUX_P', 'ADC_INP', 'R_AP')
rbbuf('U_BN', 760, YR, 'MUX_N', 'ADC_INN', 'R_AN')
new(C, 'C_AD', (1060, YR), (1120, YR), 'C_AD', '10nF C0G', at=(1090, YR + 30, 'middle')); flag((1060, YR), 'ADC_INP', 'l'); flag((1120, YR), 'ADC_INN', 'r')
# independent reference and bias
Y2 = 1040
new(box, 'U_RREF', 420, Y2 - 25, 120, 120, 'REF5040', '', 'U_RREF', [('', 'VIN', 'L', 25), ('', 'VOUT', 'R', 25), ('', 'GND', 'B', 40), ('', 'NR', 'B', 95)])
W((420, Y2), (380, Y2)); rail((380, Y2), '+9V_A'); new(C, 'C_RI', (380, Y2), (380, Y2 + 60), 'C_RI', '1µF', at=(360, Y2 + 36, 'end')); gnd((380, Y2 + 60))
gnd((460, Y2 + 95)); new(C, 'C_RN', (515, Y2 + 95), (515, Y2 + 155), 'C_RN', '1µF', at=(527, Y2 + 130, 'start')); gnd((515, Y2 + 155))
W((540, Y2), (700, Y2)); flag((700, Y2), 'REF_RB', 'r', 'REF_RB 4.096 V')
new(C, 'C_RR1', (580, Y2), (580, Y2 + 60), 'C_RR1', '10µF', at=(592, Y2 + 36, 'start')); gnd((580, Y2 + 60))
new(C, 'C_RR2', (650, Y2), (650, Y2 + 60), 'C_RR2', '0.1µF', at=(662, Y2 + 36, 'start')); gnd((650, Y2 + 60))
W((960, Y2 - 20), (975, Y2 - 20)); flag((960, Y2 - 20), 'REF_RB', 'l')
new(R, 'R_BS1', (975, Y2 - 20), (975, Y2 + 40), 'R_BS1', '10kΩ 0.1%', at=(963, Y2 + 2, 'end'))
new(R, 'R_BS2', (975, Y2 + 40), (975, Y2 + 100), 'R_BS2', '10kΩ 0.1%', at=(963, Y2 + 70, 'end')); gnd((975, Y2 + 100))
new(opamp, 'U_BIAS', 1010, Y2 + 40, 'U_BIAS', 'OPA388', top='-', at=(1060, Y2 - 56, 'middle'))
W((975, Y2 + 40), (992, Y2 + 40), (992, Y2 + 65), (1010, Y2 + 65))
W((1110, Y2 + 40), (1125, Y2 + 40), (1125, Y2 - 15), (998, Y2 - 15), (998, Y2 + 15), (1010, Y2 + 15))
rail((1050, Y2 + 10), '+5V_A', 'u', 'r'); gnd((1050, Y2 + 70))
W((1125, Y2 + 40), (1190, Y2 + 40)); new(C, 'C_BIAS', (1160, Y2 + 40), (1160, Y2 + 100), 'C_BIAS', '1µF', at=(1172, Y2 + 80, 'start')); gnd((1160, Y2 + 100))
flag((1190, Y2 + 40), 'RB_BIAS', 'r', 'RB_BIAS 2.048 V')

figB = render(1520, 1220, '그림 2: ADS1258 8채널 리드백 ADC', regions=[(330, 30, 1500, 760, '시트 3-2 · 보드 1장에 1개'), (330, 780, 1500, 1200, '외부 버퍼 · 독립 기준 4.096 V · RB_BIAS 2.048 V')])
figB = figB.replace('viewBox="0 0 1520 1220"', 'viewBox="300 0 1220 1220"', 1)
open('figA.svg', 'w').write(figA); open('figB.svg', 'w').write(figB)
print('ok')
