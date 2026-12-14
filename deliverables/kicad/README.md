# BMS_AOUT_CH1 — KiCad 회로도 (1채널 정밀 출력부)

HTML 회로도의 시트 1-1, 1, 2, 3, 3-1, 4, 5를 KiCad 7 회로도로 옮긴 것입니다. Altium Designer로 가져가는 용도입니다.

## 파일

| 파일 | 내용 |
|---|---|
| `BMS_AOUT_CH1/BMS_AOUT_CH1.kicad_pro` | KiCad 프로젝트 |
| `BMS_AOUT_CH1/BMS_AOUT_CH1.kicad_sch` | 최상위 시트 (하위 시트 7장) |
| `BMS_AOUT_CH1/ref.kicad_sch` | 시트 1-1 기준전압과 버퍼 (U101–, C101–, R101–) |
| `BMS_AOUT_CH1/dac_loop.kicad_sch` | 시트 1 DAC와 정밀 루프 (2xx) |
| `BMS_AOUT_CH1/ilim.kicad_sch` | 시트 2 정밀 전류 제한 (3xx) |
| `BMS_AOUT_CH1/output.kicad_sch` | 시트 3 출력 버퍼와 보호 (4xx) |
| `BMS_AOUT_CH1/sense.kicad_sch` | 시트 3-1 4선식 Sense 입력 (5xx) |
| `BMS_AOUT_CH1/ldo_ch.kicad_sch` | 시트 4 채널별 +9V LDO, TLV76701 (6xx) |
| `BMS_AOUT_CH1/power.kicad_sch` | 시트 5 전원 분배 (7xx) |
| `BMS_AOUT_CH1/BMS.kicad_sym`, `sym-lib-table` | 프로젝트 전용 심볼 라이브러리 (외부 라이브러리 불필요) |
| `BMS_AOUT_CH1.pdf` | 회로도 PDF |
| `BMS_AOUT_CH1.net` | KiCad 넷리스트 (검증용) |
| `gen_bms_aout_ch1.py`, `check_netlist.py` | 생성·검증 스크립트 |

## 작성 방식

- 연결은 핀마다 짧은 선과 넷 라벨·전원 기호로 했습니다 (라벨 연결 방식). 시트 간 연결은 전역 라벨입니다.
- 부품 번호는 시트별 100단위입니다. HTML 회로도·BOM의 기호는 각 부품의 `Design_Name` 필드에 있습니다 (예: R403 = R_CS).
- 미실장(DNP): R401(R_BW), C405(C_OUT), R505·R506(R_MON), C711(C_Y, 옵션).

### 전원 넷 구조 (시트 4, 5 추가 후)

| 넷 | 출처 | 쓰는 곳 |
|---|---|---|
| `+12V_ISO` | 절연 모듈 출력 (시트 5-2, 이 프로젝트 밖) | FB601 → U601 TLV76701 |
| `+9V_CH1` | U601 → FB602 (시트 4) | BUF634A V+ (시트 3) |
| `+9V_A` → `+9V_A_CH1` | U9 출력 (시트 5-3) → R701 R_F1 10Ω + C703/C704 | OPA189 ×3, REF5040, INA188, BAV199 |
| `+5V_A_LDO` → `+5V_A` → `+5V_A_CH1` | U10 출력 (시트 5-3) → FB701 FB1 → R702 R_F3 10Ω + C705 | DAC8830, INA181 |
| `-3V3` → `-3V3_A_CH1` | U2 출력 (시트 5-4) → R703 R_F2 10Ω + C706 | `-3V3`: BUF634A V−, `-3V3_A_CH1`: OPA189·INA188 음전원 |
| `+12V_PRI` → `+3V3_P` | 1차측 12V (시트 5-1) → R704 R_P 47Ω → U701 TPS7A4901 (U15) | 절연기 VCC1 (시트 5-6) |
| `PGND` / `GND_PWR` | 1차측 접지 / 2차측 전력 접지 | C711 C_Y(옵션)로만 연결 |

