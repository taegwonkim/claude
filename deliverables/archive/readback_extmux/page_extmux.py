import sys
css = open('css.txt').read()
figM = open('figM.svg').read()
extra = '''
.sch .pt.nw{stroke:var(--strip)} .sch .fillw.nw,.sch .pt.nw.fillw{fill:var(--strip)} .sch .ic.nw{stroke:var(--strip)}
.sch .tn.nw,.sch .ti.nw{fill:var(--strip)}
.frame.big svg{width:1520px}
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
.cap{font-size:14px;color:var(--mut);margin-top:8px;max-width:110ch}
.fig{margin-bottom:30px}
.fig h3{font:600 18px/1.3 "Space Grotesk",Inter,sans-serif;margin:0 0 8px}
.chk{color:var(--rail);font-weight:600}
ol.steps{margin:0;padding-left:22px;display:grid;gap:6px;max-width:100ch}
'''
ADD = [
 ('U_MP, U_MN', 'TI TMUX1108PWR (TSSOP-16)', '8:1 정밀 아날로그 MUX, 5 V 단일 전원, 저누설', 2, 'P쪽·N쪽 각 1개, 주소 A0–A2·EN 공유', 'Y'),
 ('U_ADC', 'TI ADS1259IPWR (TSSOP-20)', '단일 채널 24비트 ΔΣ ADC', 1, '예시 품번. 단일 변환(정착 데이터) 모드 사용', 'Y'),
 ('C_MP, C_MN', 'MLCC X7R 0402', '0.1 µF', 2, 'MUX VDD', ''),
]
KEEP = [
 ('RN_RB, C_RB (채널마다)', '100 kΩ × 4 정합 네트워크, 10 nF C0G', 'S+/S− ÷2, RB_BIAS 주위 — 그대로'),
 ('U_BP, U_BN', 'OPA388', 'MUXOUT 버퍼 → MUX 출력(D) 버퍼로 역할만 바뀜'),
 ('R_AP, R_AN, C_AD', '49.9 Ω, 10 nF C0G', 'ADC 입력 RC — 값은 새 ADC 데이터시트 권장값으로'),
 ('U_RREF, U_BIAS 등', 'REF5040, OPA388, 10 kΩ 0.1 % × 2', 'REF_RB 4.096 V, RB_BIAS 2.048 V — 그대로'),
 ('C_AV1/2, C_DV1/2', '10 µF·0.1 µF / 0.1 µF·1 µF', 'ADC 전원 디커플링 — 그대로'),
]
DEL = [
 ('U1301', 'TI ADS1258IRTCR', '16 입력 ΔΣ ADC, VQFN-48', 1),
 ('Y1301', '수정 진동자', '32.768 kHz', 1),
 ('C1306, C1307', 'MLCC C0G', '4.7 pF', 2),
 ('C1305', 'MLCC C0G', '22 nF (PLLCAP)', 1),
]
chk = lambda c: '<span class=chk>확인</span>' if c else ''
arows = ''.join(f'<tr><td><b>{r}</b></td><td>{p}</td><td>{s}</td><td class="n">{n}</td><td>{note}</td><td>{chk(c)}</td></tr>' for r, p, s, n, note, c in ADD)
krows = ''.join(f'<tr><td><b>{r}</b></td><td>{p}</td><td>{note}</td></tr>' for r, p, note in KEEP)
drows = ''.join(f'<tr class="del"><td>{r}</td><td>{p}</td><td>{s}</td><td class="n">{n}</td></tr>' for r, p, s, n in DEL)

