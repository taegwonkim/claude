import json, sys
svg = open(sys.argv[1]).read(); out = sys.argv[2]
res = json.load(open(sys.argv[1] + '.json'))
html = f'''<title>채널 1 통합 회로도</title>
<meta name="claude:search" content="One continuous wired schematic of channel 1 of an 8-channel precision analog output board, combining the reference buffer, DAC and precision loop, current limit, output buffer with protection, 4-wire sense input and the readback path with per-channel OPA2333 buffers into two Microchip MCP3564R delta-sigma ADCs with an independent REF5030 reference. Every signal is drawn as a real wire instead of sheet-to-sheet labels, with power rails, grounds and decoupling shown as symbols. A wide engineering drawing that can be zoomed and scrolled.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light;--bg:#ffffff;--ink:#0d1222;--mut:#5a6275;--line:#d5dbea;--pane:#eef2ff;--strip:#1240e0;
--w:#1b2a6b;--pt:#7a1f2b;--ic:#fff7d6;--icl:#8a6a00;--rail:#b4361d;--gnd:#226b3a;--gp:#6b3a8a;--flag:#0f6c7a;--dot:#1b2a6b;--cab:#9aa3b5;--reg:#c4cce0;--treg:#7480a0;--dnp:#a0a6b4}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{color-scheme:dark;--bg:#0a0d18;--ink:#e8ecf8;--mut:#9aa4bd;--line:#26304a;--pane:#121a33;--strip:#2a55ff;
--w:#9fb4ff;--pt:#ff9aa6;--ic:#2a2410;--icl:#e8c75a;--rail:#ff8a6a;--gnd:#6fd391;--gp:#d19bf2;--flag:#5fd0e0;--dot:#c9d6ff;--cab:#5b6580;--reg:#2c3654;--treg:#7d89ab;--dnp:#5d6478}}}}
:root[data-theme=dark]{{color-scheme:dark;--bg:#0a0d18;--ink:#e8ecf8;--mut:#9aa4bd;--line:#26304a;--pane:#121a33;--strip:#2a55ff;
--w:#9fb4ff;--pt:#ff9aa6;--ic:#2a2410;--icl:#e8c75a;--rail:#ff8a6a;--gnd:#6fd391;--gp:#d19bf2;--flag:#5fd0e0;--dot:#c9d6ff;--cab:#5b6580;--reg:#2c3654;--treg:#7d89ab;--dnp:#5d6478}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(20px,3vw,40px);padding-left:max(4vw,16px,env(safe-area-inset-left,0px));padding-right:max(4vw,16px,env(safe-area-inset-right,0px))}}
header{{background:var(--strip);color:#fff}}
header h1{{font:600 clamp(28px,4vw,44px)/1.05 "Space Grotesk",Inter,sans-serif;margin:0 0 10px}}
header p{{margin:0;max-width:80ch;color:#dfe6ff}}
.bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}}
button{{font:500 15px Inter,sans-serif;min-height:44px;padding:0 16px;border-radius:6px;border:1px solid var(--line);background:var(--pane);color:var(--ink);cursor:pointer}}
button[aria-pressed=true]{{background:var(--strip);color:#fff;border-color:var(--strip)}}
button:focus-visible{{outline:3px solid var(--strip);outline-offset:2px}}
.stat{{font-size:14px;color:var(--mut)}}
.frame{{overflow:auto;border:1px solid var(--line);border-radius:8px;background:var(--bg);max-height:88vh}}
.frame svg{{display:block;width:100%;height:auto}}
.frame.big svg{{width:2560px;max-width:none}}
.leg{{display:flex;flex-wrap:wrap;gap:8px 22px;font-size:14px;color:var(--mut);margin-top:12px}}
.leg span{{display:inline-flex;gap:8px;align-items:center}}
.leg svg{{width:34px;height:22px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px}}
.card{{background:var(--pane);border:1px solid var(--line);border-radius:8px;padding:16px 18px}}
.card h2{{font:600 18px/1.3 "Space Grotesk",Inter,sans-serif;margin:0 0 8px}}
.card ul{{margin:0;padding-left:18px;display:grid;gap:6px;font-size:15px}}
code{{font:14px "JetBrains Mono",monospace;overflow-wrap:anywhere}}
#sch .w{{fill:none;stroke:var(--w);stroke-width:2}}
#sch .pt{{fill:none;stroke:var(--pt);stroke-width:2}}
#sch .pt.body{{fill:var(--bg)}}
#sch .fillw{{fill:var(--pt)}}
#sch .plate{{stroke-width:3}}
#sch .dnp{{stroke:var(--dnp)}}
#sch .x{{stroke:var(--rail);stroke-width:2}}
#sch .ic{{fill:var(--ic);stroke:var(--icl);stroke-width:2}}
#sch .rail{{fill:none;stroke:var(--rail);stroke-width:2}}
#sch .gnd{{fill:none;stroke:var(--gnd);stroke-width:2}}
#sch .gndp{{fill:none;stroke:var(--gp);stroke-width:2}}
#sch .gndp.fillp{{fill:var(--gp)}}
#sch .flag{{fill:var(--bg);stroke:var(--flag);stroke-width:1.6}}
#sch .dot{{fill:var(--dot)}}
#sch .cable{{fill:none;stroke:var(--cab);stroke-width:3;stroke-dasharray:10 5}}
#sch .load{{fill:var(--pane);stroke:var(--cab);stroke-width:2}}
#sch .term{{fill:var(--cab)}}
#sch .reg{{fill:none;stroke:var(--reg);stroke-width:1.2;stroke-dasharray:6 5}}
#sch text{{font-family:Inter,system-ui,sans-serif;fill:var(--ink)}}
#sch .treg{{font-size:13px;fill:var(--treg);font-weight:600}}
#sch .tn{{font-size:12.5px;font-weight:600;fill:var(--pt)}}
#sch .ti{{font-size:14px;font-weight:600;fill:var(--icl)}}
#sch .tv{{font-size:11.5px;fill:var(--ink)}}
#sch .tr{{font-size:10.5px;fill:var(--mut)}}
#sch .tp{{font-size:10.5px;fill:var(--icl);font-weight:500}}
#sch .tps{{font-size:15px;fill:var(--icl);font-weight:600}}
#sch .tpn{{font-size:9.5px;fill:var(--mut)}}
#sch .trl{{font-size:11px;fill:var(--rail);font-weight:600}}
#sch .tf{{font-size:11px;fill:var(--flag);font-weight:600}}
#sch .tnet{{font-size:11px;fill:var(--w);font-style:italic}}
#sch .th{{font-size:14px;font-weight:600;fill:var(--ink)}}
</style>
<header class="band">
<h1>채널 1 통합 회로도</h1>
<p>시트 1-1, 1, 2, 3, 3-1, 리드백 ADC 시트 3-2와 채널 LDO 시트 4, 채널 전원 필터(시트 5-3)를 한 장으로 이어 그렸습니다. 보드에 하나 있는 온도 센서(U402 TMP1075)도 함께 넣었습니다. 신호는 모두 실제 선으로 연결했고, 전원과 접지만 기호로 표시했습니다. 부품 이름은 HTML 회로도·BOM 기호, 회색 글자는 KiCad 부품 번호입니다.</p>
</header>
<main class="band">
<div class="bar">
<button id="zoom" type="button" aria-pressed="false">실제 크기로 보기</button>
<span class="stat">연결 검사: 부품 {res["parts"]}개, 핀 {res["pins"]}개, KiCad 넷리스트와 불일치 {len(res["errors"])}건</span>
</div>
<div class="frame" id="frame">{svg}</div>
<div class="leg">
<span><svg viewBox="0 0 34 22"><path d="M2 11H32" stroke="var(--w)" stroke-width="2"/><circle cx="17" cy="11" r="3.6" fill="var(--dot)"/></svg>점 = 연결</span>
<span><svg viewBox="0 0 34 22"><path d="M2 14H10a7 7 0 0 1 14 0H32M17 2V22" fill="none" stroke="var(--w)" stroke-width="2"/></svg>넘는 선 = 연결 안 됨</span>
<span><svg viewBox="0 0 34 22"><path d="M17 2V10M6 10H28M10 15H24M14 20H20" fill="none" stroke="var(--gnd)" stroke-width="2"/></svg>AGND (정밀 접지)</span>
<span><svg viewBox="0 0 34 22"><path d="M17 2V8" stroke="var(--gp)" stroke-width="2"/><path d="M6 8H28L17 20Z" fill="var(--gp)"/></svg>GND_PWR (출력 전류 귀환)</span>
<span><svg viewBox="0 0 34 22"><path d="M17 20V8M7 8H27" fill="none" stroke="var(--rail)" stroke-width="2"/></svg>전원 레일</span>
<span><svg viewBox="0 0 34 22"><path d="M28 11l-6 -7h-20v14h20z" fill="none" stroke="var(--flag)" stroke-width="1.6"/></svg>MCU·다른 채널로 나가는 신호</span>
<span><svg viewBox="0 0 34 22"><path d="M2 11H32" stroke="var(--cab)" stroke-width="3" stroke-dasharray="7 4"/></svg>케이블 (PCB 밖)</span>
</div>
</main>
<section class="band" style="padding-top:0">
<div class="grid">
<div class="card"><h2>신호 흐름</h2><ul>
<li>REF5040 → U_RB 버퍼 → <code>VREF_BUF_A</code> 4.096 V → DAC8830 VREF, V_LIM 분압기, 다른 3채널</li>
<li><b>U_RB 버퍼 점검(OPA189):</b> 입력 4.096 V는 공통모드 상한 6.5 V 안, 직류 오차 합계 DAC 0.1 LSB 미만, 위상 여유 최소 70°. DAC 코드 변경 시 다른 채널 VREF가 최대 약 220 µV 흔들리고 약 3 ms 안에 0.1 LSB 아래로 돌아옵니다.</li>
<li><b>REF5040 데이터시트 확인:</b> 고정밀 등급 ±0.05 %, 최대 3 ppm/°C(출력 5 V에서 15 µV/°C). NR 1 µF, 출력 10 µF + 직렬 1 Ω(ESR 1–1.5 Ω 권장, 1.5 Ω 이하 안정) 모두 권장값입니다. 기동은 약 1.6 ms.</li>
<li><b>DAC8830 데이터시트 확인:</b> 핀 배치 확인. 1 LSB = 출력 78 µV, ID 등급 INL ±4 LSB(출력 ±0.31 mV). 출력 임피던스 6.25 kΩ은 코드와 무관하며 ±30 %여도 전류 제한 루프 여유는 그대로입니다. 기준 입력은 최소 9 kΩ이고 코드에 따라 바뀌므로 <code>VREF_BUF_A</code>는 스타 지점에서 DAC마다 따로 배선하고, VREF 핀 옆에 C_VREF 100 nF와 C_VREF2 10 µF(데이터시트 권장, U_RB 위상 여유 약 80°)를 둡니다.</li>
<li>DAC_OUT → U3 (+입력). U3 출력 DRV → R_IN(2.2 kΩ ∥ C_FF 2.2 nF) → R_VIN 100 Ω → LMH6321 → R_CS 0.5 Ω → NODE_P → F1 → J1 F+</li>
<li>부하 단자 S± → 보호·필터 → INA188 (G = 1) → <code>V_SENSE</code> → Rf 2.5 kΩ → U3 (−입력). V_SENSE = 1.25 × V_DAC</li>
<li><b>INA188 데이터시트 점검:</b> 입력 공통모드 −3.2–7.5 V 안(이득 1이라 내부 노드 제약 없음). 보정 뒤 남는 오차는 이득 드리프트 최대 5 ppm/°C(5 V에서 25 µV/°C)와 비선형성 8 ppm. 그림 15의 1.5–2 MHz 피킹을 넣어도 루프 위상 여유 60°로 같음. REF는 AGND에 짧게, 입력 직렬 1 kΩ은 초퍼 펄스 필터와 입력 보호를 겸합니다.</li>
<li>부하 단자 S± → RN_RB(100 kΩ×4, RB_BIAS 1.2 V 주위 ÷2)·C_RB → <code>RB_P/RB_N_CH1</code> → U502 OPA2333 버퍼 2개 → 100 Ω·10 nF → <code>ADC_P/ADC_N_CH1</code> → U_ADCA(MCP3564R) CH0/CH1 차동 (시트 3-2): 부하 전압을 루프와 따로 측정, V_LOAD = 2 × V<sub>CH0−CH1</sub>. 채널 1–4는 U_ADCA, 5–8은 U_ADCB가 읽고, 기준은 DAC와 별개인 REF5030(REF_ADC 3.0 V), 전원은 TLV76733(+3V3_ADC)입니다. NODE_P → R_MON ÷2.5 → <code>V_P_MON_CH1</code> → STM32 ADC</li>
<li>R_CS 양단 → INA181 (×20) → I_MON 10 V/A → U7 적분기. 제한값은 I_LIM = V_LIM / 10 Ω = 220 mA로 고정이고(V_LIM 2.200 V = 4.096 V × 12.3k / 22.9k, R1 10.6 kΩ·R2 12.3 kΩ 0.1 %), 전류가 이를 넘으면 U7 출력이 내려가 D5·R_CL로 DAC_OUT을 끌어내림. 오차 포함 212.6–227.4 mA. 펌웨어는 제한값을 바꾸지 않고, 허용값(사용자 설정·TMP1075 온도 기준 열 한계)을 100 ms 넘으면 채널을 끔(<code>firmware/thermal_vlim.md</code>)</li>
<li>+12V_ISO → FB_IN → TLV76701 U8a → 10.5 V → FB_OUT → <code>+10V5_CH1</code>(LMH6321 V+, R_CL) (시트 4). EN은 MCU GPIO <code>LDO_EN_CH1</code>이고 R_EN 100 kΩ이 GND_PWR로 당김: High(≥ 1.2 V)면 켜짐, Low(≤ 0.4 V)면 LDO가 꺼지고 출력 풀다운으로 +10V5_CH1이 방전되어 채널이 꺼짐. MCU 리셋·부팅 중에는 GPIO가 Hi-Z라 모든 채널이 꺼진 채로 있음(TLV767 데이터시트 SLVSE84D)</li>
<li>채널 아날로그 전원 (시트 5-3): 보드 공용 레일 <code>+9V_A</code>(U9)·<code>+5V_A</code>(U10)·<code>−3V3_A</code>(U2b TPS7A3001)를 채널마다 10 Ω + C 필터로 나눠 <code>_CH1</code> 레일을 만듦. R_F1 + C_F1 22 µF·C_F2 100 nF → <code>+9V_A_CH1</code>, R_F3 + 10 µF → <code>+5V_A_CH1</code>, R_F2 + 10 µF → <code>−3V3_A_CH1</code>. LDO는 보드에 하나씩이고 필터만 채널마다 있음(보드에 8세트)</li>
<li>I_MON → R_IM 1 kΩ → <code>I_MON_CH1</code> → STM32 ADC. 핀 옆 C_IM 10 nF C0G(15.9 kHz 저역 통과)와 D_IM BAT54S(VDDA·AGND 클램프)</li>
</ul></div>
<div class="card"><h2>배치할 때 지킬 점</h2><ul>
<li>GND_PWR와 AGND는 보드 전체에서 NT1001(시트 5-3, U9·U10 입력 커패시터 접지 옆) 한 점에서만 만납니다. 채널마다 묶지 않습니다.</li>
<li>Rf, Rg, Cc, R_HF, C_HF는 U3 −입력 핀 바로 옆에 둡니다. R_VIN은 LMH6321 VIN 핀 바로 옆에 둡니다. V_SENSE는 R_CS·LMH6321 출력 동박에서 떨어뜨려 배선합니다.</li>
<li>INA181 입력은 R_CS 양단에서 켈빈으로 따로 뽑습니다. 입력에 직렬 저항은 넣지 않습니다(바이어스 전류 최대 약 75 µA가 이득 오차를 만듦).</li>
<li><b>INA181 데이터시트 확인:</b> 이득 오차 ±1 %, 오프셋 ±500 µV는 루프 제한 오차(이득 ±2.7 %, 오프셋 포함 ±1.5 mA)에 들어가 제한은 212.6–227.4 mA입니다. R_CL 14.7 kΩ으로 LMH6321 CL(전 온도 266–316 mA)의 하한을 루프 제한 최대(R_CS 온도 계수 포함 약 227 mA)보다 약 39 mA 위에 둡니다. 실제 주파수 특성(약 4 MHz 두 번째 극점, 출력 임피던스)을 넣어도 전류 제한 루프 위상 여유 변화는 1° 미만입니다.</li>
<li>J1 배선은 F+/F−, S+/S−를 각각 꼬은 2쌍으로 합니다.</li>
<li>F−는 채널마다 따로 보내 DUT GND 단자에서 묶고(단자 앞 5 cm 이내), S−는 같은 볼트에 별도 링 단자로 체결합니다. 보드 쪽은 F− 핀마다 받아 커넥터 옆에서 GND_PWR 평면에 묶고 AGND와는 연결하지 않습니다.</li>
</ul></div>
<div class="card"><h2>이어 그리며 확인한 점</h2><ul>
<li><b>출력 버퍼 LMH6321(BUF634A 대체):</b> SO PowerPAD-8(DDA), 노출 패드는 V−(−3.3 V)라 GND가 아닌 −3.3 V 동박에 열 비아(0.3 mm, 3×3 이상)로 붙입니다. RθJA 37.8 °C/W(실장 동박 넓히면 약 30 °C/W). 300 mA에서 출력이 V+보다 최대 4.1 V 낮아 V+를 9 V → 10.5 V(+10V5_CH1)로 올렸습니다. 200 mA·출력 0–2.5 V에서 1.75–2.2 W, TA 50 °C면 TJ 약 102–133 °C입니다.</li>
<li><b>LMH6321 보호:</b> CL 핀 R_CL 14.7 kΩ(+10V5_CH1) → 하드웨어 제한 약 286 mA(전 온도 266–316 mA, 루프 제한 최대 약 227 mA보다 위). EF(열 차단 시 Low)는 채널마다 BUF_EF_N_CH1..8로 나눠 R_EF 10 kΩ로 +3V3_D에 풀업, MCU GPIO로 받습니다. 펌웨어는 켜진 채널의 EF만 10 ms마다 읽어 Low인 채널만 끕니다. R_IN 2.2 kΩ은 출력이 꺼졌을 때 입력 클램프 전류를 2 mA 이하로 막고, C_FF 2.2 nF는 입력 용량 3.5 pF와의 극점을 없앱니다.</li>
<li><b>루프 안정성:</b> C_HF를 노드 P에 직결하면 OPA189 개방 출력 임피던스(1 MHz 380 Ω)·Cc와 노드 P 극점(버퍼 출력 5 Ω + R_CS, TVS 용량)이 고주파 루프에 함께 들어가 교류 해석에서 위상 여유가 음수였습니다(BUF634A도 같음). C_HF에 R_HF 1 kΩ을 직렬로 넣어 최악 조건에서 위상 여유 60°, 교차 약 7 MHz입니다. 0.1 % 정착 약 40 µs(부하 25 Ω, 100 nF), 부하에 10 µF 세라믹이 직결되면 오버슈트가 커지므로(약 70 %) 시제품에서 부하별 스텝 응답을 확인합니다.</li>
<li><b>전류 제한 루프:</b> 적분기 C_I만으로는 부하가 단락에 가까울수록 루프 이득이 커져 위상 여유가 12°(0.05 Ω)까지 떨어졌습니다. C_I와 직렬로 R_I 2.2 kΩ(영점 7.2 kHz)을 넣어 0.05–20 Ω, 10 µF 충전 상태에서 위상 여유 92° 이상입니다. R_I를 10 kΩ 이상으로 키우면 용량성 부하에서 다시 나빠집니다.</li>
<li><b>적분기 포화 방지:</b> 평소 U302 출력은 +8.9 V 쪽에 포화해 단락 직후 D201이 켜지기까지 1.8–3.1 ms 걸렸습니다. R_CP1 1 kΩ/R_CP2 1 kΩ 분압 + D_CP BAS116(ILIM_INT로) 클램프로 ILIM을 (V_LIM + Vf) × 2.0 = 약 5.0–6.8 V에 묶어 약 0.4–1.5 ms로 줄입니다(적분기가 내려오는 속도 약 4.6–6.6 V/ms). 평소 클램프 루프 위상 여유는 최소 49.6°입니다(<code>analysis/ilim_adj.py</code>). 그동안 전류는 LMH6321 제한(약 286 mA)이 막습니다. 제한 중에는 D_CP가 역바이어스라 정밀도 영향이 없습니다(BAS116-Q 데이터시트 순방향 전압으로 확인).</li>
<li><b>D2 SMA6J6.0A:</b> 4선식 보정으로 NODE_P가 5.12 V보다 높아질 수 있습니다(케이블·F1 전압강하). 그래서 VRM 6.0 V, 누설 최대 20 µA(25 °C)·50 µA(85 °C)인 ST SMA6J6.0A를 씁니다. 이전 SMAJ5.0A는 VRWM 5.0 V에 누설 최대 800 µA라 I_MON 오차가 컸습니다.</li>
<li>INA181은 단방향이라 출력이 전류를 끌어들이는(싱크) 동안 I_MON은 0으로 읽힙니다. 싱크 전류는 이 회로가 제한하지 않습니다.</li>
</ul></div>
</div>
</section>
<script>{{
const b=document.getElementById('zoom'),fr=document.getElementById('frame');
b.addEventListener('click',()=>{{const on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);fr.classList.toggle('big',on);b.textContent=on?'화면에 맞추기':'실제 크기로 보기';}});
}}</script>
'''
open(out, 'w').write(html)
