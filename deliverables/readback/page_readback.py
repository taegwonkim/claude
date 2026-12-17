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
 ('R_RB1, R_RB2', '박막 저항 0603 (예: Panasonic ERA-3AEB102V)', '1 kΩ 0.1% 25 ppm/°C', 2, 'J1 S+/S− → AD4115 VIN, 두 다리 같은 로트', ''),
 ('C_RB', 'MLCC C0G 0603 50 V', '10 nF', 1, 'RB_P–RB_N 차동 필터 (약 8 kHz), ADC 핀 옆', ''),
 ('R_MON1 (R505)', '박막 저항 0603', '15 kΩ 0.1% 25 ppm/°C', 1, '기존 10 kΩ 미실장 → 값 변경·실장', ''),
 ('R_MON2 (R506)', '박막 저항 0603', '10 kΩ 0.1% 25 ppm/°C', 1, '기존 20 kΩ 미실장 → 값 변경·실장 (÷2.5)', ''),
 ('C_MON', 'MLCC C0G 0603', '10 nF', 1, 'V_P_MON → STM32 ADC 샘플링 전하 공급', ''),
]
COMMON = [
 ('U_ADC', 'Analog Devices AD4115BCPZ', '24비트 ΔΣ ADC, ±10 V 입력 8 차동 쌍, LFCSP-40', 1, 'ADS1262 대체', 'Y'),
 ('C_AV1', 'MLCC X7R 0805 10 V', '10 µF', 1, 'AVDD (+5V_A)', ''),
 ('C_AV2', 'MLCC X7R 0402', '0.1 µF', 1, 'AVDD 핀 옆', ''),
 ('C_IO1', 'MLCC X7R 0402', '0.1 µF', 1, 'IOVDD (+3V3_D) 핀 옆', ''),
 ('C_IO2', 'MLCC X7R 0603', '1 µF', 1, 'IOVDD', ''),
 ('C_RO', 'MLCC X7R 0402', '0.1 µF', 1, 'REFOUT', 'Y'),
 ('C_RA', 'MLCC X7R 0603', '1 µF', 1, 'REGCAPA', 'Y'),
 ('C_RD', 'MLCC X7R 0603', '1 µF', 1, 'REGCAPD', 'Y'),
 ('R_SY', '저항 0402 1%', '10 kΩ', 1, 'SYNC 풀업', ''),
 ('R_ER', '저항 0402 1%', '10 kΩ', 1, 'ERROR 풀업', ''),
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
<meta name="claude:search" content="How to measure the delivered output voltage of an 8-channel precision 0-5 V BMS cell simulator board: comparison of reading the INA188 loop feedback, reading the 4-wire sense terminals directly with an independent ADC, and the board-side force voltage. Recommends an AD4115 8-differential-pair readback ADC tapped at J1 S+/S-, with schematics, firmware diagnostics, calibration steps and a BOM of added and removed parts.">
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
<li>권장안은 J1 S+/S−에서 1 kΩ 두 개로 갈라 <b>AD4115</b>(±10 V 입력 8 차동 쌍, 분압기 내장)로 읽는 것입니다. 8채널을 칩 하나로 차동 측정할 수 있어 기존 ADS1262와 채널별 분압·필터 부품 32개를 대신합니다.</li>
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
<tr class="rec"><td><b>AD4115 × 1</b><span class="tag">권장</span></td><td>±10 V 입력 분압기 내장, 8 차동 쌍이라 채널마다 1 kΩ 2개와 10 nF 1개면 됨. 입력 임피던스 1 MΩ 이상이라 감지선에 거의 부담 없음 (5 µA)</td><td>초기 정확도 ±0.12 % → 채널별 2점 보정 필수. 드리프트는 전형 ±5 ppm/°C (5 V에서 10 °C당 약 0.25 mV)</td></tr>
<tr><td>ADS1262 × 2 + 분압기 16쌍</td><td>ADC 자체는 매우 정밀</td><td>ADS1262 입력이 10개라 2개 필요. 두 다리 분압기를 매칭해야 하고, 분압기 전류가 감지선으로 흐름</td></tr>
<tr><td>ADS1262 + 차동 멀티플렉서</td><td>ADC 1개</td><td>멀티플렉서 누설·전하 주입, 채널 전환 후 안정 시간이 김</td></tr>
<tr><td>STM32H7 내장 ADC만</td><td>추가 부품 없음</td><td>수 mV 오차 → 1 mV 검증 불가. 감시용으로만</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">파란색이 새로 넣거나 값을 바꾸는 부품입니다. 나머지(빨간색)는 기존 시트 3·3-1 부품입니다.</p>
{fig(1, '그림 1 · 채널 1 리드백 탭 (8채널 동일)', figA, 'S+/S−는 J1 바로 안쪽(SNS_P/SNS_N)에서 따서 기존 R_S → INA188 경로와 나란히 AD4115로 보냅니다. R_RB는 J1 쪽, C_RB는 ADC 핀 쪽에 둡니다. 탭 지점이 J1에 가까우므로 R_S·BAV199 클램프의 누설까지 포함한 부하 쪽 전압을 잽니다. AD4115 입력 전류(5 µA)가 감지선 저항 0.1–0.5 Ω에 흘러도 오차는 3 µV 이하입니다. V_P 분압을 15 k/10 k(÷2.5)로 바꾸는 것은 출력 5.3 V일 때도 STM32 ADC 범위(3.3 V) 안에 들게 하기 위해서입니다.', 1480)}
{fig(2, '그림 2 · AD4115 8채널 리드백 ADC (시트 3-2 개정안)', figB, 'RB_P_CHn/RB_N_CHn은 그림 1의 C_RB 양단입니다. 내부 2.5 V 기준과 내부 발진기를 씁니다. SPI는 DAC8830과 같은 버스를 써도 되지만 AD4115는 SPI 모드 3이므로 CS마다 모드를 바꾸고, 공유 버스에서는 DOUT/RDY 대신 상태 레지스터를 폴링합니다. AVSS·DGND는 ADC 아래 AGND 플레인에 연결합니다.', 1520)}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어에서 비교할 값</h2>
<p class="lead">V_SET = 1.25 × V_DAC(코드에서 계산), V_LOAD = AD4115, V_P = STM32 ADC × 2.5, I = I_MON ÷ 10 V/A.</p>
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
<li>두 점(예: 0.5 V, 4.5 V)을 출력하고 DMM 값과 AD4115 값으로 리드백 이득·오프셋을 구해 MCU 플래시에 저장합니다.</li>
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
<p class="lead">엑셀 BOM(정밀출력보드_BOM.xlsx)의 "리드백 개정안" 시트와 같은 내용입니다. 기존 BOM 시트는 아직 바꾸지 않았습니다.</p>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:0 0 8px">추가·변경 (보드당 {add_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품 / 품번</th><th>값 · 사양</th><th>채널당</th><th>보드당</th><th>비고</th><th>확인</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:22px 0 8px">삭제 (기존 시트 3-2, 보드당 {del_total}개)</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품</th><th>값</th><th>채널당</th><th>보드당</th></tr></thead>
<tbody>{drows}</tbody></table></div>
<p class="cap">+3V3_D(시트 5-5)의 10 µF는 ADS1262 DVDD 대신 AD4115 IOVDD 벌크로 그대로 씁니다. AD4115 전류는 약 10 mA로 ADS1262와 비슷해 전원 예산은 바뀌지 않습니다. STM32 ADC 입력은 I_MON 8개와 V_P_MON 8개, 모두 16개가 필요합니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>데이터시트로 확인할 것</h2><ul>
<li>AD4115 핀 번호, 차동 쌍 조합(VIN0/VIN1 …), REFOUT·REGCAPA·REGCAPD 커패시터 값, 내부 발진기 사용 시 XTAL 핀 처리</li>
<li>필터 설정별 노이즈와 8채널 스캔 시간 (1 mV 검증에는 수십 µV 이하가 목표)</li>
<li>VIN 입력 절대 최대 정격(±65 V)과 TPD1E10B06 클램프 전압 조합</li>
<li>KiCad 프로젝트, 통합 회로도, 패키지 페이지 시트 3-2에는 아직 반영하지 않았습니다.</li>
</ul></div>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
