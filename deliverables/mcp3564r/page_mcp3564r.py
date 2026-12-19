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
<p>MCP3564R(24비트 ΔΣ, 입력 8개)은 입력 2개를 차동 1쌍으로 묶으면 칩 하나로 4채널을 읽습니다. 채널마다 입력 2개를 전압 측정에만 쓰면 칩 2개로 8채널이 됩니다. 앞의 MCP3465RT 8개 안과 비교했고, 값은 Microchip 데이터시트(DS20006391C)로 확인했습니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>본 설계에 반영됨: 이 페이지는 채택 전 검토 기록입니다.</b>
<ol>
<li>이 안을 기본 설계로 채택했습니다. 현재 회로와 부품은 <code>kicad/</code>, <code>unified/</code>, <code>정밀출력보드_BOM.xlsx</code>를 보세요.</li>
<li>표의 "ADS1258 ×1"은 채택 전 설계입니다. 이 폴더의 KiCad 프로젝트도 그때 설계에 리드백만 바꾼 것이라 출력 버퍼(BUF634A), 전류 제한, 전원 등 다른 시트는 현재 설계와 다릅니다.</li>
</ol>
</div>
</section>
<section class="band">
<div class="verdict">
<b>MCP3564R 2개가 MCP3465RT 8개보다 싸고 정확합니다. 채널별 ADC 안 중에서는 이쪽을 권장합니다.</b>
<ol>
<li>ADC 칩 값은 2 × 약 $4.1 ≈ $8–10으로, MCP3465RT 8개(약 $11–16)보다 쌉니다. CS가 2개라 74LVC138 디코더가 빠지고, ADC 디커플링도 8개분에서 2개분으로 줄어듭니다.</li>
<li>이득 ×1, OSR 4096에서 잡음은 2.98 µVrms(부하 기준 6.0 µVrms)이고, 16번 평균하면 1.5 µVrms입니다. 그래서 MCP3465RT로는 못 하던 운전 중 DAC 자체 보정(DAC 1 LSB 76 µV)이 가능합니다. 남는 오차는 REF5030 드리프트(약 0.3 mV/20 °C), ADC 이득 드리프트(최대 0.2 mV), INL(±84 µV)입니다.</li>
<li>대신 칩 하나가 4채널을 SCAN으로 돌아가며 읽어 채널당 갱신이 약 30 Hz(OSR 4096, 자동 영점 켬)입니다. 내부 RC 클록은 칩마다 ±30 % 다릅니다. 8개 입력을 모두 써서 전류용 입력은 남지 않으므로 전류는 지금처럼 MCU ADC로 읽습니다(시트 2의 I_MON_CH1: R_IM 1 kΩ + C_IM 10 nF C0G = 15.9 kHz 저역 통과, D_IM 클램프 → VDDA·AGND).</li>
</ol>
</div>
<p class="cap">MCP3564R을 채널마다 하나씩 두고 입력 2개만 쓰는 것도 가능하지만 입력 6개가 놀고 칩 값이 8 × $4가 됩니다. 그렇게 할 거라면 같은 계열의 입력 2개짜리 24비트 MCP3561R이 맞습니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">MCP3465RT와 비교</h2>
<div class="tw"><table>
<thead><tr><th></th><th>MCP3465RT ×8 (채널마다)</th><th>MCP3564R ×2 (4채널씩, 권장)</th><th>ADS1258 ×1 (이전 설계)</th></tr></thead>
<tbody>
<tr><td><b>비트 수</b></td><td>16비트</td><td>24비트</td><td>24비트</td></tr>
<tr><td><b>부하 전압 분해능</b></td><td>1 LSB 183 µV</td><td>잡음 6.0 µVrms (OSR 4096), 평균하면 더 작음</td><td>잡음 약 6 µVrms</td></tr>
<tr><td><b>평균 효과 · DAC 자체 보정</b></td><td>없음 · 불가</td><td>있음 · 가능</td><td>있음 · 가능</td></tr>
<tr><td><b>변환</b></td><td>채널마다 연속</td><td>칩마다 4쌍 순차 (SCAN), 채널당 약 30 Hz</td><td>8쌍 순차</td></tr>
<tr><td><b>CS 선</b></td><td>8개 (디코더)</td><td>2개 (GPIO)</td><td>1개</td></tr>
<tr><td><b>버퍼</b></td><td>채널마다 OPA2333</td><td>채널마다 OPA2333</td><td>MUXOUT 뒤 OPA388 2개</td></tr>
<tr><td><b>클록</b></td><td>내부</td><td>내부 RC (±30 %)</td><td>32.768 kHz 수정 + PLL</td></tr>
<tr><td><b>패키지</b></td><td>UQFN-12 2×2</td><td>TSSOP-20</td><td>VQFN-48</td></tr>
<tr><td><b>ADC 칩 값 (검색)</b></td><td>≈ $11–16</td><td>≈ $8–10</td><td>미확인</td></tr>
</tbody></table></div>
<p class="cap">MCP3564R은 ADS1258과 달리 MUX 출력 핀이 없고, 입력 임피던스가 이득 ×1에서 차동 260 kΩ(스위치드 커패시터)입니다. 그래서 100 kΩ 네트워크에 직접 물리지 못하고 버퍼를 채널마다 둡니다. 대신 각 입력 쌍의 C_AD 10 nF를 버퍼가 계속 충전하고 있어, MUX가 바뀌어도 입력이 흔들리지 않습니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">MCP3465RT안의 앞단(RB_BIAS 1.2 V ÷2 네트워크, OPA2333 버퍼, REF5030, +3V3_ADC)을 그대로 쓰고 ADC만 바꿨습니다. MCP3564R 핀 번호는 데이터시트 표 3-1(TSSOP-20)로 넣었습니다. 같은 연결로 KiCad 프로젝트 BMS_AOUT_CH1_MCP3564R도 만들었고, 연결 검사는 부품 224개, 핀 579개, 불일치 0건입니다.</p>
{fig('f1', f1, '채널마다 같은 앞단. 출력 ADC_P_CHn / ADC_N_CHn을 붙여서 ADC로 보냅니다. 채널 1–4는 U_ADCA, 5–8은 U_ADCB로 갑니다.')}
{fig('f2', f2, 'U_ADCA: CH0/1 = 채널 1, CH2/3 = 채널 2, CH4/5 = 채널 3, CH6/7 = 채널 4. REFIN+/OUT(4번)에 REF5030을 넣고 REFIN−(3번)는 AGND입니다. IRQ는 푸시풀로 설정해 풀업 없이 MCU에 넣고, MCLK(18번)는 클록 설정 전까지 떠 있지 않게 10 kΩ으로 내립니다. 디커플링은 데이터시트 권장대로 DVDD와 REFIN+에 10 µF + 0.1 µF입니다.')}
{fig('f3', f3, '공용 회로. MCP3465RT안에서 CS 디코더만 빠졌습니다.')}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">정확도 (부하 전압 기준, 데이터시트 값 ×2)</h2>
<div class="tw"><table>
<thead><tr><th>원인</th><th>크기</th><th>처리</th></tr></thead>
<tbody>
<tr><td>잡음 (이득 ×1, OSR 4096)</td><td>6.0 µVrms</td><td>16회 평균 → 1.5 µVrms</td></tr>
<tr><td>오프셋 (AZ_MUX = 1)</td><td>±1.7 µV, 드리프트 최대 16 nV/°C</td><td>무시</td></tr>
<tr><td>이득 오차</td><td>±3 %</td><td>채널마다 2점 교정</td></tr>
<tr><td>이득 드리프트 0.5 typ / 2 max ppm/°C, 20 °C</td><td>5 V에서 0.05–0.2 mV</td><td>남음</td></tr>
<tr><td>INL ±7 ppm FSR (FSR 6 V)</td><td>±84 µV</td><td>남음 (다점 교정으로 줄일 수 있음)</td></tr>
<tr><td>REF5030 3 ppm/°C, 20 °C</td><td>약 0.3 mV</td><td>남음 (가장 큼)</td></tr>
<tr><td>네트워크 정합·드리프트</td><td>교정 후 드리프트만</td><td>RN_RB 트래킹 5 ppm/°C</td></tr>
</tbody></table></div>
<p class="cap">잡음은 데이터시트 표 2-1(AVDD = VREF = 3.3 V) 값이고, 이 설계는 VREF 3.0 V라 거의 같습니다. 1 mV 정확도는 여유 있게 맞고, 온도 변화가 큰 환경에서는 REF5030과 이득 드리프트가 한계입니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">갱신 속도</h2>
<p class="lead">SCAN에서는 채널마다 한 번씩 변환합니다. 변환 시간은 OSR 4096에서 5120 / DMCLK이고, DMCLK = MCLK / 4입니다. 자동 영점(AZ_MUX)을 켜면 2배가 됩니다. 내부 RC 클록이 4.9152 MHz면 한 채널에 8.3 ms, 4채널 한 바퀴에 약 33 ms라 채널당 약 30 Hz입니다. 내부 클록은 3.3–6.6 MHz라 칩마다 약 20–40 Hz로 달라집니다.</p>
<div class="tw"><table>
<thead><tr><th>OSR</th><th>AZ_MUX</th><th>채널당 갱신</th><th>부하 전압 잡음</th></tr></thead>
<tbody>
<tr><td>1024</td><td>켬</td><td>약 75 Hz</td><td>10.8 µVrms</td></tr>
<tr><td><b>4096 (권장)</b></td><td>켬</td><td>약 30 Hz</td><td>6.0 µVrms</td></tr>
<tr><td>16384</td><td>켬</td><td>약 9 Hz</td><td>3.0 µVrms</td></tr>
</tbody></table></div>
<p class="cap">50/60 Hz 잡음을 정확히 걸러야 하면 4.9152 MHz 발진기 하나를 두 칩 MCLK에 넣고 CLK_SEL = 00으로 씁니다. 이 경우 R_MCLK는 빼고 발진기를 답니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어 · 레지스터 설정 (두 칩 같음)</h2>
<div class="tw"><table>
<thead><tr><th>레지스터</th><th>값</th><th>내용</th></tr></thead>
<tbody>
<tr><td>CONFIG1 (0x2)</td><td>0x1C</td><td>PRE = 1, OSR = 4096</td></tr>
<tr><td>CONFIG2 (0x3)</td><td>0x8F</td><td>BOOST ×1, GAIN ×1, AZ_MUX = 1</td></tr>
<tr><td>CONFIG3 (0x4)</td><td>0xF0</td><td>연속 SCAN, DATA_FORMAT = 11 (채널 ID 포함 32비트)</td></tr>
<tr><td>IRQ (0x5)</td><td>0x06</td><td>IRQ 출력, 비활성 High 푸시풀, 빠른 명령 켬</td></tr>
<tr><td>SCAN (0x7)</td><td>0x600F00</td><td>DLY = 32 DMCLK, 차동 A–D (CH0−1, CH2−3, CH4−5, CH6−7)</td></tr>
<tr><td>TIMER (0x8)</td><td>0x000000</td><td>주기 사이 지연 없음</td></tr>
<tr><td>CONFIG0 (0x1, 마지막)</td><td>0x63</td><td>외부 기준, 내부 RC 클록, 변환 시작</td></tr>
</tbody></table></div>
<ol class="steps" style="margin-top:12px">
<li>ADC_CSA / ADC_CSB로 칩을 고릅니다. 두 칩 모두 SPI 주소 01(기본 주문품)이라 CS를 따로 씁니다.</li>
<li>ADC_IRQA/B가 내려가면 ADCDATA를 읽습니다. 위 4비트 채널 ID(8–11 = 차동 A–D)로 어느 채널인지 확인합니다.</li>
<li>V_LOAD = 2 × 코드 × VREF / 2²³. 출하 때 채널마다 2점 교정을 하고, 운전 중에는 평균값으로 DAC 자체 보정을 할 수 있습니다.</li>
</ol>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM · 시트 3-2</h2>
<div class="tw"><table>
<thead><tr><th>시트</th><th>기호</th><th>부품</th><th>사양</th><th>보드당</th><th>비고</th></tr></thead>
<tbody>
{bom}
</tbody></table></div>
<p class="cap">엑셀은 정밀출력보드_BOM_MCP3564R.xlsx입니다. "MCP3564R 검토" 시트에 세 안 비교, 오차 예산, 레지스터 설정, 가격, MCP3465RT안에서 바뀌는 부품을 넣었습니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>남은 확인</h2><ul>
<li>REF5030 등급(A/B)별 온도계수와 허용 출력 용량 (REFIN+ 두 개에 10 µF씩 붙음, 합계 약 30 µF)</li>
<li>50/60 Hz 제거가 필요한지 (필요하면 외부 4.9152 MHz 클록)</li>
<li>가격과 납기</li>
</ul></div>
<p class="cap">출처: Microchip MCP3561/2/4R 데이터시트 DS20006391C (첨부 파일), <a href="https://octopart.com/part/microchip/MCP3564R-E%2FST">Octopart MCP3564R-E/ST</a>, <a href="https://www.digikey.co.uk/en/products/detail/microchip-technology/MCP3564RT-E-NC/12807202">DigiKey UK MCP3564RT-E/NC</a>, <a href="https://futureelectronics.com/resources/featured-products/microchip-mcp3564r-adc">Future Electronics MCP3564R 소개</a>, <a href="https://www.digikey.co.uk/en/products/detail/microchip-technology/MCP3465RT-E-SFX/13252165">DigiKey UK MCP3465RT</a></p>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
