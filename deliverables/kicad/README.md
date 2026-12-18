# BMS_AOUT_CH1 — KiCad 회로도 (1채널 정밀 출력부와 보드 전원)

HTML 회로도의 시트 1-1, 1, 2, 3, 3-1, 3-2, 4, 5, 5-1–5-5를 KiCad 7 회로도로 옮긴 것입니다. Altium Designer로 가져가는 용도입니다.

## 파일

| 파일 | 내용 |
|---|---|
| `BMS_AOUT_CH1/BMS_AOUT_CH1.kicad_pro` | KiCad 프로젝트 |
| `BMS_AOUT_CH1/BMS_AOUT_CH1.kicad_sch` | 최상위 시트 (하위 시트 13장) |
| `BMS_AOUT_CH1/ref.kicad_sch` | 시트 1-1 기준전압과 버퍼 (U101–, C101–, R101–) |
| `BMS_AOUT_CH1/dac_loop.kicad_sch` | 시트 1 DAC와 정밀 루프 (2xx) |
| `BMS_AOUT_CH1/ilim.kicad_sch` | 시트 2 정밀 전류 제한 (3xx) |
| `BMS_AOUT_CH1/output.kicad_sch` | 시트 3 출력 버퍼와 보호 (4xx) |
| `BMS_AOUT_CH1/sense.kicad_sch` | 시트 3-1 4선식 Sense 입력과 리드백 ÷2 네트워크 RN_RB(R507–R510)/C_RB, V_P_MON 분압 (5xx) |
| `BMS_AOUT_CH1/readback.kicad_sch` | 시트 3-2 리드백 ADC, Microchip MCP3564R ×2 (U_ADCA 채널 1–4, U_ADCB 채널 5–8) + REF5030 3.0 V·RB_BIAS 1.2 V·+3V3_ADC LDO (13xx, 보드 1장에 1개, A2 용지) |
| `BMS_AOUT_CH1/ldo_ch.kicad_sch` | 시트 4 채널별 +9V LDO, TLV76701 (6xx) |
| `BMS_AOUT_CH1/power.kicad_sch` | 시트 5 전원 분배 (7xx) |
| `BMS_AOUT_CH1/pwr_in.kicad_sch` | 시트 5-1 +12V 입력 보호 (8xx) |
| `BMS_AOUT_CH1/iso.kicad_sch` | 시트 5-2 절연 모듈과 입출력 필터 (9xx) |
| `BMS_AOUT_CH1/ldo_a.kicad_sch` | 시트 5-3 +9V_A·+5V_A 저잡음 LDO (10xx, U9 = U1001, U10 = U1021) |
| `BMS_AOUT_CH1/neg.kicad_sch` | 시트 5-4 음전원 (11xx) |
| `BMS_AOUT_CH1/p3v3.kicad_sch` | 시트 5-5 2차측 3.3V 벅 + LDO (12xx) |
| `BMS_AOUT_CH1/BMS.kicad_sym`, `sym-lib-table` | 프로젝트 전용 심볼 라이브러리 (외부 라이브러리 불필요) |
| `BMS_AOUT_CH1.pdf` | 회로도 PDF |
| `BMS_AOUT_CH1.net` | KiCad 넷리스트 (검증용) |
| `gen_bms_aout_ch1.py`, `check_netlist.py` | 생성·검증 스크립트 |

## 작성 방식

- 연결은 핀마다 짧은 선과 넷 라벨·전원 기호로 했습니다 (라벨 연결 방식). 시트 간 연결은 전역 라벨입니다.
- 부품 번호는 시트별 100단위입니다. HTML 회로도·BOM의 기호는 각 부품의 `Design_Name` 필드에 있습니다 (예: R403 = R_CS).
- 미실장(DNP): C405(C_OUT), C906(C_Y, 옵션). R505·R506(R_MON)은 15 kΩ/10 kΩ(÷2.5)으로 바꿔 실장합니다.

### 전원 넷 구조

