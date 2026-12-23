# 정밀출력 전원부 문서 생성: BOM(make_bom.py)의 행을 그대로 읽어 부품 표를 만들고, 설명은 아래 블록에서 만든다.
# 출력: 마크다운(저장소용)과 HTML(아티팩트·저장소용)
import ast, re, sys, html, os

SP = os.path.dirname(os.path.abspath(__file__))
BOM = os.path.join(SP, '..', 'xlsx', 'make_bom.py')
OUT = sys.argv[1]

rows = []
for line in open(BOM, encoding='utf-8'):
    m = re.match(r"\s*\(S\('([^']+)'\),(.*)\),\s*$", line)
    if m:
        t = ast.literal_eval("('" + m.group(1) + "'," + m.group(2) + ")")
        rows.append(t)

SHEET5_PWR = {'U15', 'R_P', 'R1 (U15)', 'R2 (U15)', 'C (U15)', 'C (U15) 0.1', 'C_Y', 'R_F3', 'C (R_F3)', 'R_F2', 'C (R_F2)'}
def bom(sheet, refs=None):
    out = []
    for r in rows:
        if r[0] != sheet or (refs and r[1] not in refs):
            continue
        qty = r[4] * 8 + r[5]
        out.append([r[1], r[2], r[3], str(qty) if qty else '0 (미실장)', r[6]])
    return out

# ---------- 본문 ----------
B = []  # (kind, ...)
def h2(i, t): B.append(('h2', i, t))
def h3(t): B.append(('h3', t))
def p(t): B.append(('p', t))
def ul(*xs): B.append(('ul', list(xs)))
def table(head, body, cls='stack'): B.append(('table', head, body, cls))
def bars(items): B.append(('bars', items))

h2('summary', '요약')
p('정밀출력 보드의 전원부는 **+12 V 입력 하나**로 1차측 보호를 거쳐 TRACO TEN 40-1212E 절연 모듈에서 2차측 **+12V_ISO**를 만들고, '
  '여기서 큰 전류(채널별 +10.5 V, −3.3 V), 정밀 아날로그(+9 V_A, +5 V_A, −3.3 V_A), 디지털(+3.3 V_D)로 나눕니다. '
  '1차측에는 호스트 절연기용 +3.3 V_P만 따로 둡니다.')
table(['항목', '값'], [
    ['입력', '+12V_IN 9–15 V (정격 12 V). 최대 부하는 9.5 V 이상에서 보장 (TEN 40E UVLO 최대 8.8 V)'],
    ['절연', 'TEN 40-1212E: 입력 9–18 V, 출력 12 V 3.333 A(40 W), 효율 91 %, 1.6 kVDC 기능 절연, 입력 서지 25 V(1초)'],
    ['보드 최대 부하', '+12V_ISO 약 2.1 A(보통) / 약 2.5 A(최악, 30 W). 입력 전류 약 2.9 A(12 V) / 약 3.7 A(9 V)'],
    ['입력 퓨즈', 'Littelfuse 0451008.MRL 8 A 속단 (TEN 40E 12 V 입력 모델 권장값)'],
    ['열', '레귤레이터 손실 합 약 4.3–5.6 W(TLV767 ×8이 2.4–3.8 W), 절연 모듈 손실 약 3 W(30 W, 효율 91 %). 보드 전체 열은 LMH6321 ×8(13–18 W)이 지배하므로 함체 공랭 필수'],
    ['접지', '1차 PGND ↔ 2차 GND_PWR는 C_Y(옵션)로만 연결. 2차측 AGND와 GND_PWR는 NT1001 한 점에서만 만남'],
], cls='')

h2('tree', '전원 트리와 +12V_ISO 전류 예산')
p('막대는 +12V_ISO에서 끌어가는 최악 전류(8채널이 모두 251 mA 제한까지 흘리는 경우)입니다. 합계는 TEN 40-1212E 정격 3.33 A의 약 75 %입니다.')
bars([
    ['+10V5_CH1–8', 'TLV76701 ×8 (시트 4)', 2.1, '1.7 A 보통 / 2.1 A 최악'],
    ['+3V3_D', 'TPS62933F → TPS7A8101 (시트 5-5)', 0.19, '약 0.19 A'],
    ['−5 V → −3V3, −3V3_A', 'TPS63710 → TPS7A3001 ×2 (시트 5-4)', 0.1, '약 0.1 A'],
    ['+9V_A', 'TPS7A4901 U9 (시트 5-3)', 0.06, '약 0.06 A'],
    ['+5V_A, +3V3_ADC', 'TPS7A4901 U10 → TLV76733 (시트 5-3, 3-2)', 0.03, '약 0.03 A'],
])
p('흐름: **+12V_IN** → F_IN 8 A → Q1 역접속 보호 → D_IN TVS → **+12V_PRI** → L_CM_IN → C_B → L1 → U12 TEN 40-1212E → L2 → L_CM_OUT → C5 → **+12V_ISO** (2차측). '
  '1차측 +12V_PRI에서 R_P 62 Ω → U15 TPS7A4901 → **+3V3_P** (절연기 VCC1, RS-485).')
