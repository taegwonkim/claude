# NUCLEO-H743ZI2 ↔ RED-BEET-EVAL-BOARD 2.0 배선

NUCLEO-144 **NUCLEO-H743ZI2** 보드에서 이 프로젝트를 실행해 8devices **RED-BEET-EVAL-BOARD 2.0**(QCA7005)을 시험할 때 쓰는 배선 문서입니다.
NUCLEO 쪽 핀은 [`STM32H7_QCA7005_PLC.ioc`](../STM32H7_QCA7005_PLC.ioc) / [`CubeMX_설정.md`](CubeMX_설정.md) 설정을 따릅니다.

> **주의 — 평가보드 커넥터 핀 번호는 아직 확인하지 못했습니다.**
> 공개된 RED beet 1.x 모듈과 Carrier board 데이터시트는 SPI 핀 배치가 서로 다르고, 2.0 평가보드의 헤더 핀 배치는 확인하지 못했습니다.
> 그래서 아래 표는 **신호 이름**으로 연결합니다. 평가보드 실크 인쇄나 회로도에서 같은 이름의 핀을 찾아 연결하세요.
> 평가보드 2.0 데이터시트나 회로도를 확인하면 "RED-BEET 핀" 열을 채워 주세요.

---

## 1. 연결표

### 1-1. 필수 (SPI + 접지)

| NUCLEO 핀 | NUCLEO 커넥터 (Zio) | STM32 기능 | CubeMX 라벨 | RED-BEET 신호 | RED-BEET 핀 |
|---|---|---|---|---|---|
| PA5 | CN7-10 (D13) | SPI1_SCK | `QCA_SCK` | SPI_CLK / SCLK | 확인 필요 |
| PA6 | CN7-12 (D12) | SPI1_MISO | `QCA_MISO` | SPI_MISO (모듈 출력) | 확인 필요 |
| PB5 | CN7-14 (D11) | SPI1_MOSI | `QCA_MOSI` | SPI_MOSI (모듈 입력) | 확인 필요 |
| PD14 | CN7-16 (D10) | GPIO 출력 (소프트웨어 CS) | `QCA_CS` | SPI_CS / CS_L | 확인 필요 |
| GND | CN7-8 등 | 접지 | — | GND | 확인 필요 |

### 1-2. 권장 / 선택

| NUCLEO 핀 | NUCLEO 커넥터 (Zio) | STM32 기능 | CubeMX 라벨 | RED-BEET 신호 | 비고 |
|---|---|---|---|---|---|
| PE13 | CN10-33 (D3) | EXTI13, 상승 에지, 풀다운 | `QCA_INT` | INT / INTR | 연결하지 않으면 20 ms 폴링으로 동작 |
| PE14 | CN10-31 (D4) | GPIO 출력, 부팅 시 20 ms Low | `QCA_RST` | RESET_L | 평가보드에 리셋 회로가 있으면 처음에는 빼고 시험 |

### 1-3. 평가보드와 연결하지 않는 핀

| NUCLEO 핀 | 기능 | 비고 |
|---|---|---|
| PD8 / PD9 | USART3 → ST-LINK VCP | 로그 115200-8-N-1 (USB로 PC에 연결) |
| PB0 / PE1 / PB14 | LED 초록 / 노랑 / 빨강 | 보드에 실장된 LED |

### 1-4. CP 회로 (SLAC 시험 단계에서)

| NUCLEO 핀 | 커넥터 (Zio) | 기능 | 역할 |
|---|---|---|---|
| PE9 | CN10-27 (D6) | TIM1_CH1, 1 kHz PWM | 충전기(EVSE)만: ±12 V CP 드라이버 입력 |
| PA3 | CN9-1 (A0) | ADC1_INP15 | 양쪽: CP 분압·레벨 시프트 출력 |
| PE11 | CN10-29 (D5) | GPIO 출력 | 차량(EV)만: S2 스위치 (1.3 kΩ) |

이 핀들은 **평가보드로 바로 연결하지 않습니다.** ±12 V CP 드라이버, 분압 회로, S2 회로를 거쳐 CP 선에 연결합니다.
평가보드에 CP 인터페이스가 있는지에 따라 연결이 달라집니다.
평가보드에 CP 인터페이스가 있으면 그 입출력 레벨을 확인하고, 없으면 별도 CP 회로가 필요합니다.
ADC 환산값은 `app_conf.h` 의 `CP_ADC_ZERO_MV`, `CP_ADC_MV_PER_V` 로 맞춥니다.
회로와 부품값은 [`CP_인터페이스_회로.md`](CP_인터페이스_회로.md) 를 보세요.

---

## 2. 배선 그림

```
 NUCLEO-H743ZI2                                RED-BEET-EVAL-BOARD 2.0
┌──────────────────────┐                      ┌──────────────────────┐
│ CN7-10  D13  PA5  ───┼──── SCK ────────────►│ SPI_CLK              │
│ CN7-12  D12  PA6  ◄──┼──── MISO ────────────┤ SPI_MISO             │
│ CN7-14  D11  PB5  ───┼──── MOSI ───────────►│ SPI_MOSI             │
│ CN7-16  D10  PD14 ───┼──── CS (Low 활성) ──►│ SPI_CS               │
│ CN10-33 D3   PE13 ◄──┼──── INT (선택) ──────┤ INT                  │
│ CN10-31 D4   PE14 ───┼──── RESET_L (선택) ─►│ RESET_L              │
│ CN7-8   GND       ───┼──── GND ─────────────┤ GND                  │
│                      │                      │                      │
│ USB (ST-LINK) ── PC  │                      │ 자체 전원 입력        │
└──────────────────────┘                      └──────────────────────┘
```

