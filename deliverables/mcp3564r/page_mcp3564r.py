"""Builds the MCP3564R x2 readback review page. Usage: python3 page_mcp3564r.py out.html"""
import sys
css = open('css.txt').read() + open('extra.css').read() + '\n.frame.big svg{width:1520px}\nol.steps{margin:0;padding-left:22px;display:grid;gap:6px;max-width:100ch}\n'
f1, f2, f3 = (open(f'fig{n}.svg').read() for n in (1, 2, 3))
bom = open('pkg/bom_32.html').read()

def fig(fid, svg, cap):
    return f'''<div class="fig"><div class="bar"><button type="button" class="zb" data-f="{fid}" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="{fid}">{svg}</div><p class="cap">{cap}</p></div>'''

html = f'''<title>MCP3564R 2개 리드백</title>
<meta name="claude:search" content="Review for an 8-channel precision 0-5 V BMS cell simulator board: reading back all eight output voltages with two 24-bit Microchip MCP3564R ADCs (8 inputs = 4 differential pairs each), compared with eight 16-bit MCP3465RT ADCs and the ADS1258. Schematics, accuracy, cost, BOM and firmware notes.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style>
<header class="band">
<h1>MCP3564R 2개 리드백 검토</h1>
<p>MCP3564R(24비트 ΔΣ, 입력 8개)은 입력 2개를 차동 1쌍으로 묶으면 칩 하나로 4채널을 읽습니다. 채널마다 입력 2개를 전압 측정에만 쓰면 칩 2개로 8채널이 됩니다. 앞의 MCP3465RT 8개 안과 비교했습니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>MCP3564R 2개가 MCP3465RT 8개보다 싸고 정확합니다. 채널별 ADC 안 중에서는 이쪽을 권장합니다.</b>
<ol>
<li>ADC 칩 값은 2 × 약 $4.1 ≈ $8–10으로, MCP3465RT 8개(약 $11–16)보다 쌉니다. CS가 2개라 74LVC138 디코더가 빠지고, ADC 디커플링도 8개분에서 2개분으로 줄어듭니다.</li>
<li>24비트라 1 LSB(부하 기준 0.72 µV)보다 잡음이 커서, 여러 번 읽어 평균하면 실제로 나아집니다. 그래서 MCP3465RT로는 못 하던 운전 중 DAC 자체 보정(DAC 1 LSB 76 µV)이 가능합니다. 정확도는 ADC보다 REF5030과 ÷2 네트워크의 드리프트가 정합니다.</li>
<li>대신 칩 하나가 4채널을 SCAN으로 돌아가며 읽어 채널당 갱신 속도가 약 1/4입니다. 8개 입력을 모두 써서 전류용 입력은 남지 않습니다. 전류는 지금처럼 MCU ADC로 읽습니다.</li>
</ol>
</div>
<p class="cap">MCP3564R을 채널마다 하나씩 두고 입력 2개만 쓰는 것도 가능하지만 입력 6개가 놀고 칩 값이 8 × $4가 됩니다. 그렇게 할 거라면 같은 계열의 입력 2개짜리 24비트 MCP3561R이 맞습니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">MCP3465RT와 비교</h2>
<div class="tw"><table>
<thead><tr><th></th><th>MCP3465RT ×8 (채널마다)</th><th>MCP3564R ×2 (4채널씩, 권장)</th><th>ADS1258 ×1 (현재 설계)</th></tr></thead>
<tbody>
<tr><td><b>비트 수</b></td><td>16비트</td><td>24비트</td><td>24비트</td></tr>
<tr><td><b>부하 전압 1 LSB</b></td><td>183 µV</td><td>0.72 µV (잡음이 지배)</td><td>약 0.5 µV</td></tr>
<tr><td><b>평균 효과 · DAC 자체 보정</b></td><td>없음 · 불가</td><td>있음 · 가능</td><td>있음 · 가능</td></tr>
<tr><td><b>변환</b></td><td>채널마다 연속</td><td>칩마다 4쌍 순차 (SCAN)</td><td>8쌍 순차</td></tr>
<tr><td><b>CS 선</b></td><td>8개 (디코더)</td><td>2개 (GPIO)</td><td>1개</td></tr>
<tr><td><b>버퍼</b></td><td>채널마다 OPA2333</td><td>채널마다 OPA2333</td><td>MUXOUT 뒤 OPA388 2개</td></tr>
<tr><td><b>클록</b></td><td>내부</td><td>내부</td><td>32.768 kHz 수정 + PLL</td></tr>
<tr><td><b>패키지</b></td><td>UQFN-12 2×2</td><td>TSSOP-20</td><td>VQFN-48</td></tr>
<tr><td><b>ADC 칩 값 (검색)</b></td><td>≈ $11–16</td><td>≈ $8–10</td><td>미확인</td></tr>
</tbody></table></div>
<p class="cap">MCP3564R은 ADS1258과 달리 MUX 출력 핀이 없습니다. 그래서 버퍼를 MUX 뒤 2개로 줄이지 못하고 채널마다 둡니다. 대신 각 입력 쌍의 C_AD 10 nF를 버퍼가 계속 충전하고 있어, MUX가 바뀌어도 입력이 흔들리지 않습니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">MCP3465RT안의 앞단(RB_BIAS 1.2 V ÷2 네트워크, OPA2333 버퍼, REF5030, +3V3_ADC)을 그대로 쓰고 ADC만 바꿨습니다. MCP3564R의 핀 이름은 검색 결과 기준이고, 핀 번호는 데이터시트를 읽지 못해 비워 두었습니다. 그래서 KiCad 프로젝트는 만들지 않았습니다.</p>
{fig('f1', f1, '채널마다 같은 앞단. 출력 ADC_P_CHn / ADC_N_CHn을 붙여서 ADC로 보냅니다. 채널 1–4는 U_ADCA, 5–8은 U_ADCB로 갑니다.')}
{fig('f2', f2, 'U_ADCA: CH0/1 = 채널 1, CH2/3 = 채널 2, CH4/5 = 채널 3, CH6/7 = 채널 4. REFIN+/OUT에 REF5030을 넣고 REFIN−는 AGND입니다. IRQ는 데이터 준비 신호로 MCU에 넣습니다.')}
{fig('f3', f3, '공용 회로. MCP3465RT안에서 CS 디코더만 빠졌습니다.')}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">정확도 (부하 전압 기준)</h2>
<div class="tw"><table>
<thead><tr><th>원인</th><th>크기</th><th>처리</th></tr></thead>
<tbody>
<tr><td>양자화</td><td>0.72 µV</td><td>무시</td></tr>
<tr><td>ADC 잡음 (이득 ×1)</td><td>데이터시트 확인 (수 µV rms 예상)</td><td>평균으로 줄임</td></tr>
<tr><td>REF5030 3 ppm/°C, 20 °C</td><td>약 0.3 mV (5 V에서)</td><td>남음. 운전 중 DAC 자체 보정의 한계</td></tr>
<tr><td>ADC·네트워크 이득·오프셋</td><td>수 mV까지</td><td>채널마다 2점 교정</td></tr>
<tr><td>MUX 채널 간 누화·전하 주입</td><td>작음 (입력마다 10 nF, 버퍼 구동)</td><td>SCAN 지연으로 정착</td></tr>
</tbody></table></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어</h2>
<ol class="steps">
<li>ADC_CSA / ADC_CSB를 Low로 내려 각 칩에 접근합니다. 두 칩 설정은 같습니다.</li>
<li>내부 기준을 끄고 외부 기준(REFIN+/OUT ← REF5030 3.0 V)을 쓰도록 설정합니다. 이득 ×1.</li>
<li>SCAN으로 차동 쌍 CH0−CH1, CH2−CH3, CH4−CH5, CH6−CH7을 돌립니다. 채널을 바꿀 때 지연(DELAY)을 줍니다. ADC_IRQA/B가 내려가면 읽습니다.</li>
<li>V_LOAD = 2 × 코드 × LSB. 출하 때 채널마다 2점 교정을 하고, 운전 중에는 여러 번 평균한 값으로 DAC 자체 보정을 할 수 있습니다.</li>
</ol>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM · 시트 3-2</h2>
<div class="tw"><table>
<thead><tr><th>시트</th><th>기호</th><th>부품</th><th>사양</th><th>보드당</th><th>비고</th></tr></thead>
<tbody>
{bom}
</tbody></table></div>
<p class="cap">엑셀은 정밀출력보드_BOM_MCP3564R.xlsx입니다. "MCP3564R 검토" 시트에 세 안 비교, 가격, MCP3465RT안에서 바뀌는 부품, 확인할 항목을 넣었습니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>확인할 것 (MCP3564R 데이터시트)</h2><ul>
<li>TSSOP-20 핀 번호 (KiCad를 만들지 않은 이유)</li>
<li>내부 기준 끄기, REFIN+/OUT에 외부 기준을 넣는 설정</li>
<li>MUX 차동 쌍 선택값, SCAN 채널 선택·DELAY 설정</li>
<li>이득 ×1에서 OSR별 잡음과 데이터율 → 평균 횟수와 채널당 갱신 속도 결정</li>
<li>IRQ 출력 형식(오픈드레인/푸시풀), MCLK 핀 처리, 입력 범위·절대 최대값</li>
</ul></div>
<p class="cap">출처: <a href="https://octopart.com/part/microchip/MCP3564R-E%2FST">Octopart MCP3564R-E/ST</a>, <a href="https://www.digikey.co.uk/en/products/detail/microchip-technology/MCP3564RT-E-NC/12807202">DigiKey UK MCP3564RT-E/NC</a>, <a href="https://futureelectronics.com/resources/featured-products/microchip-mcp3564r-adc">Future Electronics MCP3564R 소개</a>, <a href="https://www.digikey.co.uk/en/products/detail/microchip-technology/MCP3465RT-E-SFX/13252165">DigiKey UK MCP3465RT</a></p>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