p('잡음은 단계마다 거릅니다: 스위칭(TEN 40, TPS63710, TPS62933F) → 페라이트·π 필터 → 저잡음 LDO → 채널별 10 Ω + C → 부하.')

h2('rails', '레일 목록')
table(['레일', '만드는 곳', '전압 (범위)', '부하', '전류'], [
    ['+12V_PRI', 'F_IN → Q1 (시트 5-1)', '9–15 V', '입력 필터, R_P', '최대 약 3.7 A'],
    ['+12V_ISO', 'U12 TEN 40-1212E (시트 5-2)', '12 V', '2차측 전체', '약 2.1 / 최대 2.5 A (정격 3.33 A)'],
    ['+10V5_CHn', 'U8 TLV76701, 채널마다 (시트 4)', '0.8 × (1 + 243k/20.0k) = 10.52 V (최소 약 10.3 V)', 'LMH6321 V+, R_CL', '채널당 약 0.21 A (200 mA 출력) / 0.27 A (251 mA 제한)'],
    ['+9V_A', 'U9 TPS7A4901 (시트 5-3)', '1.185 × (1 + 65.3k/10.0k) = 8.92 V (8.70–9.15 V)', 'REF5040·U_RB ×2, REF5030', '약 60 mA'],
    ['+9V_A_CHn', 'R_F1 10 Ω + C_F1 22 µF', '최소 약 8.6 V', 'OPA189 ×2, INA188, BAV199', '채널당 수 mA'],
    ['+5V_A', 'U10 TPS7A4901 (시트 5-3)', '1.185 × (1 + 31.6k/10.0k) = 4.93 V (4.81–5.05 V)', 'DAC60508, U_LDOA', '약 15 mA + 10 mA'],
    ['+5V_A_CHn', 'R_F3 10 Ω + 10 µF', '약 4.9 V', 'DAC8830, INA181', '채널당 수 mA'],
    ['+3V3_ADC', 'U_LDOA TLV76733 (시트 3-2)', '3.3 V ±1 %', 'MCP3564R ×2, OPA2333, OPA388', '약 10 mA 이하'],
    ['−5 V (NEG_IN)', 'U13 TPS63710 반전 벅 (시트 5-4)', '−0.778 × (1 + 130k/24.0k) = −4.99 V ±1.5 %', 'U2, U2b', '보통 0.15 / 최대 0.2 A'],
    ['−3V3', 'U2 TPS7A3001 (시트 5-4)', '−1.184 × (1 + 18.2k/10.0k) = −3.34 V (−3.24 – −3.43 V)', 'LMH6321 V− ×8', '보통 112 / 최대 156 mA'],
    ['−3V3_A → −3V3_A_CHn', 'U2b TPS7A3001 + R_F2 10 Ω', '−3.34 V', 'OPA189·INA188 V−', '보통 35 / 최대 47 mA'],
    ['+4V0_SW', 'U16 TPS62933F 벅 (시트 5-5)', '0.8 × (1 + 39.2k/10.0k) = 3.94 V (3.80–4.08 V)', 'U11', '≤ 0.5 A'],
    ['+3V3_D', 'U11 TPS7A8101 (시트 5-5)', '0.8 × (1 + 30.9k/10.0k) = 3.27 V (3.12–3.42 V)', 'STM32H7, 절연기 VCC2, U303 VIO, TMP1075', '≤ 0.5 A'],
    ['+3V3_DA, VDDA', 'FB_D, FB_A (시트 5-5)', '+3V3_D와 같음', '정밀부 로직, STM32H7 VDDA', '작음'],
    ['VREF_MCU', 'U_VREF REF3030 (시트 5-5)', '3.0 V ±0.2 %', 'STM32H7 VREF+', '수 mA'],
    ['+3V3_P (1차측)', 'R_P 62 Ω → U15 TPS7A4901 (시트 5)', '1.185 × (1 + 17.8k/10.0k) = 3.29 V (3.21–3.38 V)', '절연기 VCC1, RS-485 ×5', '약 70 mA'],
])

