import sys
css = open('css.txt').read()
figA = open('figA.svg').read(); fig2s, fig3s, fig4s = (open(f'fig{n}.svg').read() for n in (2, 3, 4))
extra = '''
.sch .pt.nw{stroke:var(--strip)} .sch .fillw.nw,.sch .pt.nw.fillw{fill:var(--strip)} .sch .ic.nw{stroke:var(--strip)}
.sch .tn.nw,.sch .ti.nw{fill:var(--strip)}
.frame.big svg{width:1500px}
section h2.sec{font:600 clamp(22px,2.6vw,28px)/1.2 "Space Grotesk",Inter,sans-serif;margin:0 0 6px}
section p.lead{margin:0 0 16px;max-width:85ch;color:var(--mut)}
.verdict{border-left:6px solid var(--strip);background:var(--pane);padding:16px 20px;border-radius:0 8px 8px 0;max-width:110ch}
.verdict b{color:var(--strip)}
.verdict ol{margin:8px 0 0;padding-left:20px;display:grid;gap:6px}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{padding:9px 12px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}
th{background:var(--pane);font-weight:600;white-space:nowrap}
td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr.rec td{background:color-mix(in srgb,var(--strip) 9%,transparent)}
tr.grp td{background:var(--pane);font-weight:600;color:var(--mut);font-size:13px}
tr.del td{color:var(--mut);text-decoration:line-through;text-decoration-color:color-mix(in srgb,var(--mut) 60%,transparent)}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:99px;background:var(--strip);color:#fff;margin-left:6px;vertical-align:1px}
.tag.o{background:var(--rail)}
.cap{font-size:14px;color:var(--mut);margin-top:8px;max-width:110ch;overflow-wrap:anywhere}
.fig{margin-bottom:30px}
.fig h3{font:600 18px/1.3 "Space Grotesk",Inter,sans-serif;margin:0 0 8px}
.chk{color:var(--rail);font-weight:600}
'''
def fig(i, title, svg, cap, w):
    return f'''<div class="fig"><h3>{title}</h3><div class="bar"><button type="button" class="zb" data-f="f{i}" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="f{i}">{svg}</div><p class="cap">{cap}</p></div>'''