| 넷 | 출처 | 쓰는 곳 |
|---|---|---|
| `+12V_IN` → `+12V_PRI` | 보드 입력 커넥터(이 프로젝트 밖) → F801 F_IN → Q801 Q1 역접속 보호 (시트 5-1) | 입력 필터(5-2), R_P(5) |
| `+12V_PRI`/`PGND` → `+12V_ISO`/`GND_PWR` | L901 → C901 → L902 → U12 PS901 → L903 → L904 → C912 (시트 5-2) | 2차측 전체 |
| `+12V_ISO` | 시트 5-2 | U601 TLV76701 (4), U9·U10 (5-3), U13 (5-4), U16 (5-5) |
| `+10V5_CH1` | U601 TLV76701 10.5 V (R601 243k / R602 20.0k) → FB602 (시트 4) | LMH6321 V+, R401 R_CL (시트 3) |
| `+9V_A` → `+9V_A_CH1` | U1001 U9 출력 (시트 5-3) → R701 R_F1 10Ω + C703/C704 | OPA189 ×3, REF5040, INA188, BAV199 |
| `+5V_A_LDO` → `+5V_A` → `+5V_A_CH1` | U1021 U10 출력 (시트 5-3) → FB701 FB1 → R702 R_F3 10Ω + C705 | DAC8830, INA181 |
| `-3V3` → `-3V3_A_CH1` | U13 PS1101 −5V → U1101 U2 TPS7A3001 (시트 5-4) → R703 R_F2 10Ω + C706 | `-3V3`: LMH6321 V−·PowerPAD, `-3V3_A_CH1`: OPA189·INA188 음전원 |
| `+12V_PRI` → `+3V3_P` | 시트 5-1 → R704 R_P 47Ω → U701 TPS7A4901 (U15) | 절연기 VCC1 (시트 5-6) |
| `+4V0_SW` → `+3V3_D` | U1201 U16 TPS62933F 벅 4.0 V → FB_POST → U1202 U11 TLV76733 (시트 5-5) | STM32H7, 절연기 VCC2, D301 클램프 |
| `+3V3_DA`, `VDDA` | `+3V3_D` → FB_D / FB_A (시트 5-5) | 정밀부 로직, STM32H7 VDDA |
| `+5V_A` → `+3V3_ADC` | U1305 U_LDOA TLV76733 (시트 3-2) | U1301·U1302 MCP3564R AVDD/DVDD, U1304 OPA388 U_BIAS (시트 3-2), 채널마다 U502 OPA2333 (시트 3-1) |
| `PGND` / `PGND_M` / `GND_PWR` | 1차측 접지 / 입력 초크 뒤 모듈 −Vin / 2차측 전력 접지 | 1차–2차는 C906 C_Y(옵션)로만 연결 |