h2('sheets', '시트별 회로')
h3('시트 5-1 — +12 V 입력 보호')
ul('**F_IN** Littelfuse 0451008.MRL, 8 A 속단 NANO2 2410. 입력 9 V·30 W에서 약 3.7 A라 이전 4 A는 정격에 너무 가까웠습니다.',
   '**Q1** AOS AOD4185 P-MOSFET (−40 V, 15 mΩ, TO-252): 역접속 보호. 3.7 A에서 손실 약 0.2 W. 대안 AO4407A.',
   '**D_Z** SZMMSZ5242BT1G 12 V 제너가 Q1 VGS를 약 −12 V로 제한 (VGS 정격 ±20 V). **R_G** 47 kΩ (15 V에서 약 0.06 mA), **C_GS** 100 nF는 소프트 스타트용 선택 부품.',
   '**D_IN** Littelfuse SMBJ15A (Q1 뒤): VRWM 15 V, VC 24.4 V로 TEN 40E 입력 서지 25 V(1초)보다 낮습니다. AEC-Q101이 필요하면 SMC SMBJ15A "-A".')
h3('시트 5-2 — 절연 모듈과 입출력 필터')
ul('**L_CM_IN** TDK ACM90V-701-2PL-TL00 (700 Ω @ 100 MHz, 5 A, DCR 10 mΩ, −40–125 °C, AEC-Q200). 3.7 A에서 권선당 약 0.14 W. 2순위 Laird CM7060R501R-10.',
   '**C_B** Panasonic EEE-FK1E101P 100 µF 25 V 전해: 입력 필터 링잉 감쇠 (필수).',
   '**L1** Würth 74439346100 (10 µH, Isat 7.6 A, DCR 26.5 mΩ, AEC-Q200). 모듈 정격 40 W·9 V 입력 약 5.2 A까지 포화하지 않도록 골랐고, 12 V·2.9 A에서 손실 약 0.22 W. 2순위 Würth 74439358100.',
   '**C1** 10 µF 50 V ×2, **C2** 4.7 µF 50 V, **C2b** 0.1 µF: 모듈 입력 바로 옆.',
   '**U12** TRACO TEN 40-1212E. 핀 1 +Vin, 2 −Vin, 3 Remote(개방 = 켜짐), 4 +Vout, 5 −Vout, 6 Trim(개방). 출력 용량 최대 2000 µF — 뒤쪽 커패시터 합계(공칭 약 350 µF)는 그 안입니다.',
   '**C3** 10 µF 25 V ×2 + **C3b** 0.1 µF → **L2** Bourns SRP5030CA-2R2M (2.2 µH, Isat 10 A, DCR 14.5 mΩ; 3.3 A에서 강하 약 48 mV, 손실 약 0.16 W) → **C4** 22 µF 25 V ×2.',
   '**L_CM_OUT** TDK ACM90V-701-2PL-TL00 → **C5** 100 µF 25 V 전해 → +12V_ISO.',
   '**C_Y** Murata GA352QR7GF102KW01L 1 nF Y2 (옵션, 미실장): 모듈 −Vin(PGND_M)–−Vout(ISO_N) 바로 옆. EMI 시험 결과를 보고 실장합니다.')
h3('시트 4 — 채널별 +10.5 V (TLV76701 ×8)')
ul('채널마다 1개. R1 243 kΩ / R2 20.0 kΩ → 10.52 V, CFF 100 pF. LMH6321에 필요한 9.4 V보다 저항 오차를 넣어도 높습니다.',
   '입력 C_IN 10 µF 25 V + 0.1 µF, 출력 C_OUT 10 µF 16 V + 0.1 µF, FB_OUT 뒤 LMH6321 V+ 옆 C_LOC 10 µF + 0.1 µF. FB_IN은 선택.',
   '드롭아웃 여유 12 − 10.52 = 1.48 V. 전류 제한 최소 1.1 A(브릭월) + 폴드백, 부하 단락은 루프(251 mA)와 LMH6321 CL(286 mA)이 먼저 막습니다.',
   '손실 0.30 W(200 mA) – 0.47 W(316 mA), RθJA 60.1 °C/W → TA 85 °C에서 TJ 약 113 °C. 노출 패드는 GND_PWR 동박에.')
