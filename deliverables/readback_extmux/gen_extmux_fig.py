"""External-MUX readback study: 2 x 8:1 MUX (P/N) + buffers + single-channel delta-sigma ADC."""
from lib import *

def new(fn, *a, **k):
    i, j = len(svg), len(lab)
    fn(*a, **k)
    for n in range(i, len(svg)): svg[n] = svg[n].replace('class="pt', 'class="pt nw').replace('class="ic"', 'class="ic nw"')
    for n in range(j, len(lab)): lab[n] = lab[n].replace('class="tn"', 'class="tn nw"').replace('class="ti"', 'class="ti nw"')

reset()
MX, MW, MH = 420, 170, 300
def mux(ref, y0, pol):
    pl = [('', f'S{i+1}', 'L', 40 + 30 * i) for i in range(8)]
    pr = [('', 'D', 'R', 40), ('', 'A0', 'R', 160), ('', 'A1', 'R', 190), ('', 'A2', 'R', 220), ('', 'EN', 'R', 250)]
    new(box, ref, MX, y0, MW, MH, 'TMUX1108 · 8:1', '', ref, pl + pr + [('', 'VDD', 'T', 85), ('', 'GND', 'B', 85)])
    for i in range(8):
        y = y0 + 40 + 30 * i
        W((MX - 40, y), (MX, y)); flag((MX - 40, y), f'RB_{pol}_CH{i+1}', 'l')
    for o, nm in ((160, 'MUX_A0'), (190, 'MUX_A1'), (220, 'MUX_A2'), (250, 'MUX_EN')):
        W((MX + MW, y0 + o), (MX + MW + 30, y0 + o)); flag((MX + MW + 30, y0 + o), nm, 'r', nm + (' ← MCU' if pol == 'P' else ''))
    W((MX + 85, y0), (MX + 85, y0 - 14)); rail((MX + 85, y0 - 14), '+5V_A', 'u', 'r')
    gnd((MX + 85, y0 + MH))
    return y0 + 40
yP = mux('U_MP', 110, 'P')
yN = mux('U_MN', 500, 'N')
def buf(ref, x0, yd, nout, rr, net):
    yc = yd - 25
    new(opamp, ref, x0, yc, ref, 'OPA388', top='+', at=(x0 + 50, yc - 72, 'middle'))
    rail((x0 + 40, yc - 30), '+5V_A', 'u', 'r'); gnd((x0 + 40, yc + 30))
    W((MX + MW, yd), (x0, yd))
    W((x0 + 100, yc), (x0 + 120, yc))
    W((x0 + 110, yc), (x0 + 110, yc + 70), (x0 - 12, yc + 70), (x0 - 12, yc - 25), (x0, yc - 25))
    new(R, rr, (x0 + 120, yc), (x0 + 190, yc), rr, '49.9Ω', at=(x0 + 155, yc - 34, 'middle'))
    W((x0 + 190, yc), (x0 + 210, yc)); flag((x0 + 210, yc), nout, 'r')
    T(MX + MW + 60, yd - 8, net, 'tnet', 'middle')
# opamp with top='+': +IN at yc-25, -IN at yc+25
def buf2(ref, x0, yd, nout, rr, net):
    yc = yd + 25
    new(opamp, ref, x0, yc, ref, 'OPA388', top='+', at=(x0 + 30, yc - 76, 'middle'))
    rail((x0 + 40, yc - 30), '+5V_A', 'u', 'r'); gnd((x0 + 40, yc + 30))
    W((MX + MW, yd), (x0, yd))
    W((x0 + 100, yc), (x0 + 120, yc))
    W((x0 + 110, yc), (x0 + 110, yc + 60), (x0 - 14, yc + 60), (x0 - 14, yc + 25), (x0, yc + 25))
    new(R, rr, (x0 + 120, yc), (x0 + 190, yc), rr, '49.9Ω', at=(x0 + 155, yc - 34, 'middle'))
    W((x0 + 190, yc), (x0 + 210, yc)); flag((x0 + 210, yc), nout, 'r')
    T(MX + MW + 70, yd - 8, net, 'tnet', 'middle')