PERCH = [  # ref, part, spec, per ch, note, check
 ('RN_RB (R507–R510)', '4소자 정합 박막 저항 네트워크 (예: Vishay ORNTA1003AT1)', '100 kΩ × 4, 비 0.05 %, 트래킹 5 ppm/°C', 1, 'S+/S−를 RB_BIAS 1.2 V 주위로 ÷2, 패키지·품번 확인', 'Y'),
 ('C_RB (C507)', 'MLCC C0G 0603 50 V', '10 nF', 1, 'RB_P–RB_N 차동 필터 (약 160 Hz)', ''),
 ('U_BUF (U502)', 'TI OPA2333AIDGKR', '제로 드리프트 RRIO 듀얼, VSSOP-8, +3V3_ADC', 1, 'RB_P/RB_N 팔로어. ADC 입력(차동 260 kΩ, 스위치드 커패시터)을 100 kΩ 네트워크에 직접 물리지 않기 위해', ''),
 ('R_AP, R_AN (R511, R512)', '저항 0402 1%', '100 Ω', 2, 'ADC 입력 직렬. 정착 34 µs, 평균 입력 전류로 이득 오차 약 −770 ppm (보정으로 제거)', ''),
 ('C_AD (C508)', 'MLCC C0G 0402', '10 nF', 1, 'ADC_P–ADC_N, MUX 전환 때 전하 공급', ''),
 ('C_OP (C509)', 'MLCC X7R 0402', '0.1 µF', 1, 'U502 V+ 핀 옆', ''),
 ('R_MON1 (R505)', '박막 저항 0603', '15 kΩ 0.1% 25 ppm/°C', 1, '기존 10 kΩ 미실장 → 값 변경·실장', ''),
 ('R_MON2 (R506)', '박막 저항 0603', '10 kΩ 0.1% 25 ppm/°C', 1, '기존 20 kΩ 미실장 → 값 변경·실장 (÷2.5)', ''),
 ('C_MON (C506)', 'MLCC C0G 0603', '10 nF', 1, 'V_P_MON → STM32 ADC 샘플링 전하 공급', ''),
]
COMMON = [
 ('U_ADCA, U_ADCB (U1301, U1302)', 'Microchip MCP3564R-E/ST', '24비트 ΔΣ ADC, 8입력 = 차동 4쌍, TSSOP-20', 2, 'A = 채널 1–4, B = 채널 5–8. SCAN 0x0F00', ''),
 ('C_AV, C_DV, C_RF (C1301·03·05, C1311·13·15)', 'MLCC X7R 0402', '0.1 µF', 6, 'AVDD 1번·DVDD 20번·REFIN+ 4번 핀 옆', ''),
 ('C_DVB, C_RFB (C1304·06, C1314·16)', 'MLCC X5R 0603 10 V', '10 µF', 4, 'DVDD·REFIN+ 벌크', ''),
 ('C_AVB (C1302, C1312)', 'MLCC X7R 0603', '1 µF', 2, 'AVDD 벌크', ''),
 ('R_MCLKA, R_MCLKB (R1301, R1302)', '저항 0402 1%', '10 kΩ', 2, 'MCLK 풀다운 (설정 전 기본 CLK_SEL = 00은 외부 클록 입력)', ''),
 ('U_RREF (U1303)', 'TI REF5030IDR', '3.0 V, 고정밀 ±0.05 %, 최대 3 ppm/°C', 1, '리드백 전용 기준 (DAC 기준과 독립), 두 ADC 공용. 출력 용량 약 30 µF: 데이터시트 범위 1–50 µF 안', ''),
 ('C_RI, C_RN (C1321, C1322)', 'MLCC X7R 0603', '1 µF', 2, 'U_RREF VIN, NR', ''),
 ('C_RR1, C_RR2 (C1323, C1324)', 'MLCC X7R', '10 µF, 0.1 µF', 2, 'REF_ADC 분배점', ''),
 ('R_RR1 (R1305)', '저항 0603 1%', '1 Ω', 1, 'C_RR1과 직렬 (옵션, 0 Ω도 안정). REF5030 권장 출력 커패시터 ESR 1–1.5 Ω', ''),
 ('R_BS1, R_BS2 (R1303, R1304)', '박막 저항 0603', '15 kΩ, 10 kΩ 0.1%', 2, 'REF_ADC × 0.4 → 1.2 V', ''),
 ('U_BIAS (U1304)', 'TI OPA388IDR', '제로 드리프트 RRIO 연산증폭기', 1, 'RB_BIAS 버퍼 (+3V3_ADC)', ''),
 ('R_ISO (R1306)', '저항 0603 1%', '100 Ω', 1, 'U_BIAS 출력 → C_BIAS 분리 (OPA388 용량성 부하 그림은 1 nF까지, 위상 여유 약 69°)', ''),
 ('C_BIAS, C(U_BIAS) (C1325, C1326)', 'MLCC X7R', '1 µF, 0.1 µF', 2, 'RB_BIAS, U_BIAS V+', ''),
 ('U_LDOA (U1305)', 'TI TLV76733DGNR', '3.3 V LDO', 1, '+5V_A → +3V3_ADC (ADC·버퍼·바이어스)', ''),
 ('C_LI, C_LO, C_LB (C1327–C1329)', 'MLCC X7R', '1 µF, 1 µF, 10 µF', 3, 'U_LDOA 입력·출력', ''),
]
DEL = [  # ADS1258 version parts removed now
 ('U_ADC', 'TI ADS1258IRTCR', 'VQFN-48', 0, 1), ('U_BP, U_BN', 'TI OPA388IDR', 'MUXOUT 버퍼', 0, 2), ('R_AP, R_AN (ADCIN)', '저항 0603', '49.9 Ω', 0, 2),
 ('C_AD (ADCIN)', 'MLCC C0G', '10 nF', 0, 1), ('U_RREF', 'TI REF5040IDR', '4.096 V', 0, 1), ('Y_ADC', '수정', '32.768 kHz', 0, 1),
 ('C_X1, C_X2', 'MLCC C0G', '4.7 pF', 0, 2), ('C_PLL', 'MLCC C0G', '22 nF', 0, 1), ('C_AV1, C_AV2', 'MLCC X7R', '10 µF, 0.1 µF', 0, 2),
 ('C_DV1, C_DV2', 'MLCC X7R', '0.1 µF, 1 µF', 0, 2), ('C(U_BP), C(U_BN)', 'MLCC X7R', '0.1 µF', 0, 2), ('R_PD, R_RS', '저항 0402', '10 kΩ', 0, 2),
]
rows = '<tr class="grp"><td colspan="7">채널마다 (× 8)</td></tr>'
for r, p, s, n, note, c in PERCH:
    rows += f'<tr><td><b>{r}</b></td><td>{p}</td><td>{s}</td><td class="n">{n}</td><td class="n">{n*8}</td><td>{note}</td><td>{"<span class=chk>확인</span>" if c else ""}</td></tr>'