h3('시트 5-3 — +9V_A / +5V_A 저잡음 LDO (TPS7A4901 ×2)')
ul('**U9** +9V_A 8.92 V (R1 65.3 kΩ / R2 10.0 kΩ), C_NR 10 nF → 기동 약 14 ms. 손실 약 0.18 W.',
   '**U10** +5V_A 4.93 V (R1 31.6 kΩ / R2 10.0 kΩ), C_NR 1 nF → 기동 약 1.4 ms. DAC8830 VDD가 VREF보다 먼저 서도록 일부러 빠르게 했습니다. 손실 약 0.1 W.',
   '공통: FB_IN 600 Ω 비드, C_IN 10 µF + 0.1 µF, C_FF 10 nF, C_OUT 10 µF + 0.1 µF, EN = IN. 분압 저항은 Vishay CRCW 1 % (기준 ±2.5 %가 정확도를 정함).',
   '채널 필터: R_F1 10 Ω + 22 µF + 0.1 µF (+9V_A_CHn), R_F3 10 Ω + 10 µF (+5V_A_CHn), R_F2 10 Ω + 10 µF (−3V3_A_CHn).',
   'U9·U10은 AGND 기준입니다. AGND와 GND_PWR는 이 시트의 NT1001 한 곳에서 만납니다.')
h3('시트 5-4 — 음전원 (TPS63710 → TPS7A3001 ×2)')
ul('**U13** TPS63710 반전 벅: +12V_ISO → −4.99 V, 1.5 MHz, R1 130 kΩ / R2 24.0 kΩ. 입력 FB1 + C_IN1 22 µF ×3 + 2.2 µF, C_CP 10 µF ×3, 출력 C_O1 22 µF ×3, C_CAP 220 nF(램프 약 10 ms), C_AUX 220 nF.',
   '**L_INV** Bourns SRP5030CA-4R7M (4.7 µH, Isat 8.2 A): 단락 때 LSD 전류 제한 최대 3 A에도 포화하지 않습니다. 2순위 TDK SPM5030VT-4R7M-D.',
   '**U2** TPS7A3001 → −3V3 (LMH6321 V− ×8 전용), **U2b** → −3V3_A (OPA189·INA188). 큰 전류와 정밀 음전원을 나누려고 LDO를 둘로 했습니다. R1 18.2 kΩ / R2 10.0 kΩ, C_NR·C_FF 10 nF, 출력 10 µF + 0.1 µF. PowerPAD = GND_PWR.',
   'U13 손실 약 0.3 W(TJ 약 99 °C), U2 0.26–0.29 W(TJ 약 105 °C), U2b 약 0.07 W.')
h3('시트 5-5 — 2차측 디지털 3.3 V (벅 + LDO)')
ul('**U16** TPS62933F (FCCM): +12V_ISO → 3.94 V, RT = 0 Ω → 1.2 MHz, C_SS 10 nF → 1.45 ms, EN 분압 249 kΩ / 39.0 kΩ (기동 약 8.8 V, 정지 약 8.1 V), C_IN 10 µF ×2 + 0.1 µF, C_O 22 µF ×2.',
   '**L1 (U16)** Bourns SRP5030CA-3R3M (3.3 µH, Isat 9.5 A): HS 전류 제한 최대 5.8 A에도 포화하지 않습니다. 리플 약 0.67 A pp. 2순위 TDK SPM5030VT-3R3M-D.',
   'FB_POST + C_POST 22 µF로 벅 리플을 한 번 거른 뒤 **U11** TPS7A8101: 3.27 V (30.9 kΩ / 10.0 kΩ), C_NR 10 nF(약 1.7 ms), 출력 10 µF 16 V 1206 + 0.1 µF. 손실 0.34 W(최악 0.48 W, TJ 약 108 °C).',
   '12 V → 3.3 V를 LDO 하나로 내리면 0.5 A에서 4.35 W가 나므로 벅 + LDO로 나눴습니다.',
   '**FB_D** → +3V3_DA (10 µF), **FB_A** → STM32H7 VDDA (1 µF + 0.1 µF), **U_VREF** REF3030 3.0 V → STM32H7 VREF+ (입력 1 µF, 출력 0.1 µF + 1 µF).')
h3('시트 5 — 1차측 +3V3_P')
ul('**R_P** 62 Ω 1 W 2512가 U15 입력 쪽 열을 나눠 갖습니다 (70 mA에서 4.4 V·0.31 W).',
   '**U15** TPS7A4901 3.29 V (17.8 kΩ / 10.0 kΩ), 입력·출력 10 µF + 0.1 µF. 입력 9 V에서 U15 입력 약 4.6 V(여유 1.3 V), 입력 15 V·TA 85 °C에서 TJ 약 118 °C.')