- 시트 1–3의 아날로그 전원 넷 이름을 채널 필터 뒤 넷으로 바꿨습니다: `+9V_A`, `+5V_A`, `-3V3_A`가 각각 `+9V_A_CH1`, `+5V_A_CH1`, `-3V3_A_CH1`이 되었습니다.
- R_F1(+9V_A 채널 필터)은 HTML에서는 시트 5-3 소속이지만, `+9V_A_CH1`의 출처를 이 프로젝트 안에 두려고 시트 5에 넣었습니다 (Design_Name에 "(5-3)" 표시).
- C_Y는 HTML 시트 5-2 설명대로 모듈 바로 옆 −Vin(`PGND_M`)과 −Vout(초크 앞 `ISO_N`) 사이에 넣었습니다 (C906).
- 2차측 접지: HTML의 GND_ISO를 `GND_PWR`로 썼습니다. U9·U10(5-3)은 `AGND` 기준, U13·U2(5-4)와 벅·U11(5-5)은 `GND_PWR` 기준입니다. 두 접지는 시트 5-3의 NT1001 한 곳에서만 만납니다. 위치는 U9·U10 입력 커패시터 접지 옆, U12 출력 C5 귀환과 가까운 곳입니다. 채널마다 묶지 않으므로 8채널 보드에서도 연결점은 1개입니다.
- 공통모드 초크(ACM7060)는 KiCad `L_Coupled` 심볼(1–2, 3–4 권선)로 그렸습니다. 풋프린트 핀 번호는 TDK 데이터시트에 맞춰 연결하세요.
- U2 TPS7A3001의 PowerPAD는 `NEG_IN`(IN)에 연결했습니다. 음전압 LDO라 패드가 IN 전위인지 데이터시트로 확인하세요.
- **U_VREF:** BOM은 "REF3330 등, 3.0 V 기준"인데 REF3330은 3.3 V 출력이라 3.3 V 전원으로는 동작하지 않습니다. 3.0 V가 의도라면 REF3030으로 바꾸세요. 도면 Value는 BOM대로 REF3330으로 두었습니다.
- 벅 R_RT 값은 BOM대로 미정(TBD, 약 1.2 MHz)입니다.
- MCU(STM32H7)와 `+12V_IN` 입력 커넥터는 BOM에 품번이 없어 넣지 않았습니다.
- U701 NR/SS 핀은 BOM에 커패시터가 없어 개방으로 두었습니다. 저잡음이 필요하면 10nF C0G를 추가하세요.
- 접지: 정밀 접지 `AGND`, 출력 전력 귀환 `GND_PWR`, 두 넷은 시트 5-3의 NT1001(넷 타이) 한 점에서만 연결합니다(보드 전체 1개, J1 F− 근처가 아님). 각 채널 F−는 넓은 GND_PWR 동박으로 LMH6321 전원 커패시터와 C5 쪽에 바로 돌려보냅니다.
- 풋프린트는 비워 두었습니다. Altium에서 사내 라이브러리로 지정하세요.
- KiCad 기본 글꼴은 한글을 표시하지 못해 도면 글자는 영문입니다.

## J1(J501) 배선 권장사항 (보드 → 부하)

시트 3-1 도면 하단에도 같은 내용을 영문 주석으로 넣었습니다.

- 직선 평행선 대신 트위스트 페어를 쓰고, **F+와 F−**, **S+와 S−**를 각각 꼬아 2쌍으로 만듭니다. F+와 S+처럼 같은 극끼리 꼬면 효과가 없습니다.
- 루프 면적이 작아져 자기 잡음이 상쇄되고, force 루프 인덕턴스가 평행선(1 cm 간격, 약 1.3 µH/m)의 3분의 1 수준(약 0.4–0.5 µH/m)으로 줄어 루프 위상 여유가 늘어납니다. 케이블이 바뀌면 시트 1의 Cc(C206, 1–10 nF)를 다시 맞추세요.
- 채널마다 개별 꼬임 2쌍 케이블, 꼬임 20–40회/m. 쌍마다 꼬임 간격이 다르면 쌍 사이 간섭이 줄어듭니다. 한 쌍 안에 force와 sense를 섞지 않습니다.
- **F− 귀환:** 채널마다 F− 선을 자기 F+와 꼬아 따로 보냅니다. 케이블 구간에서 F−를 공용선 하나로 합치지 않습니다.
  - DUT가 8채널 공통 GND 단자 하나만 있는 경우: F− 8가닥을 DUT GND 단자까지 각각 보내 그곳에서 묶습니다(링 단자 또는 단자대, 단자 앞 5 cm 이내에서만 합침). S− 8가닥은 같은 GND 볼트에 별도 링 단자로 체결합니다(켈빈).
  - 보드 쪽: F−는 가닥마다 J1 F− 핀으로 따로 받고(한 핀에 여러 가닥 압착 금지), 커넥터 바로 옆에서 비아 여러 개로 GND_PWR 평면에 묶습니다. 귀환 경로는 F+ 배선 바로 아래나 옆에 둡니다. 여기서 AGND와 연결하지 않습니다(AGND–GND_PWR는 시트 5-3 NT1001 한 곳).
  - 양 끝에서 묶인 F− 8가닥은 같은 묶음 안의 병렬선이라 루프 면적이 거의 0이고, 귀환 저항이 1/8로 줄어듭니다.
  - F− 한 가닥이 끊어져도 전류가 다른 채널 F−로 돌아가 펌웨어 진단에 드러나지 않습니다. 케이블 점검에 F− 도통 확인을 넣으십시오.