rows += '<tr class="grp"><td colspan="7">보드 공용 (× 1)</td></tr>'
for r, p, s, n, note, c in COMMON:
    rows += f'<tr><td><b>{r}</b></td><td>{p}</td><td>{s}</td><td class="n">–</td><td class="n">{n}</td><td>{note}</td><td>{"<span class=chk>확인</span>" if c else ""}</td></tr>'
add_total = sum(x[3] * 8 for x in PERCH) + sum(x[3] for x in COMMON)
drows = ''
for r, p, s, pc, cm in DEL:
    drows += f'<tr class="del"><td>{r}</td><td>{p}</td><td>{s}</td><td class="n">{pc or "–"}</td><td class="n">{pc*8+cm}</td></tr>'
del_total = sum(pc*8+cm for *_, pc, cm in DEL)

html = f'''<title>출력 전압 리드백 방안</title>
<meta name="claude:search" content="How to measure the delivered output voltage of an 8-channel precision 0-5 V BMS cell simulator board: comparison of reading the INA188 loop feedback, reading the 4-wire sense terminals directly with an independent ADC, and the board-side force voltage. The adopted design reads J1 S+/S- through a matched divide-by-2 network and per-channel OPA2333 buffers with two Microchip MCP3564R 24-bit delta-sigma ADCs (four differential pairs each) and an independent REF5030 3.0 V reference, with schematics, register settings, firmware diagnostics, calibration steps and a BOM of added and removed parts.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}{extra}</style>
<header class="band">
<h1>출력 전압 리드백 방안</h1>
<p>부하에 실제로 걸린 출력 전압을 보드가 스스로 재는 방법을 비교하고, 채택한 회로(MCP3564R 2개)의 회로도와 BOM을 정리했습니다. 기준은 채널 1 통합 회로도의 부품 이름입니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>결론: 센싱 라인을 읽는 것이 맞습니다. 다만 INA188 출력(V_SENSE)이 아니라 J1의 S+와 S−를 루프와 별개인 ADC로 직접 읽어야 합니다.</b>
<ol>
<li>V_SENSE는 루프가 1.25 × V_DAC로 맞춰 놓은 노드라, 거기를 재면 항상 "설정값과 같다"고 나옵니다. INA188의 오프셋·이득 오차나 감지 경로 이상은 보이지 않습니다.</li>
<li>채택안은 J1 S+/S−를 정합 저항 네트워크(100 kΩ × 4)로 RB_BIAS 1.2 V 주위에서 ÷2 하고, 채널마다 OPA2333 듀얼 버퍼를 거쳐 <b>Microchip MCP3564R 2개</b>(칩마다 차동 4쌍)로 읽는 것입니다. U_ADCA가 채널 1–4, U_ADCB가 채널 5–8을 맡습니다. 기준은 DAC와 별개인 REF5030(3.0 V), 전원은 전용 LDO(+3V3_ADC)입니다.</li>
<li>AD4115(구매 어려움) → ADS1258 순으로 검토했고, 부품 수·가격과 수정·PLL이 필요 없다는 점에서 MCP3564R 2개로 바꿨습니다. ADS1258안은 git 이전 커밋(9b7b151)에 남아 있습니다.</li>
<li>보드 쪽 출력 전압 V_P는 R_MON 분압(R505 15 kΩ / R506 10 kΩ, 이전에는 미실장)을 실장해 STM32 ADC로 읽습니다. 부하 전압과의 차이로 케이블 저항과 감지선 끊김을 알아냅니다.</li>
</ol>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">어디를 재느냐에 따른 비교</h2>
<p class="lead">출력 경로에서 전압을 잴 수 있는 곳은 네 군데입니다. 무엇을 재고 무엇을 못 보는지가 다릅니다.</p>
<div class="tw"><table>
<thead><tr><th>측정 지점</th><th>실제로 재는 값</th><th>잡아낼 수 있는 것</th><th>보이지 않는 것</th><th>쓰임</th></tr></thead>
<tbody>
<tr><td><b>V_SENSE</b><br>(INA188 출력)</td><td>루프가 맞춘 피드백 값</td><td>DAC·루프가 돌고 있는지</td><td>INA188 오프셋·이득 오차와 드리프트, R_S·클램프 누설, 감지선 끊김. 모두 측정값에 같이 실려 "정상"으로 보임</td><td>루프 동작 확인 정도</td></tr>
<tr class="rec"><td><b>S+ − S− 직접</b><span class="tag">채택</span><br>(J1 감지 단자)</td><td>부하 단자 전압</td><td>INA188을 포함한 루프 전체의 최종 오차, 전류 제한 동작</td><td>R_SL 경로로 돌아가는 감지선 끊김은 V_P와 비교해야 보임</td><td>정밀 리드백·기록·느린 자체 보정</td></tr>
<tr><td><b>V_P</b><br>(NODE_P, R_MON 분압)</td><td>보드 쪽 출력 전압</td><td>출력단 동작, 케이블·F1 전압강하 (V_LOAD와의 차)</td><td>부하 전압 자체 (케이블 강하가 섞임)</td><td>배선 진단, 빠른 이상 감지</td></tr>
<tr><td><b>외부 DMM</b></td><td>부하 단자 전압</td><td>모든 오차 (기준값)</td><td>상시 측정 불가</td><td>출하·주기 보정</td></tr>
</tbody></table></div>
<p class="cap">예를 들어 INA188의 이득 오차가 0.02 %라면 5 V 출력에서 부하 전압은 1 mV 어긋나지만, V_SENSE를 읽는 ADC는 0 mV 오차로 보고합니다. 1 mV 정확도를 검증하려면 루프 바깥에서 재야 합니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">독립 측정용 ADC 선택</h2>
<p class="lead">S+는 최대 약 5.1 V, S−는 0 V 근처라 차동 입력이 8쌍 필요합니다.</p>
<div class="tw"><table>
<thead><tr><th>구성</th><th>장점</th><th>단점</th></tr></thead>
<tbody>
<tr class="rec"><td><b>MCP3564R × 2 + 채널 버퍼 + ÷2 네트워크</b><span class="tag">채택</span></td><td>칩마다 차동 4쌍을 SCAN으로 자동 순회, 2개로 8채널. 수정·PLL·MUX 버퍼가 필요 없고 내부 RC 클록으로 동작. AZ_MUX(자동 영점)로 오프셋 ±1 µV 미만, 드리프트 16 nV/°C 이하. 칩당 약 $4</td><td>입력이 이득 ×1에서 차동 260 kΩ(스위치드 커패시터)라 채널마다 버퍼(OPA2333)가 필요. 이득 오차 ±3 %라 보정이 반드시 필요(출하 2점 보정). 입력 범위가 0–3.3 V라 ÷2 네트워크 바이어스를 1.2 V로 낮춤</td></tr>
<tr><td>ADS1258 × 1</td><td>TI, 16 입력 = 8 고정 차동 쌍, 칩 하나</td><td>VQFN-48, 32.768 kHz 수정·PLL, MUXOUT 버퍼 2개 필요. 부품 수·가격이 더 큼 (이전 채택안)</td></tr>
<tr><td>MCP3465RT × 8</td><td>채널마다 ADC, 독립 동시 변환</td><td>16비트급, CS 디코더·부품 수 증가</td></tr>
<tr><td>AD4115 × 1</td><td>±10 V 입력 분압기 내장, 8 차동 쌍, 부품 최소</td><td>ADI 부품 구매가 어려움 (처음 권장안)</td></tr>
<tr><td>STM32H7 내장 ADC만</td><td>추가 부품 없음</td><td>수 mV 오차 → 1 mV 검증 불가. 감시용으로만</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">파란색이 새로 넣거나 값을 바꾸는 부품입니다. 나머지(빨간색)는 기존 시트 3·3-1 부품입니다.</p>
{fig(1, '그림 1 · 채널 1 리드백 탭 (8채널 동일)', figA, 'S+/S−는 J1 바로 안쪽(SNS_P/SNS_N)에서 따서 기존 R_S → INA188 경로와 나란히 리드백으로 보냅니다. RN_RB 네 소자는 한 패키지의 정합 네트워크라 두 다리 비가 같이 움직입니다. RB_P − RB_N = (S+ − S−) ÷ 2이고, RB_BIAS(1.2 V)는 두 다리에 똑같이 더해지는 공통 모드라 값이 조금 달라도 결과에 들어가지 않습니다. RB_P는 약 0.6–3.15 V로 MCP3564R 입력 범위(AGND − 0.1 ~ AVDD + 0.1 V) 안에 있습니다. 네트워크 전류(약 15 µA)가 감지선 저항 0.1–0.5 Ω에 흘러도 오차는 8 µV 이하입니다. V_P 분압을 15 k/10 k(÷2.5)로 바꾸는 것은 출력 5.3 V일 때도 STM32 ADC 범위(3.3 V) 안에 들게 하기 위해서입니다.', 1480)}
{fig(2, '그림 2 · 채널 버퍼 U502 (시트 3-1, 8채널 동일)', fig2s, 'RB_P/RB_N을 OPA2333 두 단위로 버퍼한 뒤 100 Ω·10 nF를 거쳐 ADC 입력 쌍으로 보냅니다. ADC가 MUX로 다른 쌍을 읽는 동안에도 버퍼가 C_AD를 계속 충전하므로 채널 전환 직후 정착 문제가 없습니다. 버퍼 오프셋(최대 10 µV, 드리프트 0.05 µV/°C)은 두 단위가 같은 방향이면 상쇄되고, 남는 차이는 2점 보정에서 빠집니다.', 1500)}
{fig(3, '그림 3 · U_ADCA (채널 1–4), U_ADCB는 채널 5–8로 동일 (시트 3-2)', fig3s, '핀 번호는 데이터시트 DS20006391C 표 3-1입니다. CH0/CH1 … CH6/CH7이 채널 1–4의 차동 쌍이고 SCAN 레지스터 0x0F00으로 네 쌍을 자동 순회합니다. 외부 기준을 쓰므로 VREF_SEL = 0, REFIN−는 AGND에 연결합니다. 두 칩의 SPI 주소(디바이스 주소 01)가 같아 CS를 따로(ADC_CSA, ADC_CSB) 둡니다. IRQ는 푸시풀(IRQ_MODE = 01)이라 풀업이 필요 없고, MCLK는 설정 전 기본값(CLK_SEL = 00, 외부 클록 입력)일 때 떠 있지 않도록 10 kΩ로 내립니다.', 1500)}
{fig(4, '그림 4 · 공용 기준 · 바이어스 · 전원 (시트 3-2)', fig4s, 'REF5030은 DAC 기준(U4 REF5040)과 독립이라, 리드백이 DAC 기준의 오차까지 잡아냅니다. 같은 3.0 V를 15 k/10 k로 나눠 RB_BIAS 1.2 V를 만들고 OPA388로 8채널 네트워크에 공급합니다. OPA388 출력과 C_BIAS 1 µF 사이에는 R_ISO 100 Ω을 넣었습니다. 데이터시트(SBOS777D 그림 6-26)는 1 nF까지만 다루고 1 µF 직결은 발진할 수 있어서이며, 귀환은 OPA388 출력에서 받습니다(위상 여유 약 69°, 직류 강하 최대 ±10 mV는 공통모드). TLV76733은 +5V_A에서 ADC·버퍼·바이어스용 +3V3_ADC를 만듭니다. REFIN+에는 내부 버퍼가 없어 REF5030이 두 칩 REFIN+와 디커플링(총 약 30 µF)을 직접 구동합니다. 데이터시트의 출력 커패시터 조건(1–50 µF, ESR 1.5 Ω 이하) 안이라 안정합니다. C_RR1에는 R_RR1 1 Ω을 직렬로 넣어 데이터시트가 잡음 최소화용으로 권장하는 ESR 1–1.5 Ω을 맞췄습니다(옵션, 0 Ω으로 바꿔도 안정). ADC 핀 옆 10 µF + 0.1 µF는 직렬 저항 없이 바로 붙입니다.', 1500)}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">레지스터 설정 (두 칩 같음)</h2>
<div class="tw"><table>
<thead><tr><th>레지스터</th><th>값</th><th>의미</th></tr></thead>
<tbody>
<tr><td>CONFIG1</td><td>0x1C</td><td>OSR 4096</td></tr>
<tr><td>CONFIG2</td><td>0x8F</td><td>BOOST ×1, GAIN ×1, AZ_MUX = 1 (자동 영점)</td></tr>
<tr><td>CONFIG3</td><td>0xF0</td><td>연속 변환, 24비트 + 채널 ID 포함 32비트 데이터 형식, CRC·보정 레지스터 사용 안 함</td></tr>
<tr><td>IRQ</td><td>0x06</td><td>IRQ_MODE = 01 (IRQ 출력, 푸시풀), 빠른 명령 허용</td></tr>
<tr><td>SCAN</td><td>0x600F00</td><td>차동 CH0-1, CH2-3, CH4-5, CH6-7, 채널 간 지연 설정</td></tr>
<tr><td>TIMER</td><td>0x000000</td><td>스캔 사이 대기 없음</td></tr>
<tr class="rec"><td>CONFIG0 (마지막에 씀)</td><td>0x63</td><td>VREF_SEL = 0(외부 기준), CLK_SEL = 10(내부 RC), ADC_MODE = 11(변환 시작)</td></tr>
</tbody></table></div>
<p class="cap">내부 RC 클록은 3.3–6.6 MHz(±30 %)라 변환 속도도 그만큼 흔들리지만 정확도에는 영향이 없습니다. OSR 4096 + AZ_MUX에서 채널당 약 30 Hz(4쌍 순회)입니다. OSR 1024는 약 75 Hz, 16384는 약 9 Hz입니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">정확도 예산 (부하 전압 기준, ÷2 포함)</h2>
<div class="tw"><table>
<thead><tr><th>항목</th><th>값</th><th>처리</th></tr></thead>
<tbody>
<tr><td>잡음 (OSR 4096, 이득 ×1)</td><td class="n">2.98 µVrms → 6.0 µVrms</td><td>여러 번 평균하면 더 줄어듦</td></tr>
<tr><td>오프셋 (AZ_MUX)</td><td class="n">±(0.05 + 0.8) µV → 약 ±2 µV</td><td>드리프트 16 nV/°C 이하</td></tr>
<tr><td>이득 오차</td><td class="n">±3 %</td><td>출하 2점 보정으로 제거 (필수)</td></tr>
<tr><td>이득 드리프트</td><td class="n">최대 2 ppm/°C → 5 V에서 10 µV/°C</td><td>REF5030IDR 최대 3 ppm/°C와 합쳐 최대 약 25 µV/°C</td></tr>
<tr><td>INL</td><td class="n">±7 ppm FSR → 약 ±84 µV</td><td>필요하면 다점 보정</td></tr>
<tr><td>입력 RC의 평균 전류 강하 (R_AP + R_AN = 200 Ω, ADC 입력 260 kΩ)</td><td class="n">약 −770 ppm → 5 V에서 약 −3.8 mV 고정</td><td>2점 보정에서 제거. 내부 RC 클록이 1 % 움직이면 약 38 µV 변함</td></tr>
<tr><td>RN_RB 두 다리 불일치</td><td class="n">비 0.05 % → 약 0.5 mV 고정</td><td>2점 보정에서 제거, 트래킹 5 ppm/°C</td></tr>
</tbody></table></div>
<p class="cap">보정 뒤 ±25 °C 변화에서도 리드백 오차는 수백 µV 이하로, 1 mV 출력 정확도를 검증하기에 충분합니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어에서 비교할 값</h2>
<p class="lead">V_SET = 1.25 × V_DAC(코드에서 계산), V_LOAD = 2 × MCP3564R 차동값(CHn 쌍), V_P = STM32 ADC × 2.5, I = I_MON ÷ 10 V/A. 출력을 바꾼 뒤에는 C_RB 정착(약 15 ms)을 기다려, 20 ms 뒤에 시작한 변환부터 비교합니다.</p>
<div class="tw"><table>
<thead><tr><th>비교</th><th>정상</th><th>벗어나면</th></tr></thead>
<tbody>
<tr><td>V_LOAD − V_SET</td><td>±1 mV 이내 (전류 제한이 아닐 때)</td><td>INA188·감지 경로 오차 또는 드리프트 → 재보정 경고</td></tr>
<tr><td>I ≥ 제한 목표 × 0.973 − 2.4 mA</td><td>–</td><td>전류 제한 중. 이때는 V_LOAD &lt; V_SET가 정상. 제한 목표는 펌웨어가 V_ADJ로 쓴 값(I_LIM = (2.511 V − V_ADJ) / 10 Ω, 최대 251 mA, 온도에 따라 낮아짐; <code>firmware/thermal_vlim.md</code>의 <code>i_target</code>), 0.973과 2.4 mA는 회로 오차(상대 ±2.7 %, 절대 ±2.4 mA: <code>I_ERR_REL</code>, <code>I_ERR_ABS</code>)</td></tr>
<tr><td>(V_P − V_LOAD) ÷ I = 배선 저항</td><td>처음 연결 때 학습한 값 ± 여유</td><td>크게 늘면 접촉 불량·F1 가열. F1 저항 수준까지 줄면 감지선 끊김(루프가 R_SL을 통해 보드 쪽 전압을 보고 있음)</td></tr>
<tr><td>V_LOAD ≈ 0, I ≈ 제한값</td><td>–</td><td>출력 단락</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">보정 절차</h2>
<div class="grid">
<div class="card"><h2>출하 보정 (채널마다)</h2><ul>
<li>부하 단자에 6½자리 DMM을 물립니다.</li>
<li>두 점(예: 0.5 V, 4.5 V)을 출력하고 DMM 값과 MCP3564R 값(× 2)으로 리드백 이득·오프셋을 구해 MCU 플래시에 저장합니다. MCP3564R 이득 오차가 ±3 %라 이 단계는 빠뜨리면 안 됩니다.</li>
<li>같은 데이터로 DAC 코드 보정값도 만들어 설정 정확도를 맞춥니다.</li>
</ul></div>
<div class="card"><h2>운전 중</h2><ul>
<li>보정된 V_LOAD로 DAC 코드를 천천히 다듬습니다 (몇 초 주기, 한 번에 1 LSB 이하).</li>
<li>V_LOAD − V_SET 이 계속 커지면 재보정 알림을 띄웁니다.</li>
<li>재보정 주기는 1년 또는 사용 온도 범위가 바뀔 때입니다.</li>
</ul></div>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM</h2>
<p class="lead">엑셀 BOM(정밀출력보드_BOM.xlsx)의 BOM 시트에 반영했고, 변경 기록은 "리드백 변경 내역" 시트에 있습니다.</p>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:0 0 8px">리드백 부품 (보드당 {add_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품 / 품번</th><th>값 · 사양</th><th>채널당</th><th>보드당</th><th>비고</th><th>확인</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:22px 0 8px">빠진 부품 (이전 ADS1258안, 보드당 {del_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품</th><th>값</th><th>채널당</th><th>보드당</th></tr></thead>
<tbody>{drows}</tbody></table></div>
<p class="cap">추가 전류는 MCP3564R 2개, OPA2333 8개, OPA388, REF5030을 합쳐 +5V_A·+9V_A에서 수 mA 수준이라 전원 예산에 영향이 거의 없습니다. STM32 ADC 입력은 I_MON 8개와 V_P_MON 8개, 모두 16개가 필요하고, MCU 핀은 ADC_CSA·ADC_CSB·ADC_IRQA·ADC_IRQB(EXTI)가 늘어납니다. ADS1258안의 ADC_START·DRDY·PWDN·RST와 +3V3_D 디지털 전원 연결은 없어졌습니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>Microchip 데이터시트(DS20006391C)로 확인해 반영한 것</h2><ul>
<li>핀 20개 전체(TSSOP-20): 1 AVDD, 2 AGND, 3 REFIN−, 4 REFIN+/OUT, 5–12 CH0–CH7, 13 CS, 14 SCK, 15 SDI, 16 SDO, 17 IRQ/MDAT, 18 MCLK, 19 DGND, 20 DVDD.</li>
<li>입력 임피던스: 이득 ×1에서 차동 260 kΩ(스위치드 커패시터) → 100 kΩ 네트워크 뒤에 버퍼 필요.</li>
<li>입력 범위: AGND − 0.1 V ~ AVDD + 0.1 V. 기준 범위: 0.6 V ~ AVDD (REF5030 3.0 V 사용).</li>
<li>잡음(이득 ×1): OSR 1024 5.40 µVrms, 4096 2.98 µVrms, 16384 1.50 µVrms.</li>
<li>클록: 내부 RC 3.3–6.6 MHz, DMCLK = MCLK/4, 변환 시간 OSR 4096에서 5120/DMCLK, AZ_MUX 켜면 두 배.</li>
</ul></div>
<div class="card" style="margin-top:16px"><h2>REF5030 출력 용량 확인 (SBOS410)</h2><ul>
<li>데이터시트 조건: VOUT–GND 출력 커패시터 1–50 µF, ESR 1.5 Ω 이하. 잡음을 가장 낮추려면 ESR 1–1.5 Ω 권장(ESR이 너무 낮으면 이득 피킹).</li>
<li>REF_ADC 합계: C_RR1 10 µF + C_RR2 0.1 µF + ADC마다 C_RFB 10 µF + C_RF 0.1 µF → 약 30.3 µF. 허용오차 +20 %여도 약 36 µF로 50 µF 아래이고, DC 바이어스로 실제 용량은 더 작습니다.</li>
<li>DC 부하는 RB_BIAS 분압기(25 kΩ, 약 120 µA)와 REFIN+ 입력 전류뿐이라 출력 정격 ±10 mA에 비해 작습니다.</li>
<li>기동: 30 µF를 단락 전류 약 25 mA로 3 V까지 충전하면 약 4 ms. 전원 투입 후 10 ms 이상 기다렸다가 ADC를 설정합니다.</li>
<li>R_RR1 1 Ω은 C_RR1에만 직렬(신호 경로 아님). 0 Ω으로 바꿔도 ESR 조건을 만족해 안정합니다.</li></ul></div>
<div class="card" style="margin-top:16px"><h2>R_AP/R_AN 100 Ω · C_AD 10 nF 정착 확인 (DS20006391C 표 1-1, 5.2절, 표 5-16)</h2><ul>
<li><b>입력 RC:</b> 차동 시정수 (100 + 100) Ω × 10 nF = 2 µs. 24비트 정착(약 17τ)도 34 µs로, 변환 한 번(OSR 4096 + AZ_MUX, 약 8 ms)에 비해 무시할 수 있습니다.</li>
<li><b>실제 정착을 정하는 곳은 앞단 C_RB:</b> RN_RB 다리마다 테브난 50 kΩ → 차동 100 kΩ × 10 nF = 1 ms. 부하 기준 1 µV 이내까지 약 15 ms. 출력을 바꾼 뒤 20 ms가 지나 시작한 변환부터 씁니다(스캔 한 바퀴 약 33 ms이므로 변경 후 두 번째 스캔 결과).</li>
<li><b>SCAN 채널 전환:</b> 채널마다 버퍼·RC가 따로 있어 C_AD는 항상 자기 채널 전압으로 충전되어 있습니다. MUX 전환 때 외부 RC가 다시 정착할 필요가 없고, DLY = 011(32 DMCLK, 약 20–40 µs)이면 충분합니다.</li>
<li><b>평균 입력 전류:</b> 입력 임피던스 260 kΩ(이득 ×1, AMCLK 4.9152 MHz, 1/AMCLK에 비례)는 등가 샘플링 커패시터 약 3 pF에 해당합니다. 샘플 간격(약 0.8 µs)이 RC 시정수보다 짧아 고정 전압 강하로 나타나고, 이득 오차 = 200 Ω / 260 kΩ ≈ −770 ppm(내부 RC 3.3–6.6 MHz 범위에서 약 −520 ~ −1030 ppm)입니다. 출력에 비례하고 AZ_MUX로 오프셋은 생기지 않아 2점 보정으로 없어집니다.</li>
<li><b>남는 드리프트:</b> 내부 RC 온도 드리프트는 데이터시트에 규격이 없습니다. MCLK 1 % 변화 → 약 7.7 ppm → 5 V에서 약 38 µV. 더 줄이려면 MCU에서 고정 MCLK를 넣습니다(CLK_SEL = 00, ADC_MCLKA/B 핀, MCU 타이머 출력 1개).</li>
<li><b>값:</b> 데이터시트 권장(작은 R, 큰 C)과 맞아 100 Ω / 10 nF를 유지합니다. 49.9 Ω으로 줄이면 오차가 절반이 되지만 OPA2333 위상 여유가 줄어듭니다.</li></ul></div>
<div class="card" style="margin-top:16px"><h2>남은 확인</h2><ul>
<li>R_AP/R_AN을 100 Ω보다 줄이려면 OPA2333이 10 nF를 구동할 때의 위상 여유를 SPICE 모델로 확인</li>
<li>RN_RB 정합 네트워크 품번·패키지</li></ul></div>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
exec(open('desk_readback.py').read())
open(sys.argv[1], 'w').write(html)