h2('sequence', '기동 순서')
table(['단계', '내용'], [
    ['1 · 입력', '+12V_IN → F_IN·Q1 → 입력 필터 → TEN 40 기동 → +12V_ISO. 1차측 U15가 +3V3_P를 만듭니다.'],
    ['2 · +5V_A 먼저', 'U10(C_NR 1 nF)이 약 1.4 ms에 +5V_A를 올립니다. DAC8830 VDD가 VREF보다 먼저 서야 하기 때문입니다.'],
    ['3 · +9V_A', 'U9(C_NR 10 nF)가 약 14 ms에 걸쳐 오르고, REF5040 → U_RB → VREF_BUF_A가 뒤따라 VDD를 넘지 않습니다.'],
    ['4 · 출력단 전원', 'TLV767 ×8(+10V5)과 TPS63710 → U2/U2b가 EN = IN으로 함께 섭니다. DAC8830은 POR 0 코드라 출력은 0 V입니다.'],
    ['5 · 디지털', 'U16(약 1.45 ms) → U11(약 1.7 ms)로 +3V3_D가 서고, STM32H7이 부팅해 모든 CS High, DAC8830 0 V, V_ADJ 2.5 V(채널 끔)부터 씁니다.'],
    ['6 · 측정 준비', 'REF5030 기동(약 4 ms)을 고려해 10 ms 이상 기다린 뒤 MCP3564R을 설정하고, 채널마다 V_ADJ → DAC 순서로 켭니다.'],
], cls='')

h2('protect', '보호')
table(['위치', '보호', '동작'], [
    ['입력', 'F_IN 8 A 속단', '입력 단락·과전류'],
    ['입력', 'Q1 AOD4185 + D_Z 12 V', '역접속 차단, 게이트 전압 제한'],
    ['입력', 'D_IN SMBJ15A', '서지 클램프 VC 24.4 V < 모듈 서지 정격 25 V'],
    ['절연 모듈', 'TEN 40E UVLO (최대 8.8 V)', '입력이 낮으면 꺼짐 → 최대 부하는 9.5 V 이상에서 보장'],
    ['+10V5', 'TLV767 ICL ≥ 1.1 A, 폴드백, 열 차단', '채널 전원 단락'],
    ['+9V_A, +5V_A, +3V3_P', 'TPS7A4901 전류 제한 ≥ 220 mA, 열 차단 170 °C', ''],
    ['−3V3, −3V3_A', 'TPS7A3001 전류 제한 220–500 mA, 열 차단', '단락 때 최악 2.5 W → 열 차단 반복'],
    ['−5 V', 'TPS63710 스위치 전류 제한, 출력 ±0.3 V 안일 때만 기동', 'L_INV는 LSD 제한 최대 3 A에도 포화 안 함'],
    ['+4V0_SW', 'TPS62933F HS 4.2–5.8 A, OVP 115 %, UVP 65 % 히컵, 열 차단 165 °C', 'L1(U16)은 5.8 A에도 포화 안 함'],
    ['+3V3_D', 'TPS7A8101 전류 제한, 열 차단 160 °C', ''],
])

h2('thermal', '발열')
p('TA 85 °C 기준입니다. 가장 큰 열원은 전원부가 아니라 LMH6321 ×8(채널마다 최대 약 1–2 W)이므로, 전원 레귤레이터는 그 줄에서 떨어뜨립니다.')
table(['부품', '손실', 'TJ (TA 85 °C)', '근거'], [
    ['TLV76701 (채널마다)', '0.30 W (200 mA) – 0.47 W (316 mA)', '약 113 °C', 'RθJA 60.1 °C/W'],
    ['U15 TPS7A4901 + R_P', 'R_P 0.31 W', '약 118 °C (입력 15 V)', 'RθJA 63.4 °C/W'],
    ['U11 TPS7A8101', '0.34 W (최악 0.48 W)', '약 108 °C', 'RθJA 47.8 °C/W'],
    ['U2 TPS7A3001', '0.26–0.29 W', '약 105 °C (이웃 발열 포함 최악 약 115 °C)', 'θJA 69.3 °C/W'],
    ['U16 TPS62933F', '약 0.2 W', '약 97–107 °C', '효율 곡선 + ΨJT'],
    ['U13 TPS63710', '약 0.3 W', '약 99 °C', '그림 14, RθJA 44.3 °C/W'],
    ['U9 TPS7A4901', '약 0.18 W', '약 96 °C', '상승 약 11 °C'],
    ['L1 (5-2)', '0.22 W (12 V) / 약 0.36 W (9 V)', '—', 'DCR 26.5 mΩ'],
    ['L_CM_IN', '권선당 약 0.14 W (3.7 A)', '—', 'DCR 10 mΩ, 동작 125 °C까지'],
    ['L2 (5-2)', '약 0.16 W (3.3 A)', '—', 'DCR 14.5 mΩ'],
    ['Q1 AOD4185', '약 0.2 W (3.7 A)', '—', 'RDS(on) 15 mΩ'],
])

