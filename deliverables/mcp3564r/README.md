# MCP3564R 2개 리드백 검토

Microchip MCP3564R(24비트 ΔΣ, 입력 8개 = 차동 4쌍, MUX·SCAN, 내부 클록)을 리드백 ADC로 쓰는 검토안입니다. 채널마다 입력 2개(차동 1쌍)를 전압 측정에만 쓰므로 칩 하나가 4채널, 칩 2개가 8채널을 읽습니다. 값은 Microchip MCP3561/2/4R 데이터시트 DS20006391C로 확인했습니다.

> **본 설계에 반영됨:** 이 안을 기본 설계에 채택했습니다. `deliverables/kicad`(KiCad), `deliverables/unified`(통합 회로도), `deliverables/readback`(리드백 설명), `deliverables/정밀출력보드_BOM.xlsx`가 MCP3564R 2개 기준입니다. 이 폴더는 검토 기록으로 남깁니다. 본 BOM에는 U_BIAS 디커플링 C(U_BIAS) 0.1µF(C1326)를 한 줄 더 넣었습니다. REF5030 출력 용량(약 30 µF, 데이터시트 범위 1–50 µF 안) 확인 결과와 C_RR1 직렬 R_RR1 1 Ω 옵션(R1305)도 본 설계에만 반영했습니다.
>
> **최종 결정:** 리드백 ADC는 MCP3564R ×2로 확정했습니다. 비교 대상이던 MCP3465RT안(`mcp3465rt/`), ADS1158 대체안(`ads1158/`), 외부 MUX안(`readback_extmux/`)은 사용하지 않으며 `deliverables/archive/`로 옮겼습니다.

## 결론

- **MCP3465RT 8개보다 싸고 정확합니다.** 채널별 ADC 안 중에서는 이쪽을 권장합니다.
- **칩 값:** 2 × 약 $4.1 ≈ $8–10입니다(MCP3465RT 8개는 약 $11–16). CS 2개는 MCU GPIO로 직접 주므로 74LVC138 디코더가 빠지고, ADC 디커플링도 2개분으로 줄어듭니다.
- **잡음:** 이득 ×1, OSR 4096에서 2.98 µVrms, 부하 기준 6.0 µVrms입니다(16회 평균 1.5 µVrms). 운전 중 DAC 자체 보정(DAC 1 LSB 76 µV)이 가능합니다.
- **오차(부하 기준):** 오프셋 ±1.7 µV(AZ_MUX = 1), 이득 드리프트 최대 0.2 mV/20 °C, INL ±84 µV, REF5030 약 0.3 mV/20 °C. 이득 오차 ±3 %는 2점 교정으로 없앱니다.
- **단점:** 칩마다 4쌍을 SCAN으로 순차 변환해 채널당 갱신이 약 30 Hz(OSR 4096, AZ_MUX 켬)입니다. 내부 RC 클록은 3.3–6.6 MHz라 칩마다 약 20–40 Hz로 다릅니다. 8개 입력을 모두 써서 전류용 입력은 남지 않으므로 전류는 MCU ADC(I_MON_CH1, 시트 2의 R_IM 1 kΩ + C_IM 10 nF = 15.9 kHz 필터, D_IM 클램프 → VDDA)로 읽습니다.
- **채널마다 1개씩 두는 경우:** MCP3564R을 채널마다 하나씩 두면 입력 6개가 놀고 칩 값이 8 × $4가 됩니다. 이 경우에는 입력 2개짜리 24비트 MCP3561R이 맞습니다.

## 회로

| 항목 | 내용 |
|---|---|
| 앞단 (채널마다) | RN_RB ÷2 (RB_BIAS 1.2 V) → OPA2333 듀얼 버퍼 → 100 Ω + 10 nF C0G → ADC_P_CHn / ADC_N_CHn |
| U_ADCA | 채널 1–4: CH0/1, CH2/3, CH4/5, CH6/7 |
| U_ADCB | 채널 5–8, 같은 순서 |
| 기준 | REF5030 3.0 V → REFIN+/OUT (내부 기준 끔), REFIN− → AGND |
| 디지털 | SPI 공용, ADC_CSA/ADC_CSB (GPIO), ADC_IRQA/B → MCU (IRQ_MODE = 01 푸시풀, 풀업 없음), MCLK 10 kΩ 풀다운 (CLK_SEL 기본 00 = 외부 클록 입력) |
| 디커플링 (ADC마다) | AVDD 0.1 µF + 1 µF, DVDD 0.1 µF + 10 µF, REFIN+ 0.1 µF + 10 µF |
| 핀 (TSSOP-20, 표 3-1) | 1 AVDD, 2 AGND, 3 REFIN−, 4 REFIN+/OUT, 5–12 CH0–CH7, 13 CS, 14 SCK, 15 SDI, 16 SDO, 17 IRQ/MDAT, 18 MCLK, 19 DGND, 20 DVDD |
| 전원 | TLV76733 +3V3_ADC |

버퍼는 채널마다 필요합니다. MCP3564R은 MUX 출력 핀이 없고, 입력 임피던스가 이득 ×1에서 차동 260 kΩ(스위치드 커패시터)라 100 kΩ 네트워크에 직접 물릴 수 없습니다.