html = f'''<title>외부 MUX 리드백 검토</title>
<meta name="claude:search" content="Feasibility study for reading back eight 4-wire sense channels of a precision 0-5 V BMS cell simulator with a single-channel 24-bit delta-sigma ADC and two external 8:1 analog multiplexers (TI TMUX1108) instead of the ADS1258 with internal mux: operation, error budget (leakage, charge injection, drain-capacitance charge sharing, settling), scan time, comparison with the ADS1258 design, schematic and BOM delta.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}{extra}</style>
<header class="band">
<h1>단일 ADC + 외부 MUX 리드백 검토</h1>
<p>8채널 부하 전압 리드백을 ADS1258(내부 MUX) 대신 외부 아날로그 MUX 2개와 단일 채널 ADC로 할 수 있는지 검토했습니다. 채널마다 있는 ÷2 네트워크(RN_RB, C_RB)와 기준(REF_RB, RB_BIAS)은 검토 당시 설계와 같습니다. 이 안은 채택하지 않아 KiCad·통합 회로도에는 반영하지 않았습니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>검토 기록: 이 안은 채택하지 않았고, 비교 기준인 ADS1258도 지금 설계가 아닙니다.</b>
<ol>
<li>리드백 ADC는 이 검토 뒤 MCP3564R ×2로 정해 기본 설계에 반영했습니다. 지금은 RN_RB ÷2(RB_BIAS 1.2 V) 뒤에 채널마다 OPA2333 버퍼를 두고, 기준은 REF5030 3.0 V입니다. 현재 회로는 <code>readback/</code> 페이지와 <code>kicad/</code>, <code>unified/</code>를 보세요.</li>
<li>아래의 "ADS1258 안"과 "당시"로 적은 설계는 모두 이 검토 당시 설계입니다. 결론의 "ADS1258 안을 그대로 두는 것을 권한다"도 그때 판단입니다.</li>
<li>당시와 지금 값이 다른 곳: RB_BIAS 2.048 V → 1.2 V, 리드백 기준 REF5040 4.096 V → REF5030 3.0 V, ADC 전원 +5 V → +3V3_ADC, ADC 입력 RC 49.9 Ω → 100 Ω, MUXOUT 버퍼(OPA388) → 채널마다 OPA2333 버퍼. 채널마다 있는 RN_RB(100 kΩ × 4)·C_RB 10 nF와 아래 오차 계산의 50 kΩ 소스 임피던스는 지금도 같습니다.</li>
</ol>
</div>
</section>
<section class="band">
<div class="verdict">
<b>결론: 가능합니다. 정확도도 ADS1258 안과 같은 수준으로 맞출 수 있습니다. 다만 이 보드에서는 ADS1258 안을 그대로 두는 것을 권합니다.</b>
<ol>
<li>RB_P_CH1–8은 8:1 MUX U_MP로, RB_N_CH1–8은 U_MN으로 보냅니다. 두 MUX가 주소선(A0–A2, EN)을 공유해 같은 채널의 P·N을 동시에 고릅니다. MUX 출력은 OPA388 팔로어로 버퍼한 뒤 단일 채널 24비트 ΔΣ ADC(예: TI ADS1259)로 읽습니다. V_LOAD = 2 × (AINP − AINN)는 그대로입니다.</li>
<li>ADS1258도 칩 안에서 "MUX → MUXOUT → 외부 버퍼 → ADCIN"으로 동작합니다. 외부 MUX 방식은 이 구조를 칩 밖으로 꺼낸 것이라 정확도에서 얻는 것은 없습니다. 대신 MUX 2개와 디커플링이 늘고, MCU 핀 4개(MUX_A0–A2, MUX_EN)가 더 필요합니다. 채널 전환과 대기 시간도 펌웨어가 직접 관리해야 합니다.</li>
<li>외부 MUX 방식이 나은 경우는 세 가지입니다. ADS1258 수급이 어려울 때, 이미 쓰는 다른 ADC를 그대로 쓰고 싶을 때, 채널을 늘릴 때(MUX만 추가하면 됨)입니다. 부품이 TSSOP라 납땜·검사가 VQFN-48보다 쉽다는 장점도 있습니다.</li>
</ol>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">동작 순서 (채널 n 읽기)</h2>
<ol class="steps">
<li>MCU가 MUX_A2..A0 = n − 1, MUX_EN = 1로 둡니다. U_MP는 RB_P_CHn을, U_MN은 RB_N_CHn을 연결합니다.</li>
<li>약 5 ms 기다립니다. 이전 채널 전압이 MUX 드레인과 버퍼 입력 용량에 남아 있다가 C_RB로 나뉘어 들어간 오차가 이 사이에 사라집니다. 아래 오차 표를 보세요.</li>
<li>ADC_START로 단일 변환을 시작하고, ADC_DRDY가 내려가면 SPI로 결과를 읽습니다. 채널을 바꾼 뒤 첫 결과가 정착된 값이 되도록 ADC를 단일 변환(펄스) 모드로 씁니다.</li>
<li>다음 채널로 넘어갑니다. 채널당 대기 5 ms와 변환 수 ms를 합쳐 약 10 ms라, 8채널 한 바퀴는 약 80 ms(약 12 Hz)입니다. 리드백·느린 자체 보정에는 충분합니다.</li>
</ol>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">외부 MUX 때문에 생기는 오차</h2>
<p class="lead">채널마다 RB_P, RB_N 노드의 소스 임피던스는 100 kΩ ∥ 100 kΩ = 50 kΩ이고, 두 노드 사이에 C_RB 10 nF가 있습니다. 값은 RB 노드 기준이며, 부하 전압으로 환산하면 2배입니다.</p>
<div class="tw"><table>
<thead><tr><th>항목</th><th>크기</th><th>대책</th></tr></thead>
<tbody>
<tr><td><b>온저항 R_ON</b></td><td>MUX 뒤가 OPA388(입력 바이어스 pA 수준)이라 R_ON에 흐르는 전류가 거의 없음 → 무시</td><td>MUX 출력을 ADC에 바로 물리지 말고 꼭 버퍼를 거칠 것</td></tr>
<tr><td><b>누설 전류</b></td><td>1 nA × 50 kΩ = 50 µV (부하 환산 100 µV). P·N이 같은 부품이라 상당 부분 상쇄. TMUX1108 누설은 상온에서 pA 수준(데이터시트 확인)</td><td>고온 최대 누설값으로 다시 계산. 1 mV 목표에는 여유 있음</td></tr>
<tr><td><b>전하 주입</b></td><td>수 pC 이하 ÷ C_RB 10 nF → 수백 µV 이하의 짧은 튐</td><td>전환 후 대기 시간 안에 사라짐</td></tr>
<tr><td><b>드레인 용량 전하 공유</b></td><td>이전 채널과의 전압 차 최대 약 1.3 V × 드레인·버퍼 입력 용량 약 30 pF ÷ 10 nF ≈ 4 mV. 시정수 약 0.5–1 ms로 줄어듦</td><td>전환 후 약 5 ms 대기(10 µV 이하로 줄 때까지). MUX 데이터시트의 C_D 값으로 다시 계산</td></tr>
<tr><td><b>ADC 디지털 필터 정착</b></td><td>연속 변환 중에 채널을 바꾸면 처음 몇 개 결과가 섞인 값</td><td>단일 변환 모드에서 START로 변환 시작, 정착된 첫 결과만 사용</td></tr>
<tr><td><b>÷2 네트워크·기준·이득</b></td><td>ADS1258 안과 같음 (두 다리 비 불일치 약 0.5 mV 고정 오프셋)</td><td>채널별 2점 보정</td></tr>
</tbody></table></div>
<p class="cap">ADS1258도 내부 MUX가 채널을 바꿀 때 같은 전하 공유가 생기고, 데이터시트의 스위치 지연 기능(CONFIG1 DLY 비트)으로 처리합니다. 그래서 위 표의 오차는 외부 MUX 방식만의 약점이라기보다, 지연 시간을 펌웨어가 직접 정해야 한다는 차이입니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">ADS1258 안과 비교</h2>
<div class="tw"><table>
<thead><tr><th></th><th>ADS1258 (당시 채택안)</th><th>단일 ADC + 외부 MUX 2개</th></tr></thead>
<tbody>
<tr><td><b>주요 IC</b></td><td>ADS1258 1 + 수정 1</td><td>ADC 1 + TMUX1108 2 (수정 없음, ADC 내부 발진기 사용 가정)</td></tr>
<tr><td><b>보드당 부품 수</b></td><td>기준</td><td>같음 (ADS1258·수정·커패시터 3개 −5, MUX 2·ADC 1·디커플링 2 +5)</td></tr>
<tr><td><b>MCU 핀</b></td><td>SPI 4 + START·DRDY·PWDN·RST</td><td>여기에 MUX_A0–A2, MUX_EN 4개 추가</td></tr>
<tr><td><b>스캔</b></td><td>칩이 8 차동 쌍을 자동 스캔</td><td>펌웨어가 주소 설정 → 대기 → 변환 반복, 8채널 약 80 ms</td></tr>
<tr><td><b>정확도</b></td><td colspan="2">같은 수준. ÷2 네트워크, 기준, 버퍼, 보정 절차가 같음</td></tr>
<tr><td><b>패키지</b></td><td>VQFN-48 (노출 패드)</td><td>TSSOP-16 × 2, TSSOP-20 — 손납땜·검사 쉬움</td></tr>
<tr><td><b>유연성</b></td><td>8채널 고정</td><td>ADC를 바꿔 끼우기 쉬움, MUX를 늘려 채널 확장 가능</td></tr>
</tbody></table></div>
<p class="cap">÷2 네트워크를 없애려면 ±15 V급 MUX와 정밀 차동 증폭기가 필요합니다. 부품과 오차가 늘어서 권하지 않습니다. S+가 5.1 V까지, S−가 0 V 근처(약간 음수 가능)라서 5 V 단일 전원 MUX·ADC에는 ÷2 네트워크가 계속 필요합니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">파란색이 ADS1258 안과 비교해 새로 들어가는 부품입니다(MUX 2개, ADC, 디커플링). 나머지(버퍼·기준·바이어스)는 당시 시트 3-2와 같은 회로입니다. 채널마다 있는 ÷2 네트워크(RB_P/RB_N_CHn을 만드는 RN_RB, C_RB)는 리드백 페이지 그림 1과 같습니다.</p>
<div class="fig"><h3>그림 · 단일 ADC + 외부 MUX 8채널 리드백 (시트 3-2 대안)</h3><div class="bar"><button type="button" class="zb" data-f="f1" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="f1">{figM}</div>
<p class="cap">U_MP·U_MN은 같은 주소를 받아 같은 채널을 고르고, MUX_EN = 0이면 두 출력이 모두 끊깁니다. OPA388의 +입력에 MUX 출력(D)이 들어가는 단위 이득 팔로어라 R_ON·누설이 ADC 샘플링 전류와 섞이지 않습니다. ADC 핀 번호와 클럭 핀(내부 발진기 사용 시 처리), REFOUT·바이패스 핀은 품번을 정한 뒤 데이터시트로 채워야 해서 그림에는 기능 핀 이름만 적었습니다. TMUX1108 핀 번호도 같은 이유로 비워 두었습니다.</p></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM 차이 (ADS1258 안 기준, 보드당)</h2>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:0 0 8px">추가</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품 / 품번</th><th>사양</th><th>보드당</th><th>비고</th><th>확인</th></tr></thead>
<tbody>{arows}</tbody></table></div>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:22px 0 8px">그대로 사용</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품</th><th>비고</th></tr></thead>
<tbody>{krows}</tbody></table></div>
<h3 style="font:600 17px Space Grotesk,Inter,sans-serif;margin:22px 0 8px">삭제</h3>
<div class="tw"><table>
<thead><tr><th>기호</th><th>부품</th><th>값</th><th>보드당</th></tr></thead>
<tbody>{drows}</tbody></table></div>
<p class="cap">이 안은 채택하지 않아 엑셀 BOM과 KiCad 시트 3-2에는 반영하지 않았습니다. 위 표의 값은 검토 당시 설계 기준입니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>데이터시트로 확인할 것</h2><ul>
<li>TMUX1108: 핀 번호, 5 V에서 누설 전류(고온 최대), 드레인 용량 C_D, 전하 주입, 로직 입력 문턱(3.3 V MCU로 구동)</li>
<li>ADC(예: ADS1259): 핀 번호, 내부 발진기·기준 핀 처리, 단일 변환 모드의 정착 시간과 데이터율별 노이즈, 외부 기준 4.096 V 허용 여부, 입력 구조에 맞는 RC 값</li>
<li>채널 전환 후 대기 시간: C_D와 C_RB로 다시 계산하고, 시제품에서 채널 사이 전압 차를 크게 둔 상태(0 V ↔ 5 V)로 측정해 확인</li>
</ul></div>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