- 잡음이 심한 환경은 차폐 트위스트 페어를 쓰고 차폐는 보드 쪽 한 끝만 접지합니다.
- S+·S−는 부하 단자에서 force 선과 따로 물립니다(켈빈 연결).

## 리드백 (시트 3-1 ÷2 네트워크 + 버퍼, 시트 3-2 MCP3564R ×2)

- 리드백 ADC를 ADS1258 1개에서 Microchip **MCP3564R-E/ST 2개**(24비트, 입력 8개 = 차동 4쌍, TSSOP-20)로 바꿨습니다. 칩값이 싸고 수정 발진자·MUX 버퍼가 빠집니다. 비교와 오차 예산은 `deliverables/mcp3564r/`에 있습니다.
- 시트 3-1: J1 S+/S−(`SNS_P`/`SNS_N`)를 R507–R510 RN_RB(100 kΩ × 4 정합 네트워크, 예: Vishay ORNTA1003 — 품번·패키지 확인)로 `RB_BIAS`(1.2 V) 주위에서 ÷2 합니다. `RB_P − RB_N = (S+ − S−) / 2`, RB_P = 0.6–3.15 V로 3.3 V 전원 안입니다. C507 C_RB 10 nF 뒤에 U502 OPA2333(듀얼 팔로어, +3V3_ADC) → R511/R512 100 Ω → C508 10 nF → `ADC_P_CH1`/`ADC_N_CH1`. MCP3564R 입력이 이득 ×1에서 차동 260 kΩ(스위치드 커패시터)라 버퍼가 채널마다 필요합니다. R511/R512·C508의 차동 시정수는 2 µs(24비트 정착 34 µs)라 변환 시간(약 8 ms)에 비해 무시할 수 있고, 정착은 앞단 C_RB(1 ms, 1 µV까지 약 15 ms)가 정합니다. 100 Ω에 흐르는 ADC 평균 입력 전류로 약 −770 ppm 이득 오차가 생기지만 2점 보정으로 없어집니다(내부 RC 클록 1 % 변화당 약 38 µV at 5 V).
- 시트 3-2: U1301 U_ADCA(채널 1–4), U1302 U_ADCB(채널 5–8). 차동 쌍 CH0/1, CH2/3, CH4/5, CH6/7 = 채널 순서(SCAN = 0x0F00). REFIN+/OUT ← `REF_ADC` 3.0 V(U1303 REF5030, VREF_SEL = 0), REFIN− = AGND. REF_ADC 총 출력 용량은 약 30 µF(C1323 10 µF + C1324 0.1 µF + ADC마다 10 µF + 0.1 µF)로 REF5030 데이터시트 범위(출력 커패시터 1–50 µF, ESR 1.5 Ω 이하) 안이라 안정합니다. C1323(C_RR1)에는 R1305 R_RR1 1 Ω을 직렬로 넣었습니다(넷 `REF_ADC_ESR`, 신호 경로 아님): 데이터시트가 잡음 최소화를 위해 권장하는 ESR 1–1.5 Ω을 맞추는 옵션이고, 0 Ω으로 바꿔도 안정합니다. ADC 핀 옆 10 µF + 0.1 µF는 직렬 저항 없이 바로 붙입니다. `RB_BIAS`는 REF_ADC × 0.4(R1303 15 kΩ / R1304 10 kΩ 0.1 %)를 U1304 OPA388로 버퍼. 전원 `+3V3_ADC`는 U1305 TLV76733(+5V_A에서). 디커플링은 데이터시트 권장(AVDD 0.1 µF + 1 µF, DVDD·REFIN+ 0.1 µF + 10 µF). MCLK는 R1301/R1302 10 kΩ 풀다운(기본 CLK_SEL = 00이 외부 클록 입력), 펌웨어가 CLK_SEL = 10(내부 RC)으로 바꿉니다. IRQ는 IRQ_MODE = 01(푸시풀)이라 풀업 없음.
- 레지스터(두 칩 같음): CONFIG1 0x1C(OSR 4096), CONFIG2 0x8F(GAIN ×1, AZ_MUX), CONFIG3 0xF0(연속 SCAN, 채널 ID), IRQ 0x06, SCAN 0x600F00, TIMER 0, 마지막에 CONFIG0 0x63. 채널당 약 30 Hz, 부하 기준 잡음 6 µVrms.
- V_LOAD = 2 × VIN(차동 쌍). 네트워크 두 다리 비 불일치(0.05 %)는 약 0.5 mV 고정 오프셋이라 채널별 2점 보정에서 없어집니다.
- MCU 넷: `ADC_CSA`, `ADC_CSB`, `ADC_IRQA`, `ADC_IRQB`(EXTI), `SPI_SCLK/SDI/SDO`. 두 칩 SPI 주소가 모두 01이라 CS를 따로 씁니다. 채널 2–8의 `ADC_P/ADC_N_CH2..8`은 이 프로젝트 밖(채널 시트 반복)에서 들어오고, `RB_BIAS`·`REF_ADC`·`+3V3_ADC`는 8채널 공용입니다.
- 보드 쪽 출력 전압 `V_P_MON_CH1` = V_P ÷ 2.5 (R505 15 kΩ / R506 10 kΩ, C506 10 nF) → STM32 ADC. 배선 저항과 감지선 끊김 진단용입니다.
- 근거와 진단·보정 절차: `deliverables/readback/output_voltage_readback.html`.

