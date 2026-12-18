import sys
css = open('css.txt').read()
figA = open('figA.svg').read(); figB = open('figB.svg').read()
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
.cap{font-size:14px;color:var(--mut);margin-top:8px;max-width:110ch}
.fig{margin-bottom:30px}
.fig h3{font:600 18px/1.3 "Space Grotesk",Inter,sans-serif;margin:0 0 8px}
.chk{color:var(--rail);font-weight:600}
'''
def fig(i, title, svg, cap, w):
    return f'''<div class="fig"><h3>{title}</h3><div class="bar"><button type="button" class="zb" data-f="f{i}" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="f{i}">{svg}</div><p class="cap">{cap}</p></div>'''

PERCH = [  # ref, part, spec, per ch, note, check
 ('RN_RB (R507–R510)', '4소자 정합 박막 저항 네트워크 (예: Vishay ORNTA1003AT1)', '100 kΩ × 4, 비 0.05 %, 트래킹 5 ppm/°C', 1, 'S+/S−를 RB_BIAS 주위로 ÷2, 패키지·품번 확인', 'Y'),
 ('C_RB', 'MLCC C0G 0603 50 V', '10 nF', 1, 'RB_P–RB_N 차동 필터 (약 160 Hz), ADC 핀 쪽', ''),
 ('R_MON1 (R505)', '박막 저항 0603', '15 kΩ 0.1% 25 ppm/°C', 1, '기존 10 kΩ 미실장 → 값 변경·실장', ''),
 ('R_MON2 (R506)', '박막 저항 0603', '10 kΩ 0.1% 25 ppm/°C', 1, '기존 20 kΩ 미실장 → 값 변경·실장 (÷2.5)', ''),
 ('C_MON', 'MLCC C0G 0603', '10 nF', 1, 'V_P_MON → STM32 ADC 샘플링 전하 공급', ''),
]
COMMON = [
 ('U_ADC', 'TI ADS1258IRTCR', '24비트 ΔΣ ADC, 16 입력 = 8 고정 차동 쌍, VQFN-48', 1, 'AD4115(구매 어려움) 대체. 노출 패드는 AVSS', ''),
 ('U_BP, U_BN', 'TI OPA388IDR', '제로 드리프트 RRIO 연산증폭기', 2, 'MUXOUT → ADCIN 버퍼', ''),
 ('R_AP, R_AN', '저항 0603 1%', '49.9 Ω', 2, 'ADCIN 직렬, 값은 데이터시트 권장값으로', 'Y'),
 ('C_AD', 'MLCC C0G 0603', '10 nF', 1, 'ADCINP–ADCINN (데이터시트: 1 nF 이상)', ''),
 ('U_RREF', 'TI REF5040IDR', '4.096 V, 3 ppm/°C', 1, '리드백 전용 기준 (DAC 기준과 독립)', ''),
 ('C_RI, C_RN', 'MLCC X7R 0603', '1 µF', 2, 'U_RREF VIN, NR', ''),
 ('C_RR1, C_RR2', 'MLCC X7R', '10 µF, 0.1 µF', 2, 'REF_RB, VREFP 핀 옆', ''),
 ('R_BS1, R_BS2', '박막 저항 0603', '10 kΩ 0.1%', 2, 'REF_RB ÷ 2 → 2.048 V', ''),
 ('U_BIAS', 'TI OPA388IDR', '제로 드리프트 RRIO 연산증폭기', 1, 'RB_BIAS 버퍼', ''),
 ('C_BIAS', 'MLCC X7R 0603', '1 µF', 1, 'RB_BIAS', ''),
 ('Y_ADC', '32.768 kHz 수정 (예: ECS-.327-12.5-17-TR, Epson FC-135)', '병렬 공진, CL 12.5 pF, ESR 35 kΩ 이하', 1, '내부 PLL로 fCLK 15.729 MHz. XTAL1/2 핀 바로 옆', ''),
 ('C_X1, C_X2', 'MLCC C0G 0402', '4.7 pF', 2, '수정 부하 용량 (데이터시트 그림 39)', ''),
 ('C_PLL', 'MLCC C0G 0603', '22 nF', 1, 'PLLCAP → AVSS', ''),
 ('C_AV1, C_AV2', 'MLCC X7R', '10 µF, 0.1 µF', 2, 'AVDD (+5V_A)', ''),
 ('C_DV1, C_DV2', 'MLCC X7R', '0.1 µF, 1 µF', 2, 'DVDD (+3V3_D)', ''),
 ('C(U_BP), C(U_BN), C(U_BIAS)', 'MLCC X7R 0402', '0.1 µF', 3, '연산증폭기 V+', ''),
 ('R_PD, R_RS', '저항 0402 1%', '10 kΩ', 2, 'PWDN·RESET 풀업', ''),
]
DEL = [
 ('U_ADC', 'TI ADS1262', '32비트 ΔΣ ADC', 0, 1), ('R_D1', '매칭 저항 네트워크 0.1%', '15 kΩ', 1, 0), ('R_D2', '매칭 저항 네트워크 0.1%', '10 kΩ', 1, 0),
 ('R_F (ADC)', '저항 0603', '1 kΩ 1%', 1, 0), ('C_F (ADC)', 'MLCC C0G', '47 nF', 1, 0), ('C_REF', 'MLCC', 'REFOUT', 0, 1),
 ('C_AVDD, C_AVDD2', 'MLCC X7R', '10 µF, 0.1 µF', 0, 2), ('C_DVDD, C_DVDD2', 'MLCC X7R', '1 µF, 0.1 µF', 0, 2),
]
rows = '<tr class="grp"><td colspan="7">채널마다 (× 8)</td></tr>'
for r, p, s, n, note, c in PERCH:
    rows += f'<tr><td><b>{r}</b></td><td>{p}</td><td>{s}</td><td class="n">{n}</td><td class="n">{n*8}</td><td>{note}</td><td>{"<span class=chk>확인</span>" if c else ""}</td></tr>'
rows += '<tr class="grp"><td colspan="7">보드 공용 (× 1)</td></tr>'
for r, p, s, n, note, c in COMMON:
    rows += f'<tr><td><b>{r}</b></td><td>{p}</td><td>{s}</td><td class="n">–</td><td class="n">{n}</td><td>{note}</td><td>{"<span class=chk>확인</span>" if c else ""}</td></tr>'
add_total = sum(n*8 for *_, n, _a, _b in [(0,0,0,x[3],0,0) for x in PERCH]) + sum(x[3] for x in COMMON)
drows = ''
for r, p, s, pc, cm in DEL:
    drows += f'<tr class="del"><td>{r}</td><td>{p}</td><td>{s}</td><td class="n">{pc or "–"}</td><td class="n">{pc*8+cm}</td></tr>'
del_total = sum(pc*8+cm for *_, pc, cm in DEL)

html = f'''<title>출력 전압 리드백 방안</title>
<meta name="claude:search" content="How to measure the delivered output voltage of an 8-channel precision 0-5 V BMS cell simulator board: comparison of reading the INA188 loop feedback, reading the 4-wire sense terminals directly with an independent ADC, and the board-side force voltage. Recommends a TI ADS1258 readback ADC (8 fixed differential pairs, external buffers, independent 4.096 V reference) fed from J1 S+/S- through a matched divide-by-2 network, with schematics, firmware diagnostics, calibration steps and a BOM of added and removed parts.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}{extra}</style>
<header class="band">
<h1>출력 전압 리드백 방안</h1>
<p>부하에 실제로 걸린 출력 전압을 보드가 스스로 재는 방법을 비교하고, 권장안의 회로도와 BOM을 정리했습니다. 기준은 채널 1 통합 회로도의 부품 이름입니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>결론: 센싱 라인을 읽는 것이 맞습니다. 다만 지금처럼 INA188 출력(V_SENSE)을 읽으면 안 되고, J1의 S+와 S−를 루프와 별개인 ADC로 직접 읽어야 합니다.</b>
<ol>
<li>V_SENSE는 루프가 1.25 × V_DAC로 맞춰 놓은 노드라, 거기를 재면 항상 "설정값과 같다"고 나옵니다. INA188의 오프셋·이득 오차나 감지 경로 이상은 보이지 않습니다.</li>
<li>권장안은 J1 S+/S−를 정합 저항 네트워크(100 kΩ × 4)로 RB_BIAS 2.048 V 주위에서 ÷2 한 뒤 <b>TI ADS1258</b>(16 입력 = 8 고정 차동 쌍)로 읽는 것입니다. 처음에는 AD4115를 골랐지만 구매가 어려워 ADS1258로 바꿨습니다. ADS1258은 입력이 0–5 V 레일 안이어야 해서 ÷2 네트워크, MUXOUT 버퍼 2개, 독립 기준 REF5040, RB_BIAS 버퍼가 추가됩니다.</li>
<li>보드 쪽 출력 전압 V_P(R_MON 분압, 현재 미실장)는 값만 바꿔 실장해 STM32 ADC로 읽습니다. 부하 전압과의 차이로 케이블 저항과 감지선 끊김을 알아냅니다.</li>
</ol>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">어디를 재느냐에 따른 비교</h2>
<p class="lead">출력 경로에서 전압을 잴 수 있는 곳은 네 군데입니다. 무엇을 재고 무엇을 못 보는지가 다릅니다.</p>
<div class="tw"><table>
<thead><tr><th>측정 지점</th><th>실제로 재는 값</th><th>잡아낼 수 있는 것</th><th>보이지 않는 것</th><th>쓰임</th></tr></thead>
<tbody>
<tr><td><b>V_SENSE</b><br>(INA188 출력, 현재 시트 3-2)</td><td>루프가 맞춘 피드백 값</td><td>DAC·루프가 돌고 있는지</td><td>INA188 오프셋·이득 오차와 드리프트, R_S·클램프 누설, 감지선 끊김. 모두 측정값에 같이 실려 "정상"으로 보임</td><td>루프 동작 확인 정도</td></tr>
<tr class="rec"><td><b>S+ − S− 직접</b><span class="tag">권장</span><br>(J1 감지 단자)</td><td>부하 단자 전압</td><td>INA188을 포함한 루프 전체의 최종 오차, 전류 제한 동작</td><td>R_SL 경로로 돌아가는 감지선 끊김은 V_P와 비교해야 보임</td><td>정밀 리드백·기록·느린 자체 보정</td></tr>
<tr><td><b>V_P</b><br>(NODE_P, R_MON 분압)</td><td>보드 쪽 출력 전압</td><td>출력단 동작, 케이블·F1 전압강하 (V_LOAD와의 차)</td><td>부하 전압 자체 (케이블 강하가 섞임)</td><td>배선 진단, 빠른 이상 감지</td></tr>
<tr><td><b>외부 DMM</b></td><td>부하 단자 전압</td><td>모든 오차 (기준값)</td><td>상시 측정 불가</td><td>출하·주기 보정</td></tr>
</tbody></table></div>
<p class="cap">예를 들어 INA188의 이득 오차가 0.02 %라면 5 V 출력에서 부하 전압은 1 mV 어긋나지만, V_SENSE를 읽는 ADC는 0 mV 오차로 보고합니다. 1 mV 정확도를 검증하려면 루프 바깥에서 재야 합니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">독립 측정용 ADC 선택</h2>
<p class="lead">S+는 최대 약 5.1 V, S−는 0 V 근처라 차동 입력이 8쌍(16핀) 필요합니다.</p>
<div class="tw"><table>
<thead><tr><th>구성</th><th>장점</th><th>단점</th></tr></thead>
<tbody>
<tr class="rec"><td><b>ADS1258 × 1 + ÷2 네트워크</b><span class="tag">채택</span></td><td>TI 부품, 8 고정 차동 쌍이라 칩 하나로 8채널. MUXOUT–ADCIN 사이 외부 버퍼로 분압 저항의 소스 임피던스 영향 제거. 기준을 DAC와 독립(REF5040)으로 둬 기준 오차도 잡아냄. 감지선 부하 약 15 µA (0.5 Ω에서 8 µV)</td><td>입력이 AVSS–AVDD(0–5 V) 안이어야 해서 ÷2 네트워크·바이어스·버퍼가 필요. 네트워크 두 다리 비 불일치(0.05 %)는 약 0.5 mV 고정 오프셋으로 2점 보정에서 제거. 이득 오차·드리프트는 데이터시트 확인</td></tr>
<tr><td>AD4115 × 1</td><td>±10 V 입력 분압기 내장, 8 차동 쌍, 부품 최소</td><td>ADI 부품 구매가 어려움 (처음 권장안, 대체됨)</td></tr>
<tr><td>ADS125H18 × 1</td><td>TI, ±10 V 입력, 8 차동 쌍 (AD4115와 같은 구조)</td><td>2025년 12월 출시 신제품이라 재고·납기 불확실</td></tr>
<tr><td>ADS1262 × 2 + 분압기 16쌍</td><td>ADC 자체는 매우 정밀</td><td>ADS1262 입력이 10개라 2개 필요. 두 다리 분압기를 매칭해야 하고, 분압기 전류가 감지선으로 흐름</td></tr>
<tr><td>ADS1262 + 차동 멀티플렉서</td><td>ADC 1개</td><td>멀티플렉서 누설·전하 주입, 채널 전환 후 안정 시간이 김</td></tr>
<tr><td>STM32H7 내장 ADC만</td><td>추가 부품 없음</td><td>수 mV 오차 → 1 mV 검증 불가. 감시용으로만</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">파란색이 새로 넣거나 값을 바꾸는 부품입니다. 나머지(빨간색)는 기존 시트 3·3-1 부품입니다.</p>
{fig(1, '그림 1 · 채널 1 리드백 탭 (8채널 동일)', figA, 'S+/S−는 J1 바로 안쪽(SNS_P/SNS_N)에서 따서 기존 R_S → INA188 경로와 나란히 ADS1258로 보냅니다. RN_RB 네 소자는 한 패키지의 정합 네트워크라 두 다리 비가 같이 움직입니다. RB_P − RB_N = (S+ − S−) ÷ 2이고, RB_BIAS(2.048 V)는 두 다리에 똑같이 더해지는 공통 모드라 값이 조금 달라도 결과에 들어가지 않습니다. RB_P는 약 1.0–3.6 V로 ADS1258 입력 범위 안에 있습니다. 네트워크 전류(약 15 µA)가 감지선 저항 0.1–0.5 Ω에 흘러도 오차는 8 µV 이하입니다. V_P 분압을 15 k/10 k(÷2.5)로 바꾸는 것은 출력 5.3 V일 때도 STM32 ADC 범위(3.3 V) 안에 들게 하기 위해서입니다.', 1480)}
{fig(2, '그림 2 · ADS1258 8채널 리드백 ADC (시트 3-2)', figB, 'RB_P_CHn/RB_N_CHn은 그림 1의 C_RB 양단입니다. ADS1258은 DIFF0 = AIN0 − AIN1 … DIFF7 = AIN14 − AIN15의 고정 차동 쌍을 자동 스캔합니다. 멀티플렉서 출력(MUXOUTP/N)을 OPA388 팔로어로 버퍼해 ADCINP/N에 넣으므로 100 kΩ 네트워크의 소스 임피던스가 변환 정확도에 영향을 주지 않습니다. 기준은 DAC 기준(U4)과 별개인 REF5040(U_RREF)이고, 같은 기준을 ÷2 해 RB_BIAS를 만듭니다. 클럭은 32.768 kHz 수정과 내부 PLL로 만듭니다(fCLK 15.729 MHz, CLKSEL = Low). DRDY는 MCU 외부 인터럽트로 받습니다. AVSS·DGND는 ADC 아래 AGND 플레인에 연결합니다.', 1520)}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어에서 비교할 값</h2>
<p class="lead">V_SET = 1.25 × V_DAC(코드에서 계산), V_LOAD = 2 × ADS1258 DIFFn, V_P = STM32 ADC × 2.5, I = I_MON ÷ 10 V/A.</p>
<div class="tw"><table>
<thead><tr><th>비교</th><th>정상</th><th>벗어나면</th></tr></thead>
<tbody>
<tr><td>V_LOAD − V_SET</td><td>±1 mV 이내 (전류 제한이 아닐 때)</td><td>INA188·감지 경로 오차 또는 드리프트 → 재보정 경고</td></tr>
<tr><td>I_MON ≥ 2.4 V (약 240 mA)</td><td>–</td><td>전류 제한 중. 이때는 V_LOAD &lt; V_SET가 정상</td></tr>
<tr><td>(V_P − V_LOAD) ÷ I = 배선 저항</td><td>처음 연결 때 학습한 값 ± 여유</td><td>크게 늘면 접촉 불량·F1 가열. F1 저항 수준까지 줄면 감지선 끊김(루프가 R_SL을 통해 보드 쪽 전압을 보고 있음)</td></tr>
<tr><td>V_LOAD ≈ 0, I ≈ 제한값</td><td>–</td><td>출력 단락</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">보정 절차</h2>
<div class="grid">
<div class="card"><h2>출하 보정 (채널마다)</h2><ul>
<li>부하 단자에 6½자리 DMM을 물립니다.</li>
<li>두 점(예: 0.5 V, 4.5 V)을 출력하고 DMM 값과 ADS1258 값(× 2)으로 리드백 이득·오프셋을 구해 MCU 플래시에 저장합니다.</li>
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
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:0 0 8px">추가·변경 (보드당 {add_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품 / 품번</th><th>값 · 사양</th><th>채널당</th><th>보드당</th><th>비고</th><th>확인</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:22px 0 8px">삭제 (원래 설계의 시트 3-2, 보드당 {del_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품</th><th>값</th><th>채널당</th><th>보드당</th></tr></thead>
<tbody>{drows}</tbody></table></div>
<p class="cap">+3V3_D(시트 5-5)의 10 µF는 ADS1258 DVDD 벌크로 그대로 씁니다. 추가 전류는 ADS1258·OPA388 3개·REF5040을 합쳐 +5V_A·+9V_A에서 수 mA 수준이라 전원 예산에 영향이 거의 없습니다(데이터시트로 확인). STM32 ADC 입력은 I_MON 8개와 V_P_MON 8개, 모두 16개가 필요하고, MCU 핀은 ADC_START·ADC_DRDY(EXTI)·ADC_PWDN·ADC_RST가 늘어납니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>TI 데이터시트(SBAS297G)로 확인해 반영한 것</h2><ul>
<li>핀 48개 전체와 노출 패드: 패드는 내부에서 AVSS에 연결되어 있고 AVSS(AGND)에 납땜합니다. KiCad 심볼에서 49번 핀입니다.</li>
<li>클럭: CLKSEL = Low이면 32.768 kHz 수정(병렬 공진, CL 12.5 pF, ESR 35 kΩ 이하)과 PLL로 15.729 MHz를 만듭니다. 부하 커패시터는 4.7 pF 두 개, PLLCAP는 22 nF를 AVSS로. CLKIO는 기본으로 15.729 MHz를 내보내므로, 쓰지 않으면 CLKENB 비트를 꺼서 전력과 잡음을 줄입니다.</li>
<li>입력: MUXOUT–ADCIN 사이는 버퍼로 차동 구동을 권장하고, ADC 입력 양단에 1 nF 이상을 둡니다(C_AD 10 nF). 채널 전환 후 정착은 CONFIG1의 DLY 비트(스위치 지연)로 맞춥니다.</li>
<li>기준: VREFP–VREFN 양단에 10 µF + 0.1 µF(C_RR1, C_RR2), 저임피던스 구동. 정격 성능에는 기준 광대역 잡음 3 µVrms 미만이 필요해, REF5040 잡음이 이보다 크면 RC 필터를 추가해야 합니다.</li>
<li>입력 절대 최대: AVSS − 0.3 V ~ AVDD + 0.3 V, 입력 전류 10 mA(연속). 100 kΩ 네트워크가 감지선 과전압 때 전류를 충분히 제한합니다.</li>
</ul></div>
<div class="card" style="margin-top:16px"><h2>남은 확인</h2><ul>
<li>REF5040 광대역 잡음과 기준 필터 필요 여부, 데이터율별 노이즈(÷2 후 기준이므로 입력 환산 수십 µV 이하가 목표)</li>
<li>디지털 선 50 Ω 직렬 저항(구동 쪽에 배치) 권장: MCU 쪽 SPI·START에 넣을지 배치 때 결정</li>
<li>RN_RB 정합 네트워크 품번·패키지, OPA388 핀 배치(OPA189와 같은 SOIC-8로 그림)</ul></div>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