h2('layout', '접지와 배치')
ul('**1차–2차 경계:** PGND·PGND_M(1차)와 GND_PWR(2차) 사이에는 C_Y(옵션) 말고 아무것도 건너가지 않습니다.',
   '**2차측 접지:** U9·U10은 AGND, U13·U2·U2b·U16·U11과 LMH6321은 GND_PWR 기준입니다. 둘은 U9·U10 입력 커패시터 접지 옆, U12 출력 C5 귀환과 가까운 NT1001 한 점에서만 만납니다. LMH6321 귀환 전류가 AGND를 지나지 않게 하려는 것입니다.',
   '**입력 필터:** L_CM_IN → C_B → L1 → C1·C2를 모듈 입력 쪽에 한 줄로, C3 → L2 → C4 → L_CM_OUT → C5를 출력 쪽에 한 줄로 둡니다. C_Y는 모듈 −Vin·−Vout 핀 바로 옆입니다.',
   '**TLV767 ×8:** 각 채널의 LMH6321 가까이, 노출 패드는 GND_PWR 동박에. C_LOC는 LMH6321 V+ 핀 옆입니다.',
   '**음전원 묶음:** U13·U2·U2b는 노출 패드에 열 비아를 넣고, 서로 조금 떨어뜨리며, LMH6321 줄과는 확실히 떨어뜨립니다. TPS63710의 C_IN·C_CP·SW 루프는 짧게.',
   '**벅:** U16, L1, 입력·출력 커패시터를 같은 층에 두고 VIN·GND 동박을 넓게. 100 nF는 VIN–GND 핀 바로 옆, SS·RT·FB 배선은 10 mil 이상.',
   '**LDO 공통:** 입력·출력 커패시터는 IC와 같은 면, 핀 가까이. 입력 쪽과 출력 쪽 접지를 GND 핀에서 만나게 하고, FB 분압 저항은 FB 핀 옆에.',
   '**R_P:** 2512 저항 주변 동박을 넓혀 열을 퍼뜨립니다.')

h2('verify', '시제품에서 확인할 것')
ul('입력 9 V·최대 부하에서 +12V_ISO가 유지되는지 (TEN 40E UVLO 최대 8.8 V, 9.5 V 이상 보장).',
   '+12V_ISO가 1 V 넘게 바뀔 때 기울기 0.1 V/µs 이하 (TPS63710 조건).',
   '기동 때 VREF_BUF_A가 +5V_A_CH1을 넘지 않는지 (DAC8830 VREF ≤ VDD).',
   '입력 전력: 12 V에서 약 2.9 A, 9 V에서 약 3.7 A 추정과 비교.',
   '리플: +12V_ISO, +3V3_D, −3V3, −5 V.',
   '온도: U13 TJ ≈ TT(ΨJT 0.4), U16 TJ ≈ TT + 0.3 °C, U2 TJ ≈ TT + 1 °C, TLV767 ×8, U15·R_P.',
   'C_Y 실장 여부: EMI 시험 결과로 결정.')

h2('option', '별도·옵션 회로 (시트 6, 7)')
h3('시트 6 — +5 V 3 A 입력 보호 (eFuse, 1차측 별도 회로)')
ul('F1 Littelfuse 0454005.MR 5 A 슬로우 블로 → D1 SMBJ6.0A (VC 10.3 V < U1 IN 정격 23 V) → L_CM TDK ACM90V-701-2PL-TL00 (초기에는 0 Ω 점퍼 ×2) → C0 100 µF 16 V 전해 → C1 1 µF + 0.1 µF.',
   'U1 TI TPS259472ARPWR eFuse: 28 mΩ, 출력 과전압 클램프 5.7 V, 역전류 차단·입력 역극성 보호, 자동 재시도. 3 A에서 손실 약 0.25 W.',
   'R_ILIM 887 Ω → I_LIM = 3334 / 887 = 3.76 A (3.38–4.14 A), 빠른 차단 약 7.5 A. C_dVdt 2.2 nF → 0.91 V/ms, 0 → 5 V 약 5.5 ms, 출력 264 µF 돌입 약 0.24 A.',
   'C2 0.1 µF → L1 Bourns SRP5030CA-2R2M (3 A에서 강하 44 mV, 손실 0.13 W) → C3 22 µF ×2 + C4 220 µF 10 V 전해.')
h3('시트 7 — 1차측 MCU용 3.3 V (TLV76733, 선택)')
ul('STM32H7을 1차측에 둘 때만 씁니다. 지금 구성(2차측 MCU)은 시트 5-5를 씁니다.',
   '+5V_OUT → FB1 → 10 µF + 0.1 µF → TLV76733 (EN = IN) → 10 µF + 0.1 µF → +3V3, FB2로 VDDA·VREF+ 분리.')