## 검증

- `kicad-cli 7.0.11`로 넷리스트를 내보내 의도한 연결 587개(부품 227개)와 비교했습니다. 불일치 0건입니다.
- 한 핀만 연결된 넷은 MCU로 나가는 `DAC_CS_CH1`, `ADC_CSA/B`, `ADC_IRQA/B`, `VREF_MCU`, `BUF_EF_N`(MCU EXTI), 다른 채널에서 들어올 `ADC_P/ADC_N_CH2..8`, 입력 커넥터에서 들어올 `+12V_IN`뿐이며 의도된 것입니다.
- KiCad 7 CLI에는 ERC가 없어 ERC는 돌리지 못했습니다. KiCad 8 이상이나 Altium에서 ERC를 돌려 주세요. 전원 넷에는 PWR_FLAG가 없어 ERC가 "전원 핀 구동 없음" 경고를 낼 수 있습니다.

## 출력 버퍼 LMH6321 (BUF634A 대체)

BUF634A는 PowerPAD(DDA) 품목 재고가 없고 SOIC-8 D(RθJA 122.9 °C/W)로는 열이 맞지 않아 LMH6321(SO PowerPAD-8 DDA)로 바꿨습니다. 근거는 TI 데이터시트 SNOSAL8D입니다.

- **핀:** 3 VIN·4 V−·6 VOUT·7 V+는 BUF634A와 같습니다. 1 EF, 2 CL, 5 GND가 새로 생겼고 BW 핀이 없어 R_BW를 뺐습니다(R401은 R_CL로 재사용).
- **V+ 9 V → 10.5 V:** ±5 V 표에서 300 mA 양의 출력 스윙은 최소 1.3 V(25 °C), 0.9 V(전 온도)라 V+에서 최대 4.1 V가 빠집니다. 필요한 버퍼 출력은 약 5.3 V(5.0 V + 240 mA × (R_CS 0.5 Ω + F1 + 배선))이므로 V+는 9.4 V 이상이 필요합니다. R601을 205k → 243k로 바꿔 0.8 × (1 + 243k/20.0k) = 10.52 V로 올렸고 넷 이름도 `+10V5_CH1`로 바꿨습니다. +12V_ISO와의 차이는 약 1.5 V입니다.
- **발열:** RθJA 37.8 °C/W(JEDEC), 동박 1–3 in²에서 실제 약 30 °C/W가 가능하다고 데이터시트에 나옵니다. 200 mA에서 출력 2.5 V일 때 약 1.75 W(TA 50 °C에서 TJ 약 102–116 °C), 출력 0 V 근처 약 2.2 W(TJ 약 116–133 °C)입니다. 단락으로 루프 제한 240 mA가 계속 흐르면 약 2.5 W라 열 차단(168 °C)에 걸릴 수 있으므로 펌웨어가 I_MON 제한 상태가 이어지면 채널을 끄도록 합니다.
- **PCB:** 노출 패드는 V−(`-3V3`)에 연결합니다. GND가 아닌 −3.3 V 동박(상·하면 + 내층)에 0.3 mm 열 비아 3×3 이상으로 붙이고, 정밀 신호·AGND와 떨어뜨립니다. V− 디커플링(C403/C404)은 핀 4 바로 옆에 둡니다.
- **전류 제한 CL:** ISC = 400 × VPROG/REXT, CL 핀은 GND 핀(5, `GND_PWR`) 전위입니다. R401 R_CL 15.0 kΩ을 `+10V5_CH1`에서 걸어 ISC = 400 × 10.52 V / 15.0 kΩ ≈ 280 mA로 했습니다(IEXT 0.70 mA, 허용 25–750 µA, 정확도 ±5 mA ±5 %). 루프 제한 240 mA보다 위라 평소에는 동작하지 않는 2차 보호입니다.
- **EF:** 열 차단 시 Low로 떨어지는 오류 출력입니다. 8채널 EF를 `BUF_EF_N` 한 넷으로 묶고(와이어드 OR) R405 R_EF 10 kΩ 하나로 `+3V3_D`에 풀업해 MCU EXTI에 넣습니다. R405는 보드에 1개만 실장합니다.
- **입력 저항:** 출력이 꺼진 상태(열 차단 등)에서 OPA189 출력(최대 약 9 V)과 버퍼 출력의 차가 5 V를 넘으면 내부 클램프 다이오드가 켜집니다(최대 5 mA, 권장 1 mA). R402 R_IN을 100 Ω → 2.2 kΩ으로 올려 약 1.8 mA 이하로 제한하고, 입력 용량(3.5 pF)과의 극점을 없애려 C406 C_FF 2.2 nF C0G를 병렬로 넣었습니다(데이터시트 6.6: C ≥ 5 × 250 kΩ / 2.2 kΩ × 3.5 pF ≈ 2.0 nF).
- **전원 바이패스:** 데이터시트 권장(5–10 µF + 0.1 µF, 핀 가까이)과 기존 C401–C404가 같아 그대로 둡니다.
- 시제품에서 확인할 것: 10 nF 이상 부하와 긴 케이블에서 루프 안정성(스텝 응답), 240 mA 단락 시 패드 온도.