## 레지스터 설정 (두 칩 같음)

| 레지스터 | 값 | 내용 |
|---|---|---|
| CONFIG1 (0x2) | 0x1C | PRE = 1, OSR = 4096 |
| CONFIG2 (0x3) | 0x8F | BOOST ×1, GAIN ×1, AZ_MUX = 1 |
| CONFIG3 (0x4) | 0xF0 | 연속 SCAN, DATA_FORMAT = 11 (채널 ID 포함) |
| IRQ (0x5) | 0x06 | IRQ 출력, 비활성 High 푸시풀, 빠른 명령 켬 |
| SCAN (0x7) | 0x600F00 | DLY = 32 DMCLK, 차동 A–D |
| TIMER (0x8) | 0x000000 | 주기 사이 지연 없음 |
| CONFIG0 (0x1, 마지막) | 0x63 | VREF_SEL = 0 외부 기준, CLK_SEL = 10 내부 RC, 변환 시작 |

두 칩 모두 SPI 주소 01(기본 주문품)이라 CS를 따로 씁니다. V_LOAD = 2 × 코드 × VREF / 2²³.

## 파일

| 파일 | 내용 |
|---|---|
| mcp3564r_review.html | 검토 페이지 (결론, 비교표, 회로도 3장, 정확도, 펌웨어, BOM) |
| fig1.svg | 채널마다 앞단 (×8) |
| fig2.svg | U_ADCA (U_ADCB 동일) |
| fig3.svg | 공용: REF5030, RB_BIAS 1.2 V, +3V3_ADC, CS 연결 |
| 정밀출력보드_BOM_MCP3564R.xlsx | 전체 BOM(시트 3-2 = 이 안) + "MCP3564R 검토" 시트 |
| fig_m3564.py, page_mcp3564r.py, lib.py, css.txt, extra.css | 그림·페이지 생성 |
| make_bom_mcp3564r.py, add_review_sheet.py | BOM 생성(작업 폴더 기준 경로 `m3564/`), 검토 시트 추가 |
| kicad/ | KiCad 프로젝트 BMS_AOUT_CH1_MCP3564R (생성기 gen_mcp3564r.py, PDF, 넷리스트, expected.json, check_netlist.py) |

## KiCad

`kicad/BMS_AOUT_CH1_MCP3564R`은 검토 당시 기본 채널 1 프로젝트(ADS1258, 출력 버퍼 BUF634A)에서 시트 3-1과 3-2만 바꾼 검토용 프로젝트입니다. 현재 회로는 `../kicad`입니다.

- 이 리드백 회로는 본 설계에 반영됐고, 그 뒤 본 설계에서만 바뀐 점은 U1303 REF5030AIDR → REF5030IDR(고정밀 등급)과 R1305 1 Ω(REF_ADC 10 µF 직렬 ESR, 넷 `REF_ADC_ESR`) 추가, INA188ID → INA188IDR(릴 주문 번호)입니다.
- 다른 시트는 검토 당시 그대로라 현재 설계와 다릅니다(LMH6321 출력 버퍼, 고정 220 mA 전류 제한·채널 LDO EN, TMP1075, 음전원·3.3 V 전원 변경 등, 본 설계에만 있는 부품 45개). D301 → VDDA와 C309 C_IM만 나중에 맞췄습니다.

- 시트 3-1: RN_RB(RB_BIAS 1.2 V) 뒤에 U502 OPA2333, R511/R512 100 Ω, C508 10 nF, C509 → ADC_P_CH1 / ADC_N_CH1
- 시트 3-2: U1301 U_ADCA, U1302 U_ADCB(MCP3564R, 심볼 BMS:MCP3564R), U1303 REF5030, U1304 RB_BIAS 버퍼, U1305 TLV76733 +3V3_ADC
- 재생성: `python3 gen_mcp3564r.py BMS_AOUT_CH1_MCP3564R` → `kicad-cli sch export netlist` → `python3 check_netlist.py BMS_AOUT_CH1_MCP3564R.net expected.json`
- 연결 검사: 부품 225개, 핀 581개, 불일치 0건. 단일 노드 넷은 MCU 쪽(ADC_CSA/B, ADC_IRQA/B 등)과 채널 2–8 입력(ADC_P/N_CH2–8)뿐입니다.

## 남은 확인

- ~~REF5030 등급(A/B)별 온도계수와 허용 출력 용량~~ → 본 설계에서 고정밀 등급 REF5030IDR(최대 3 ppm/°C)로 정했고, 출력 용량 약 30 µF는 데이터시트 범위(1–50 µF) 안입니다(`../kicad/README.md`).
- 50/60 Hz 제거가 필요하면 4.9152 MHz 외부 클록 하나를 두 칩 MCLK에 넣고 CLK_SEL = 00 (R_MCLK 대신)
- 가격·납기 (검색: Octopart MCP3564R-E/ST $4.12, DigiKey UK MCP3564RT-E/NC £4.06)
- 데이터시트 PDF는 저작권 때문에 저장소에 넣지 않았습니다.