buf2('U_BP', 760, yP, 'ADC_INP', 'R_AP', 'MUX_P')
buf2('U_BN', 760, yN, 'ADC_INN', 'R_AN', 'MUX_N')
# single-channel ADC
AX, AY, AW, AH = 1290, 150, 250, 340
pl = [('', 'AINP', 'L', 50), ('', 'AINN', 'L', 110), ('', 'REFP', 'L', 180), ('', 'REFN', 'L', 230)]
pr = [('', 'SCLK', 'R', 40), ('', 'DIN', 'R', 70), ('', 'DOUT', 'R', 100), ('', 'CS', 'R', 130), ('', 'START', 'R', 170), ('', 'DRDY', 'R', 200), ('', 'RESET', 'R', 240), ('', 'PWDN', 'R', 270)]
new(box, 'U_ADC', AX, AY, AW, AH, '단일 채널 24비트 ΔΣ ADC', '', 'U_ADC', pl + pr + [('', 'AVDD', 'T', 60), ('', 'DVDD', 'T', 190), ('', 'AVSS', 'B', 60), ('', 'DGND', 'B', 190)])
T(AX + AW / 2, AY + AH / 2 + 52, '예: TI ADS1259', 'tr', 'middle')
T(AX + AW / 2, AY + AH / 2 + 66, '핀 번호·클럭·REFOUT 처리는', 'tr', 'middle')
T(AX + AW / 2, AY + AH / 2 + 80, '데이터시트로 확인', 'tr', 'middle')
for o, nm in ((50, 'ADC_INP'), (110, 'ADC_INN')):
    W((AX - 170, AY + o), (AX, AY + o)); flag((AX - 170, AY + o), nm, 'l')
new(C, 'C_AD', (AX - 110, AY + 50), (AX - 110, AY + 110), 'C_AD', '10nF C0G', at=(AX - 98, AY + 76, 'start'))
W((AX - 70, AY + 180), (AX, AY + 180)); flag((AX - 70, AY + 180), 'REF_RB', 'l', 'REF_RB 4.096 V')
W((AX, AY + 230), (AX - 20, AY + 230), (AX - 20, AY + 242)); gnd((AX - 20, AY + 242))
XR = AX + AW
for o, nm, txt in ((40, 'SPI_SCLK', 'SPI_SCLK ← MCU'), (70, 'SPI_SDI', 'SPI_SDI ← MCU'), (100, 'SPI_SDO', 'SPI_SDO → MCU'), (130, 'ADC_CS', 'ADC_CS ← MCU'),
                   (170, 'ADC_START', 'ADC_START ← MCU'), (200, 'ADC_DRDY', 'ADC_DRDY → MCU'), (240, 'ADC_RST', 'ADC_RST ← MCU'), (270, 'ADC_PWDN', 'ADC_PWDN ← MCU')):
    W((XR, AY + o), (XR + 30, AY + o)); flag((XR + 30, AY + o), nm, 'r', txt)