## 핀 배치 확인이 필요한 부품

| 부품 | 근거 |
|---|---|
| OPA189 (SOIC-8) | 검색 결과의 TI 핀 표: 2 −IN, 3 +IN, 4 V−, 6 OUT, 7 V+, 1·5·8 NC. KiCad OPA188 심볼 재사용 |
| INA188 (SOIC-8) | 검색 결과: INA128과 같은 배치. KiCad INA128 심볼 재사용 |
| LMH6321 (SO PowerPAD-8 DDA) | 데이터시트 SNOSAL8D 확인: 1 EF, 2 CL, 3 VIN, 4 V−, 5 GND, 6 VOUT, 7 V+, 8 NC, 노출 패드 = V− |
| DAC8830 (SOIC-8) | 검색 결과(본문이 깨진 발췌): 1 VOUT, 2 AGND, 3 VREF, 4 CS, 5 SCLK, 6 SDI, 7 DGND, 8 VDD — **반드시 데이터시트로 확인** |
| REF5040, INA181 | KiCad 기본 라이브러리 심볼 |
| BAV199 | BAT54S 심볼 재사용 (1 A, 2 K, 3 COM, SOT-23 직렬 쌍) |
| TLV76701 (HVSSOP-8 DGN) | 검색 결과: 1 OUT, 2 FB, 3·7 NC, 4·6 GND, 5 EN, 8 IN, 패드 GND — FB=2번은 도면에서 추정, 데이터시트 SLVSE84 확인 |
| TPS7A4901 (MSOP-8 DGN) | 검색 결과: 1 OUT, 2 FB, 3 NC, 4 GND, 5 EN, 6 NR/SS, 7 DNC, 8 IN, 패드 GND — NR/SS=6번은 도면에서 추정, 확인 필요 |
| TPS7A3001 (MSOP-8 DGN) | 검색 결과: TPS7A4901과 같은 배치 (1 OUT, 2 FB, 4 GND, 5 EN, 6 NR/SS, 7 DNC, 8 IN) |
| TLV76733 (HVSSOP-8 DGN) | TLV76701과 같은 배치, 2번이 SNS (OUT에 연결) |
| TPS62933F (SOT-583 DRL) | 검색 결과: 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB — 데이터시트 SLUSEA4 표 7-1로 확인 |
| NMA1205SC (SIP) | **검색으로 확인 못 함.** 1 −VIN, 2 +VIN, 5 −VOUT, 6 0V, 7 +VOUT으로 그림 — 반드시 Murata 데이터시트로 확인 |
| TEN 40-1212 | **TEN 40E 표를 차용.** 1 +VIN, 2 −VIN, 3 ON/OFF, 4 +VOUT, 5 −VOUT, 6 TRIM — 반드시 TRACO 데이터시트로 확인 (ON/OFF·TRIM은 개방) |
| AOD4185 (TO-252) | KiCad `Q_PMOS_GDS`: 1 G, 2 D(탭), 3 S |
| REF3330 (SOT-23-3 DBZ) | 검색 결과: 1 IN, 2 OUT, 3 GND |
| MCP3564R (TSSOP-20) | Microchip 데이터시트 DS20006391C 표 3-1로 확인: 1 AVDD, 2 AGND, 3 REFIN−, 4 REFIN+/OUT, 5–12 CH0–CH7, 13 CS, 14 SCK, 15 SDI, 16 SDO, 17 IRQ/MDAT, 18 MCLK, 19 DGND, 20 DVDD |
| OPA2333 (VSSOP-8 DGK) | 표준 듀얼 배치 1 OUTA, 2 −INA, 3 +INA, 4 V−, 5 +INB, 6 −INB, 7 OUTB, 8 V+ (KiCad OPA2333xxDGK와 같음). 한 심볼에 두 유닛을 함께 그림 |
| OPA388 (SOIC-8, U1304 U_BIAS) | OPA189과 같은 핀 배치(2 −IN, 3 +IN, 4 V−, 6 OUT, 7 V+, 1·5·8 NC)로 그렸습니다. TI 데이터시트로 확인하세요 |

## Altium Designer로 가져오기

1. Altium에서 **Extensions & Updates**로 KiCad Importer 확장을 설치합니다.
2. **File » Import Wizard**에서 KiCad 형식을 고르고 `BMS_AOUT_CH1.kicad_pro`(또는 `.kicad_sch` 14개)를 지정합니다.
3. 가져온 뒤 **Compile**로 연결을 확인하고, 필요하면 부품을 다시 배치합니다.
4. 이 파일은 KiCad 7 형식(20230121)입니다. 쓰시는 Altium 버전이 KiCad 6 형식만 받으면 알려 주세요. KiCad 6 형식으로 다시 만들겠습니다.

## 이 프로젝트에 없는 것

- MCU·인터페이스(5-6), 호스트 보드(5-7), 시트 6·7은 아직 옮기지 않았습니다.
- 8채널 확장: 채널 시트를 8번 반복하는 방식(Altium 멀티채널 또는 KiCad 계층 반복)으로 늘릴 예정입니다. 지금은 채널별 넷 이름에 `_CH1`을 붙였습니다.