- 시트 1–3의 아날로그 전원 넷 이름을 채널 필터 뒤 넷으로 바꿨습니다: `+9V_A`, `+5V_A`, `-3V3_A`가 각각 `+9V_A_CH1`, `+5V_A_CH1`, `-3V3_A_CH1`이 되었습니다.
- R_F1(+9V_A 채널 필터)은 HTML에서는 시트 5-3 소속이지만, `+9V_A_CH1`의 출처를 이 프로젝트 안에 두려고 시트 5에 넣었습니다 (Design_Name에 "(5-3)" 표시).
- 시트 5에는 부품이 아니라 블록으로만 그려진 U9·U10·U12·U13·U2·U11·U16과 MCU는 넣지 않았습니다. 시트 5-1–5-5를 옮길 때 추가됩니다.
- U701 NR/SS 핀은 BOM에 커패시터가 없어 개방으로 두었습니다. 저잡음이 필요하면 10nF C0G를 추가하세요.
- 접지: 정밀 접지 `AGND`, 출력 전력 귀환 `GND_PWR`, 두 넷은 NT401(넷 타이)로 한 점 연결.
- 풋프린트는 비워 두었습니다. Altium에서 사내 라이브러리로 지정하세요.
- KiCad 기본 글꼴은 한글을 표시하지 못해 도면 글자는 영문입니다.

## 검증

- `kicad-cli 7.0.11`로 넷리스트를 내보내 의도한 연결 238개(부품 98개)와 비교했습니다. 불일치 0건입니다.
- 한 핀만 연결된 넷은 MCU로 나가는 `DAC_CS_CH1`, `SPI_SCLK`, `SPI_SDI`, `+3V3_D`(클램프), 그리고 시트 5-1–5-4에서 들어올 `+12V_ISO`, `+12V_PRI`, `+9V_A`, `+5V_A_LDO`뿐이며 의도된 것입니다.
- KiCad 7 CLI에는 ERC가 없어 ERC는 돌리지 못했습니다. KiCad 8 이상이나 Altium에서 ERC를 돌려 주세요. 전원 넷에는 PWR_FLAG가 없어 ERC가 "전원 핀 구동 없음" 경고를 낼 수 있습니다.

## 핀 배치 확인이 필요한 부품

| 부품 | 근거 |
|---|---|
| OPA189 (SOIC-8) | 검색 결과의 TI 핀 표: 2 −IN, 3 +IN, 4 V−, 6 OUT, 7 V+, 1·5·8 NC. KiCad OPA188 심볼 재사용 |
| INA188 (SOIC-8) | 검색 결과: INA128과 같은 배치. KiCad INA128 심볼 재사용 |
| BUF634A (SOIC-8 D) | 검색 결과: 1 BW, 3 VIN, 4 V−, 6 VO, 7 V+, 2·5·8 NC. BW–V− 연결 = 광대역, 개방 = 저IQ |
| DAC8830 (SOIC-8) | 검색 결과(본문이 깨진 발췌): 1 VOUT, 2 AGND, 3 VREF, 4 CS, 5 SCLK, 6 SDI, 7 DGND, 8 VDD — **반드시 데이터시트로 확인** |
| REF5040, INA181 | KiCad 기본 라이브러리 심볼 |
| BAV199 | BAT54S 심볼 재사용 (1 A, 2 K, 3 COM, SOT-23 직렬 쌍) |
| TLV76701 (HVSSOP-8 DGN) | 검색 결과: 1 OUT, 2 FB, 3·7 NC, 4·6 GND, 5 EN, 8 IN, 패드 GND — FB=2번은 도면에서 추정, 데이터시트 SLVSE84 확인 |
| TPS7A4901 (MSOP-8 DGN) | 검색 결과: 1 OUT, 2 FB, 3 NC, 4 GND, 5 EN, 6 NR/SS, 7 DNC, 8 IN, 패드 GND — NR/SS=6번은 도면에서 추정, 확인 필요 |

## Altium Designer로 가져오기

1. Altium에서 **Extensions & Updates**로 KiCad Importer 확장을 설치합니다.
2. **File » Import Wizard**에서 KiCad 형식을 고르고 `BMS_AOUT_CH1.kicad_pro`(또는 `.kicad_sch` 6개)를 지정합니다.
3. 가져온 뒤 **Compile**로 연결을 확인하고, 필요하면 부품을 다시 배치합니다.
4. 이 파일은 KiCad 7 형식(20230121)입니다. 쓰시는 Altium 버전이 KiCad 6 형식만 받으면 알려 주세요. KiCad 6 형식으로 다시 만들겠습니다.

## 이 프로젝트에 없는 것

- 전원 세부 시트(5-1–5-5), 리드백 ADC(3-2), MCU·인터페이스(5-6, 5-7)는 아직 옮기지 않았습니다.
- 8채널 확장: 채널 시트를 8번 반복하는 방식(Altium 멀티채널 또는 KiCad 계층 반복)으로 늘릴 예정입니다. 지금은 채널별 넷 이름에 `_CH1`을 붙였습니다.