---

## 3. 전기적 조건

| 항목 | 값 | 비고 |
|---|---|---|
| I/O 전압 | 3.3 V | NUCLEO와 같아 레벨 변환이 필요 없습니다 |
| SPI 모드 | 모드 3 (CPOL=1, CPHA=1), MSB first, 8 bit | QCA7000/7005 공통 |
| SPI 클럭 | 5 MHz (프로젝트 설정) | QCA7005 최대 약 16 MHz. 점퍼선이 길면 낮추세요 |
| CS | Low 활성, 트랜잭션 동안 Low 유지 | 그래서 하드웨어 NSS 대신 GPIO를 씁니다 |
| INT | High 활성(상승 에지)으로 설정 | 평가보드가 Low 활성이면 PE13을 하강 에지 + 풀업으로 바꾸세요 |
| 전원 | 평가보드는 **자체 전원**, NUCLEO와 **GND만 공유** | NUCLEO 3V3/5V로 공급하려면 먼저 소비 전류를 확인하세요 |
| 호스트 인터페이스 | SPI | 평가보드에 SPI/UART/Ethernet 선택 점퍼가 있으면 SPI로 설정 |

---

## 4. 확인 사항

- **MISO/MOSI는 교차하지 않습니다.** 신호 이름이 모듈(슬레이브) 기준이라 MISO↔MISO, MOSI↔MOSI로 연결합니다.
  모듈이 SDO/SDI로 표기되어 있으면 SDO → PA6, SDI ← PB5 입니다.
- **D11 = PB5 인지 확인합니다.** NUCLEO-H743ZI2는 PA7을 이더넷(RMII)이 씁니다.
  D11에 PB5가 연결되는 솔더 브리지 설정은 UM2407을 참고하세요. D11 대신 CN7 다른 핀의 PB5를 써도 됩니다.
- **점퍼선 길이**는 짧게(15 cm 이하) 하고, SCK 옆에 GND 선을 하나 더 두면 신호가 안정됩니다.
- **PIB 역할:** 평가보드 모뎀 PIB가 EVSE인지 PEV인지 확인하고 `app_conf.h` 의 `PLC_ROLE` 과 맞춥니다
  (open-plc-utils `plctool`, `getpib`, `modpib`).

---

## 5. 시험 순서

1. **SPI 확인** — 1-1의 5선만 연결 → 평가보드 전원 → NUCLEO 실행 → ST-LINK VCP(115200) 로그 확인
   - 정상: 2초마다 `QCA ok ...` 상태 줄, 부팅 직후 펌웨어 버전(`VS_SW_VER`) 출력
   - 실패: `[QCA] no signature (read 0x....)` → 시그니처 레지스터 0x1A00이 0xAA55가 아님.
     SPI 모드, MISO/MOSI, CS, GND, 평가보드 전원과 인터페이스 점퍼를 확인
   - `0xFFFF` / `0x0000` 이 계속 읽히면 MISO가 떠 있거나 모듈이 리셋 중일 가능성이 큽니다
2. **INT 추가** — PE13 연결 후 `rx` 카운터가 폴링 없이도 늘어나는지 확인
3. **RESET 추가 (선택)** — PE14 연결 후 `resets` 카운터와 재동기화 동작 확인
4. **SLAC 시험** — 상대가 필요합니다. 아래 중 하나로 시험합니다
   - NUCLEO + 평가보드 두 세트를 준비해 하나는 `PLC_ROLE_EVSE`, 다른 하나는 `PLC_ROLE_EV` 로 설정
   - 실제 충전기 또는 차량에 CP + PE 연결 (1-4의 CP 회로 필요)
5. **High level 통신** — SLAC 매칭 후 SDP → DIN 70121. [`V2G_DIN70121.md`](V2G_DIN70121.md) 참고

---

## 6. 참고 자료

- [RED beet datasheet rev.1.12 (8devices)](https://www.8devices.com/media/products/redbeet/downloads/RED_beet_datasheet_rev.1.12_20200703.pdf)
- [RED beet datasheet rev.1.15 (Codico)](https://www.codico.com/media/productattach/8/d/8devices_red_beet_datasheet_rev.1.15_20201127_767535_3.pdf)
- [RED-BEET-P 2.0 quick specs (Codico)](https://downloads.codico.com/misc/plc/get_datasheet.php?part=red-beet-p_2.0)
- [Carrier board EP datasheet (8devices)](https://www.8devices.com/media/products/redbeet/downloads/CARRIER_board_EP_datasheet_rev.1.03_20200713.pdf)
- ST UM2407 — STM32H7 Nucleo-144 boards (MB1364) user manual (Zio 커넥터 핀 배치, 솔더 브리지)