h2('bom', '전원부 부품 목록')
p('통합 BOM(정밀출력보드_BOM.xlsx)에서 전원부 행만 뽑았습니다. 수량은 8채널 보드 한 장 기준입니다.')
for sh, title, refs in [('5-1', '시트 5-1 입력 보호', None), ('5-2', '시트 5-2 절연 모듈과 필터', None),
                        ('5', '시트 5 1차측 +3V3_P · C_Y · 채널 필터', SHEET5_PWR),
                        ('4', '시트 4 채널별 +10.5 V', None), ('5-3', '시트 5-3 +9V_A / +5V_A', None),
                        ('5-4', '시트 5-4 음전원', None), ('5-5', '시트 5-5 디지털 3.3 V', None),
                        ('6', '시트 6 +5 V eFuse (별도)', None), ('7', '시트 7 1차측 MCU 3.3 V (선택)', None)]:
    h3(title)
    table(['기호', '부품', '값·사양', '수량', '비고'], bom(sh, refs))

h2('refs', '근거')
ul('데이터시트: TLV767 SLVSE84D, TPS7A4901 SBVS121E, TPS7A3001 SBVS174, TPS63710 SLVSD44A, TPS62933F SLUSEA4D, TPS7A8101 SBVS179B, TPS25947 SLVSF71C, TRACO TEN 40E.',
   '저장소: deliverables/kicad/README.md (전원 넷 구조, 레귤레이터별 점검 절), deliverables/정밀출력보드_BOM.xlsx, deliverables/package/precision-board-package.html (전원 분배의 원리).')

# ---------- 렌더링 ----------
def md_inline(t): return t
def h_inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)

md = ['# 정밀출력 전원부', '', '8채널 정밀 출력 보드(BMS 셀 전압 시뮬레이터)의 전원부만 따로 모은 문서입니다. 값은 통합 BOM과 KiCad 회로도 기준입니다.', '']
for b in B:
    k = b[0]
    if k == 'h2': md += ['## ' + b[2], '']
    elif k == 'h3': md += ['### ' + b[1], '']
    elif k == 'p': md += [b[1], '']
    elif k == 'ul': md += ['- ' + x for x in b[1]] + ['']
    elif k == 'table':
        md += ['| ' + ' | '.join(b[1]) + ' |', '|' + '---|' * len(b[1])]
        md += ['| ' + ' | '.join(c.replace('|', '\\|') for c in r) + ' |' for r in b[2]] + ['']
    elif k == 'bars':
        md += ['| 레일 | 레귤레이터 | +12V_ISO 쪽 최악 전류 |', '|---|---|---|'] + [f'| {a} | {r} | {t} |' for a, r, v, t in b[1]] + ['']
open(os.path.join(OUT, '정밀출력_전원부.md'), 'w', encoding='utf-8').write('\n'.join(md))