gnd((AX + 60, AY + AH)); gnd((AX + 190, AY + AH))
W((AX + 60, AY), (AX + 60, AY - 20)); rail((AX + 60, AY - 20), '+5V_A')
W((AX + 190, AY), (AX + 190, AY - 20)); rail((AX + 190, AY - 20), '+3V3_D')
# reference and bias (same as ADS1258 sheet 3-2)
Y2 = 690; RX = 1010
new(box, 'U_RREF', RX, Y2 - 25, 120, 120, 'REF5040', '', 'U_RREF', [('', 'VIN', 'L', 25), ('', 'VOUT', 'R', 25), ('', 'GND', 'B', 40), ('', 'NR', 'B', 95)])
W((RX, Y2), (RX - 30, Y2)); rail((RX - 30, Y2), '+9V_A'); C('C_RI', (RX - 30, Y2), (RX - 30, Y2 + 60), 'C_RI', '1µF', at=(RX - 42, Y2 + 36, 'end')); gnd((RX - 30, Y2 + 60))
gnd((RX + 40, Y2 + 95)); C('C_RN', (RX + 95, Y2 + 95), (RX + 95, Y2 + 155), 'C_RN', '1µF', at=(RX + 107, Y2 + 130, 'start')); gnd((RX + 95, Y2 + 155))
W((RX + 120, Y2), (RX + 250, Y2)); flag((RX + 250, Y2), 'REF_RB', 'r', 'REF_RB 4.096 V')
C('C_RR1', (RX + 160, Y2), (RX + 160, Y2 + 60), 'C_RR1', '10µF', at=(RX + 172, Y2 + 36, 'start')); gnd((RX + 160, Y2 + 60))
C('C_RR2', (RX + 230, Y2), (RX + 230, Y2 + 60), 'C_RR2', '0.1µF', at=(RX + 242, Y2 + 36, 'start')); gnd((RX + 230, Y2 + 60))
BX = 1500
W((BX - 15, Y2 - 20), (BX, Y2 - 20)); flag((BX - 15, Y2 - 20), 'REF_RB', 'l')
R('R_BS1', (BX, Y2 - 20), (BX, Y2 + 40), 'R_BS1', '10kΩ 0.1%', at=(BX - 12, Y2 + 2, 'end'))
R('R_BS2', (BX, Y2 + 40), (BX, Y2 + 100), 'R_BS2', '10kΩ 0.1%', at=(BX - 12, Y2 + 70, 'end')); gnd((BX, Y2 + 100))
opamp('U_BIAS', BX + 35, Y2 + 40, 'U_BIAS', 'OPA388', top='-', at=(BX + 85, Y2 - 56, 'middle'))
W((BX, Y2 + 40), (BX + 17, Y2 + 40), (BX + 17, Y2 + 65), (BX + 35, Y2 + 65))
W((BX + 135, Y2 + 40), (BX + 150, Y2 + 40), (BX + 150, Y2 - 15), (BX + 23, Y2 - 15), (BX + 23, Y2 + 15), (BX + 35, Y2 + 15))
rail((BX + 75, Y2 + 10), '+5V_A', 'u', 'r'); gnd((BX + 75, Y2 + 70))
W((BX + 150, Y2 + 40), (BX + 150, Y2 + 120), (BX + 30, Y2 + 120)); C('C_BIAS', (BX + 100, Y2 + 120), (BX + 100, Y2 + 175), 'C_BIAS', '1µF', at=(BX + 112, Y2 + 156, 'start')); gnd((BX + 100, Y2 + 175))
flag((BX + 30, Y2 + 120), 'RB_BIAS', 'l', 'RB_BIAS 2.048 V')
# decoupling strip
YD = 990
dec = [('C_MP', '0.1µF', '+5V_A', 'U_MP VDD'), ('C_MN', '0.1µF', '+5V_A', 'U_MN VDD'), ('C_BP', '0.1µF', '+5V_A', 'U_BP V+'), ('C_BN', '0.1µF', '+5V_A', 'U_BN V+'),
       ('C_BB', '0.1µF', '+5V_A', 'U_BIAS V+'), ('C_AV1', '10µF', '+5V_A', 'ADC AVDD'), ('C_AV2', '0.1µF', '+5V_A', 'ADC AVDD'), ('C_DV1', '0.1µF', '+3V3_D', 'ADC DVDD'), ('C_DV2', '1µF', '+3V3_D', 'ADC DVDD')]
for i, (r, v, rl, w) in enumerate(dec):
    x = 330 + i * 140
    new(C, r, (x, YD), (x, YD + 60), r, v, at=(x + 12, YD + 26, 'start')); rail((x, YD), rl); gnd((x, YD + 60))
    T(x, YD + 100, w, 'tr', 'middle')

fig = render(1760, 1120, '단일 ADC + 외부 MUX 리드백 회로', regions=[(250, 30, 1740, 905, '8채널 차동 선택 (MUX 2개) → 버퍼 → 단일 채널 ADC · 보드 1장에 1개'),
             (930, 615, 1725, 895, '리드백 기준 4.096 V · RB_BIAS 2.048 V (ADS1258 안과 동일)'), (250, 918, 1740, 1110, '디커플링 (각 IC 핀 옆)')])
fig = fig.replace('viewBox="0 0 1760 1120"', 'viewBox="240 0 1520 1120"', 1)
open('figM.svg', 'w').write(fig)
print('ok')
