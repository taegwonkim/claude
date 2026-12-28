"""Builds the MCP3465RT per-channel readback review page. Usage: python3 page_mcp3465rt.py out.html"""
import sys
css = open('css.txt').read() + open('extra.css').read() + '\n.frame.big svg{width:1520px}\nol.steps{margin:0;padding-left:22px;display:grid;gap:6px;max-width:100ch}\n'
f1, f2, f3 = (open(f'fig{n}.svg').read() for n in (1, 2, 3))
bom = open('pkg/bom_32.html').read()

def fig(fid, svg, cap):
    return f'''<div class="fig"><div class="bar"><button type="button" class="zb" data-f="{fid}" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="{fid}">{svg}</div><p class="cap">{cap}</p></div>'''

html = f'''<title>MCP3465RT 채널별 ADC</title>
<meta name="claude:search" content="Cost review for an 8-channel precision 0-5 V BMS cell simulator board: replacing the single 24-bit ADS1258 readback ADC with eight 16-bit Microchip MCP3465RT ADCs, one per channel. Compares differential sense-voltage measurement with single-ended voltage plus current measurement, with schematics, accuracy, cost, BOM and firmware notes.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style>
<header class="band">
<h1>MCP3465RT 채널별 ADC 검토</h1>
<p>리드백 ADC를 ADS1258 1개 대신 MCP3465RT(16비트 ΔΣ, 입력 2개) 8개로 채널마다 하나씩 두는 검토안입니다. 각 ADC의 두 입력을 차동으로 쓰는 방식(방식 1)과, 단일종단 두 개로 전압과 전류를 따로 읽는 방식(방식 2)을 비교했습니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>검토 기록: 이 안은 채택하지 않았습니다.</b>
<ol>
<li>리드백 ADC는 이 검토 뒤 MCP3564R ×2(칩 하나가 4채널)로 정해 기본 설계에 반영했습니다. 현재 회로와 부품은 <code>kicad/</code>, <code>unified/</code>, <code>정밀출력보드_BOM.xlsx</code>를 보세요. 비교는 <code>mcp3564r/</code> 페이지에 있습니다.</li>
<li>아래 표의 "ADS1258"은 이 검토 당시의 기본 설계입니다.</li>
</ol>
</div>
</section>
<section class="band">
<div class="verdict">
<b>방식 1(차동)을 권장합니다. 다만 칩값만큼 싸지지는 않고, 정확도는 ADS1258보다 낮습니다.</b>
<ol>
<li>ADC 8개 값은 약 $11–16입니다. 그런데 채널마다 버퍼(OPA2333)가 필요하고 REF5030, +3V3_ADC LDO, CS 디코더가 더해져 절감 폭이 작습니다. 수정 발진자와 MUX 버퍼는 빠집니다.</li>
<li>방식 1은 CH0−CH1로 S+ − S−를 직접 읽어 F− 배선의 전압강하가 상쇄됩니다. 부하 전압 기준 1 LSB는 183 µV이고, 교정 후 ±0.2–0.5 mV 정도로 1 mV 확인은 가능합니다. 여러 번 읽어 평균해도 나아지지 않아 DAC 자체 보정(DAC 1 LSB 76 µV)은 못 합니다.</li>
<li>방식 2는 CH0로 S+만 AGND 기준으로 읽어 S−(F− 강하)가 그대로 오차가 됩니다. 0.2 A × 50 mΩ이면 10 mV입니다. 전류로 보정해도 온도에 따라 약 0.8 mV가 남습니다. 전류는 이미 I_MON이 MCU ADC로 가므로, MCP3465RT로 전류를 꼭 읽어야 할 때만 고릅니다.</li>
</ol>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">두 방식 비교</h2>
<div class="tw"><table>
<thead><tr><th></th><th>ADS1258 (이전 설계)</th><th>방식 1: 차동 (권장)</th><th>방식 2: 단일종단 V + I</th></tr></thead>
<tbody>
<tr><td><b>ADC 입력</b></td><td>MUX 8쌍 순차</td><td>CH0 = RB_P, CH1 = RB_N, CH0−CH1</td><td>CH0−AGND = S+/2, CH1−AGND = I_MON (교대)</td></tr>
<tr><td><b>부하 전압 1 LSB</b></td><td>약 0.5 µV</td><td>183 µV (±3.0 V, ×2)</td><td>183 µV (양의 절반만 사용)</td></tr>
<tr><td><b>F− 강하 (S−)</b></td><td>상쇄</td><td>상쇄</td><td>오차로 남음: I × R_F−</td></tr>
<tr><td><b>전류</b></td><td>MCU ADC</td><td>MCU ADC (그대로)</td><td>MCP3465RT: 1 LSB 9.2 µA, 최대 300 mA</td></tr>
<tr><td><b>1 mV 확인</b></td><td>여유 충분</td><td>가능</td><td>어려움</td></tr>
<tr><td><b>RB_BIAS 회로</b></td><td>2.048 V</td><td>1.2 V</td><td>필요 없음</td></tr>
<tr><td><b>채널당 추가</b></td><td>—</td><td>ADC, 듀얼 버퍼, R 2, C 6</td><td>ADC, 듀얼 버퍼, R 2, C 7</td></tr>
</tbody></table></div>
<p class="cap">방식 1에서도 MUX를 CH1−AGND로 바꿔 읽으면 RB_N = (S− + 1.2 V)/2라서 S−와 AGND의 차이(F− 강하)를 알 수 있습니다. 정밀 전류 측정은 아니지만 F− 단선·접촉 불량 진단에 씁니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">왜 이렇게 설계했나</h2>
<ul class="steps">
<li><b>외부 기준 REF5030 (3.0 V):</b> 내부 2.4 V 기준은 15 ppm/°C(검색 결과)라 20 °C 변하면 300 ppm, 5 V에서 1.5 mV입니다. 3 ppm/°C 외부 기준 하나를 8개 REFIN+에 함께 씁니다.</li>
<li><b>RB_BIAS 1.2 V:</b> ADC와 버퍼가 3.3 V 전원이라 입력이 0–3.3 V 안에 있어야 합니다. RB_P = (S+ + 1.2)/2 = 0.6–3.1 V, RB_N ≈ 0.6 V입니다. 바이어스가 0 V면 S−가 AGND보다 조금만 낮아도 버퍼가 0 V 아래를 못 따라갑니다.</li>
<li><b>버퍼 OPA2333:</b> ADC 입력은 스위치드 커패시터라 100 kΩ 네트워크에 직접 물리면 샘플링 전류로 큰 오차가 납니다. 버퍼 출력이 AVDD를 넘지 않게 +3V3_ADC로 전원을 줍니다.</li>
<li><b>+3V3_ADC LDO, CS 디코더:</b> ADC 전원을 디지털 3.3 V와 분리합니다. SPI는 8개가 같이 쓰고, CS 8개는 74LVC138로 MCU 핀 4개에서 만듭니다. IRQ는 쓰지 않고 상태를 SPI로 읽습니다.</li>
<li><b>값싼 변형:</b> 버퍼를 빼고 네트워크를 10 kΩ으로 낮추면 부품이 줄지만, 샘플링 전류 오차를 교정에 맡겨야 하고 온도 드리프트는 알 수 없습니다.</li>
</ul>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도</h2>
<p class="lead">채널 1만 그렸고 8채널이 같습니다. MCP3465RT의 핀 이름은 검색 결과 기준이고, 핀 번호는 데이터시트를 읽지 못해 비워 두었습니다. 그래서 KiCad 프로젝트는 만들지 않았습니다.</p>
{fig('f1', f1, '방식 1. RN_RB의 B·D를 RB_BIAS 1.2 V에 연결하고 버퍼 두 개로 CH0·CH1에 넣습니다. C_AD는 두 입력 사이(차동)에 둡니다.')}
{fig('f2', f2, '8개 ADC가 함께 쓰는 회로. 방식 2에서는 RB_BIAS 부분(U_BIAS, R_BS1/2, C_BIAS)이 빠집니다.')}
{fig('f3', f3, '방식 2. RN_RB-B를 AGND로 연결해 S+를 ÷2로 읽고, CH1에는 시트 2의 I_MON_CH1(R_IM 1 kΩ·D_IM 클램프·C_IM 10 nF 뒤, 15.9 kHz 저역 통과)을 버퍼로 넣습니다. U_BUF1B가 C_IM 노드를 받으므로 C_IM이 MCP3465RT 샘플링에 영향을 주지 않습니다. MCU ADC 경로는 그대로 둡니다. C_AD·C_AD2는 각 입력과 AGND 사이에 둡니다.')}
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">정확도 (방식 1, 부하 전압 기준)</h2>
<div class="tw"><table>
<thead><tr><th>원인</th><th>크기</th><th>처리</th></tr></thead>
<tbody>
<tr><td>양자화</td><td>±92 µV</td><td>남음 (평균으로 줄지 않음)</td></tr>
<tr><td>REF5030 온도계수 3 ppm/°C, 20 °C</td><td>약 0.3 mV (5 V에서)</td><td>남음</td></tr>
<tr><td>ADC·네트워크 이득·오프셋</td><td>수 mV까지</td><td>채널마다 2점 교정으로 제거</td></tr>
<tr><td>네트워크 전류 약 19 µA × 감지선 0.5 Ω</td><td>약 9.5 µV</td><td>무시</td></tr>
<tr><td>OPA2333 오프셋</td><td>수 µV</td><td>교정으로 제거</td></tr>
</tbody></table></div>
<p class="cap">방식 2의 전류는 INA181의 오프셋·게인 오차가 지배하므로 9.2 µA 분해능은 큰 의미가 없습니다. INA181은 단방향이라 출력이 전류를 끌어들일 때는 0으로 읽힙니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어</h2>
<ol class="steps">
<li>ADC_CSA0–2로 채널을 고르고 ADC_CS_EN을 Low로 내려 SPI로 접근합니다. 8개 모두 같은 설정을 씁니다.</li>
<li>외부 기준(REFIN+)을 쓰도록 설정하고 이득 ×1, 연속 변환으로 둡니다. 방식 1은 MUX = CH0−CH1, V_LOAD = 2 × 코드 × LSB입니다.</li>
<li>방식 2는 SCAN으로 CH0−AGND와 CH1−AGND를 번갈아 읽습니다. V_S+ = 2 × CH0, I = CH1 / 10 V/A입니다. 필요하면 V_LOAD ≈ V_S+ − I × R_F−로 보정하고 R_F−는 채널마다 교정합니다.</li>
<li>교정은 채널마다 2점(예: 0.5 V, 4.5 V)을 외부 DMM 기준으로 맞춥니다. 운전 중 DAC 자체 보정은 하지 않고 V_LOAD − V_SET 경고 문턱을 0.5 mV 이상으로 둡니다.</li>
</ol>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM · 시트 3-2 (방식 1)</h2>
<div class="tw"><table>
<thead><tr><th>시트</th><th>기호</th><th>부품</th><th>사양</th><th>보드당</th><th>비고</th></tr></thead>
<tbody>
{bom}
</tbody></table></div>
<p class="cap">엑셀은 정밀출력보드_BOM_MCP3465RT.xlsx입니다. BOM 시트 3-2는 방식 1로 작성했고, "MCP3465RT 검토" 시트에 두 방식 비교, 가격, 바뀌는 부품, 확인할 항목을 넣었습니다. 방식 2로 가면 C_AD2 10 nF ×8을 더하고 U_BIAS·R_BS1/2·C_BIAS를 뺍니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>가격 (검색 결과, 참고)</h2><ul>
<li>MCP3465RT-E/SFX: DigiKey UK 1개 £1.78, 100개 £1.34. Octopart 약 $1.96. → 8개 약 $11–16</li>
<li>ADS1258, OPA388, REF5040 단가는 확인하지 못했습니다. BOM 단가 칸에 넣으면 합계를 비교할 수 있습니다.</li>
<li>같은 패키지의 24비트 MCP3565R도 있습니다. 채널별 ADC로 간다면 정확도 면에서 먼저 검토할 만합니다(핀 호환은 확인 필요).</li>
</ul></div>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>확인할 것 (MCP3465R 데이터시트)</h2><ul>
<li>UQFN-12 핀 번호, MUX 레지스터의 CH0·CH1·AGND 선택값, SCAN 설정</li>
<li>입력 범위와 절대 최대값, 외부 REFIN+ 설정과 기준 입력 범위 (형제 칩 MCP3565R은 단일종단 측정 때 REFIN−를 접지하라고 적혀 있음)</li>
<li>권장 입력 RC, 버퍼 없이 쓸 때의 입력 전류</li>
<li>방식 2: INA181A1 오프셋·게인 오차</li>
</ul></div>
<p class="cap">출처: <a href="https://www.digikey.co.uk/en/products/detail/microchip-technology/MCP3465RT-E-SFX/13252165">DigiKey UK</a>, <a href="https://octopart.com/part/microchip/MCP3465RT-E%2FSFX">Octopart</a>, <a href="https://www.mouser.in/new/microchip/microchip-mcp3x61-2-4-sigma-delta-adcs">Mouser MCP3x6x 소개</a>, <a href="https://onlinedocs.microchip.com/oxy/GUID-0FB34835-5B6D-42F1-BB7E-65C5899F9A28-en-US-2/GUID-3DE1B14D-F98B-42CE-BC15-DB16AB1A4C85.html">Microchip MUX 설정 문서</a></p>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