nav = ''.join(f'<a href="#{b[1]}">{b[2]}</a>' for b in B if b[0] == 'h2')
body = []
for b in B:
    k = b[0]
    if k == 'h2': body.append(f'<h2 id="{b[1]}">{h_inline(b[2])}</h2>')
    elif k == 'h3': body.append(f'<h3>{h_inline(b[1])}</h3>')
    elif k == 'p': body.append(f'<p>{h_inline(b[1])}</p>')
    elif k == 'ul': body.append('<ul>' + ''.join(f'<li>{h_inline(x)}</li>' for x in b[1]) + '</ul>')
    elif k == 'table':
        cls = f' class="{b[3]}"' if b[3] else ''
        th = ''.join(f'<th>{h_inline(c)}</th>' for c in b[1])
        tr = ''.join('<tr>' + ''.join(f'<td>{h_inline(c)}</td>' for c in r) + '</tr>' for r in b[2])
        body.append(f'<div class="tw"><table{cls}><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
    elif k == 'bars':
        mx = 3.333
        body.append('<div class="bars">' + ''.join(
            f'<div class="bar"><div class="bl"><b>{h_inline(a)}</b><span>{h_inline(r)}</span></div>'
            f'<div class="bt"><i style="width:{v / mx * 100:.1f}%"></i></div><div class="bv">{h_inline(t)}</div></div>'
            for a, r, v, t in b[1]) +
            '<div class="bar tot"><div class="bl"><b>TEN 40-1212E 정격</b><span>3.33 A (40 W)</span></div><div class="bt"><i style="width:75%"></i></div><div class="bv">합계 약 2.5 A</div></div></div>')

page = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>정밀출력 전원부</title>
<meta name="claude:search" content="8채널 정밀 출력 보드의 전원부 설계 문서. +12 V 입력 보호, 절연 모듈과 필터, 레일별 레귤레이터, 전류 예산, 기동 순서, 보호, 발열, 배치, 전원부 부품 목록을 표와 막대로 정리했습니다. 전원 트리, 파워 버짓, 전원 설계서.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#101418);--ink:light-dark(#101418,#e9edf1);--mut:light-dark(#56606b,#a3adb8);--ln:light-dark(#dde2e7,#2a323a);--y:#ffd84a;--yi:#101418;--sl:light-dark(#f3f5f7,#182028)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Manrope,"Noto Sans KR",system-ui,sans-serif;overflow-x:clip}}
header{{padding:40px 20px 28px;border-bottom:1px solid var(--ln)}}
main,header>div,nav>div{{max-width:1180px;margin:0 auto}}
main{{padding:0 20px 64px}}
h1{{font-size:clamp(32px,5vw,48px);line-height:1.05;margin:0 0 12px;font-weight:700}}
header p{{max-width:70ch;margin:0;color:var(--mut)}}
.kf{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:12px;margin-top:24px}}
.kf div{{padding:16px;border:1px solid var(--ln);border-radius:8px}}
.kf div.y{{background:var(--y);color:var(--yi);border-color:var(--y)}}
.kf b{{display:block;font-size:28px;line-height:1.1}}.kf span{{font-size:14px}}
nav{{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--ln);z-index:2}}
nav>div{{display:flex;gap:4px;overflow-x:auto;padding:6px 16px}}
nav a{{flex:none;padding:10px 12px;color:var(--ink);text-decoration:none;font-size:14px;border-radius:6px}}
nav a:hover,nav a:focus-visible{{background:var(--sl)}}
h2{{font-size:26px;margin:48px 0 12px;line-height:1.2}}h3{{font-size:18px;margin:28px 0 8px}}
p,li{{max-width:80ch}}ul{{padding-left:20px}}li{{margin:4px 0}}
.tw{{overflow-x:auto;margin:12px 0}}
table{{border-collapse:collapse;width:100%;font-size:14px}}
th,td{{border-bottom:1px solid var(--ln);padding:8px 10px;text-align:left;vertical-align:top}}
th{{background:var(--sl);font-weight:600}}
.bars{{margin:16px 0;display:grid;gap:10px}}
.bar{{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) 11em;gap:12px;align-items:center}}
.bl b{{display:block}}.bl span{{font-size:13px;color:var(--mut)}}
.bt{{height:18px;background:var(--sl);border-radius:4px;overflow:hidden}}.bt i{{display:block;height:100%;background:var(--ink)}}
.tot .bt i{{background:var(--y)}}.bv{{font-size:14px}}
@media(max-width:700px){{.bar{{grid-template-columns:minmax(0,1fr)}}}}
html{{scroll-padding-top:60px}}
@media(max-width:600px){{table{{font-size:13px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--ln)}}.stack td{{display:flow-root;border:0;padding:3px 0;padding-inline-start:7em;text-align:start}}.stack td::before{{content:attr(data-l);float:inline-start;width:6.5em;margin-inline-start:-7em;color:var(--mut)}}.stack td:empty{{display:none}}}}
</style><script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script></head><body>
<header><div><h1>정밀출력 전원부</h1>
<p>8채널 정밀 출력 보드(BMS 셀 전압 시뮬레이터, 0–5 V · 채널당 200 mA)의 전원부만 따로 모았습니다. +12 V 하나를 절연해 2차측 레일을 만들고, 1차측에는 +3.3 V 하나만 둡니다. 값은 통합 BOM과 KiCad 회로도 기준입니다.</p>
<div class="kf"><div class="y"><b>약 2.5 A</b><span>+12V_ISO 최악 부하 (TEN 40-1212E 정격 3.33 A의 75 %)</span></div>
<div><b>9–15 V</b><span>+12V_IN 입력 범위, 최대 부하는 9.5 V 이상에서 보장</span></div>
<div><b>1.6 kVDC</b><span>1차–2차 기능 절연 (TEN 40-1212E)</span></div>
<div><b>약 3.7 A</b><span>입력 9 V·30 W에서 입력 전류 (F_IN 8 A 속단)</span></div></div></div></header>
<nav><div class="scroll">{nav}</div></nav>
<main>
{''.join(body)}
</main></body></html>'''
open(os.path.join(OUT, '정밀출력_전원부.html'), 'w', encoding='utf-8').write(page)
print('blocks', len(B), 'bom rows', sum(len(b[2]) for b in B if b[0] == 'table'))
