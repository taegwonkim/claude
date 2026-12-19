import sys
css = open('css.txt').read() + open('extra.css').read() + '\n.frame.big svg{width:1520px}\nol.steps{margin:0;padding-left:22px;display:grid;gap:6px;max-width:100ch}\n'
fig = open('figS.svg').read()
html = f'''<title>ADS1158 대체안</title>
<meta name="claude:search" content="Alternate-part note for an 8-channel precision 0-5 V BMS cell simulator board: fitting the 16-bit TI ADS1158 in the footprint of the 24-bit ADS1258 readback ADC. Schematic of readback sheet 3-2 with the ADS1158 highlighted, resolution comparison, firmware detection by the ID register, what the alternate board can and cannot do, and the BOM change.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style>
<header class="band">
<h1>ADS1158 대체안</h1>
<p>리드백 ADC U1301을 ADS1258(24비트) 대신 같은 자리에 ADS1158(16비트)로 실장하는 대체안입니다. 바뀌는 부품은 U1301 하나이고, 나머지 회로와 PCB는 ADS1258을 쓰던 이전 기본 설계와 같습니다.</p>
</header>
<main>
<section class="band">
<div class="verdict">
<b>보관 자료: 이전 기본안(ADS1258) 기준입니다. 지금 보드에는 해당하지 않습니다.</b>
<ol>
<li>현재 기본 설계의 시트 3-2 리드백 ADC는 MCP3564R ×2(TSSOP-20, REF5030, RB_BIAS 1.2 V, 채널마다 OPA2333 버퍼)입니다. ADS1258 자리가 없고, ADS1158(VQFN-48)은 MCP3564R 자리에 실장할 수 없습니다.</li>
<li>이 폴더의 회로도와 BOM은 ADS1258 시절 기본 설계(출력 버퍼 BUF634A 등)에 D301 → VDDA, C_IM 10 nF만 더한 것입니다. 그 뒤의 변경(LMH6321 출력 버퍼, R_ADJ·DAC60508 전류 제한, TMP1075, 전원 변경 등)은 들어 있지 않습니다.</li>
<li>현재 회로와 부품은 <code>kicad/</code>와 <code>정밀출력보드_BOM.xlsx</code>를 보세요.</li>
</ol>
</div>
</section>
<section class="band">
<div class="verdict">
<b>ADS1158은 ADS1258 공급이 막혔을 때의 대체 부품입니다. 이 칩을 실장한 보드는 출력 감시·진단용으로만 씁니다.</b>
<ol>
<li>ADS1158은 ADS1258의 16비트 버전입니다. ADS1258 데이터시트의 ID 레지스터(09h)에서 ID4 비트가 두 칩을 구분합니다. 확인한 핀(1, 7, 8, 9, 41, 44)과 클럭 부품(32.768 kHz 수정, PLLCAP 22 nF)도 같습니다.</li>
<li>1 LSB가 약 133 µV이고, ÷2 네트워크 때문에 부하 전압으로는 약 0.27 mV입니다. 잡음이 1 LSB보다 작아 여러 번 읽어 평균을 내도 나아지지 않습니다. 그래서 1 mV 정확도 검증과 운전 중 DAC 자체 보정은 ADS1258 보드에서만 합니다.</li>
<li>펌웨어는 ID4 비트로 칩을 알아내 16비트 형식과 LSB 값으로 계산합니다. ADS1158 보드에서는 자체 보정을 끄고 판정 문턱을 0.5 mV 이상으로 둡니다.</li>
</ol>
</div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">분해능 비교</h2>
<div class="tw"><table>
<thead><tr><th></th><th>ADS1258 (이전 기본)</th><th>ADS1158 (대체)</th></tr></thead>
<tbody>
<tr><td><b>분해능</b></td><td>24비트, 1 LSB ≈ 0.5 µV</td><td>16비트, 1 LSB ≈ 133 µV (VREF/7800h 가정)</td></tr>
<tr><td><b>부하 전압 환산 (×2)</b></td><td>잡음 ≈ 6 µV rms (1.8 kSPS)</td><td>1 LSB ≈ 0.27 mV, 양자화 ±0.13 mV</td></tr>
<tr><td><b>여러 번 읽어 평균</b></td><td>효과 있음</td><td>효과 없음 (코드가 고정됨)</td></tr>
<tr><td><b>1 mV 검증</b></td><td>여유 충분</td><td>1 mV ≈ 4 LSB, 여유 부족</td></tr>
<tr><td><b>운전 중 DAC 자체 보정</b></td><td>가능 (DAC 1 LSB ≈ 76 µV보다 잘게 읽음)</td><td>불가</td></tr>
<tr><td><b>쓸 수 있는 일</b></td><td>정밀 리드백, 기록, 자체 보정</td><td>출력 감시, 단선·단락·전류 제한 진단 (0.3–0.5 mV급)</td></tr>
</tbody></table></div>
<p class="cap">기준 전압을 낮춰도 크게 나아지지 않습니다. 입력 차동 전압이 최대 약 2.55 V(÷2 후)라 VREF가 2.4 V 이상이어야 하기 때문입니다.</p>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">회로도 · 시트 3-2 (ADS1158 대체안)</h2>
<p class="lead">파란색 U_ADC만 바뀝니다. 핀 번호는 ADS1258 데이터시트 기준이고, ADS1158도 같은 배치로 그렸습니다. 채널마다 있는 ÷2 네트워크(RN_RB, C_RB)는 리드백 페이지 그림 1과 같습니다.</p>
<div class="fig"><div class="bar"><button type="button" class="zb" data-f="f1" aria-pressed="false">실제 크기로 보기</button></div>
<div class="frame" id="f1">{fig}</div>
<p class="cap">KiCad 프로젝트 BMS_AOUT_CH1_ADS1158(시트 3-2 U1301 = ADS1158IRTCR, 심볼 BMS:ADS1158)도 같은 연결로 만들었습니다. 연결 검사는 부품 217개, 핀 562개, 불일치 0건입니다.</p></div>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">펌웨어</h2>
<ol class="steps">
<li>리셋 후 ID 레지스터(09h)를 읽습니다. ID4 = 0이면 ADS1258, 1이면 ADS1158입니다.</li>
<li>ADS1158이면 채널 데이터를 16비트 2의 보수로 읽고 LSB = VREF / 7800h(ADS1158 데이터시트로 확인)로 계산합니다. V_LOAD = 2 × DIFFn은 같습니다.</li>
<li>ADS1158이면 DAC 자체 보정을 끄고, V_LOAD − V_SET 경고 문턱을 0.5 mV 이상으로 둡니다. 출하 보정은 외부 DMM 기준으로 합니다.</li>
<li>CLKSEL = Low(수정 + PLL), CLKIO 출력 끄기(CLKENB), 스위치 지연(DLY) 설정은 ADS1258과 같습니다.</li>
</ol>
</section>

<section class="band" style="padding-top:0">
<h2 class="sec">BOM</h2>
<div class="tw"><table>
<thead><tr><th>구분</th><th>기호</th><th>부품</th><th>사양</th><th>보드당</th><th>비고</th></tr></thead>
<tbody>
<tr class="rec"><td>교체</td><td><b>U_ADC (U1301)</b></td><td>TI ADS1158IRTCR</td><td>16비트 ΔΣ ADC, VQFN-48</td><td class="n">1</td><td>ADS1258IRTCR 자리에 그대로 실장</td></tr>
<tr class="del"><td>삭제</td><td>U_ADC (U1301)</td><td>TI ADS1258IRTCR</td><td>24비트 ΔΣ ADC, VQFN-48</td><td class="n">1</td><td>이전 기본 설계 부품</td></tr>
<tr><td>유지</td><td>그 밖의 모든 부품</td><td>RN_RB, OPA388 ×3, REF5040, 32.768 kHz 수정 등</td><td></td><td></td><td>기본 BOM과 같음</td></tr>
</tbody></table></div>
<p class="cap">엑셀 파일은 정밀출력보드_BOM_ADS1158.xlsx입니다. BOM 시트에서 U_ADC 행만 바꿨고, "ADS1158 대체" 시트에 교체·유지 부품과 비교표를 넣었습니다. 기본 설계 파일은 그대로 두었습니다.</p>
</section>

<section class="band" style="padding-top:0">
<div class="card"><h2>확인할 것</h2><ul>
<li>ADS1158 데이터시트로 나머지 핀 번호와 노출 패드 연결 (확인한 것: 1, 7, 8, 9, 41, 44, 수정·PLLCAP)</li>
<li>ADS1158 출력 형식과 LSB 크기(VREF/7800h 가정), 데이터율별 잡음, 이득 오차</li>
<li>가격과 납기</li>
</ul></div>
</section>
</main>
<script>{{
document.querySelectorAll('.zb').forEach(b=>b.addEventListener('click',()=>{{const f=document.getElementById(b.dataset.f);const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);f.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}}));
}}</script>
'''
open(sys.argv[1], 'w').write(html)
