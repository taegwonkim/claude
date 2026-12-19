# TMP1075 온도 기반 전류 제한 펌웨어 의사코드

LMH6321 출력 버퍼(채널 8개) 손실을 보드 온도에 맞춰 묶는 펌웨어입니다. 근거는 `kicad/README.md`의 "LMH6321 발열 대책"과 "TMP1075 보드 온도 센서 점검" 절, TI 데이터시트 SBOS854F(TMP1075)입니다.

## 하드웨어

- 채널마다 R308 R_ADJ 10 kΩ이 보드 DAC 출력 `V_ADJ_CHn`을 전류 제한 적분기에 넣습니다(README "V_LIM 펌웨어 조정").
- **I_LIM = (2.511 V − V_ADJ) / 10 Ω.** V_ADJ 0 V가 최대 251 mA이고, V_ADJ를 올릴수록 제한이 내려갑니다. DAC가 0 V로 켜지므로 펌웨어가 쓰기 전에는 이전 고정 회로와 같은 251 mA입니다.
- 단락에서도 V_ADJ로 정한 전류까지 내려가므로, 아래 허용 전류 계산을 그대로 하드웨어 제한으로 씁니다(아래 방식 B).
- 보드 DAC는 U303 DAC60508ZRTER(12비트, 8채널, 내부 2.5 V, CS = `DAC_CS_LIM`)입니다. 켜질 때 코드 0(V_ADJ 0 V, 251 mA)입니다.

```c
// DAC60508 (SLASEL1D): 24비트 프레임 = RW(1) | 000 | ADDR(4) | DATA(16)
#define DACL_GAIN   0x04
#define DACL_DAC0   0x08          // DAC0..7 = 0x08..0x0F
#define DACL_ID     0x01

// SPI 모드: DAC60508 = 모드 1 (CPOL 0, CPHA 1). DAC8830·MCP3564R = 모드 0.
// 모든 CS가 High일 때 CPHA만 바꾼다 (README "공유 SPI 버스 모드").
void dacl_write(uint8_t addr, uint16_t data) {
    spi_set_mode(CPOL0, CPHA1);
    cs_low(DAC_CS_LIM);
    spi_tx3(0x00 | (addr & 0x0F), data >> 8, data & 0xFF);   // RW=0
    cs_high(DAC_CS_LIM);
    spi_set_mode(CPOL0, CPHA0);                      // 다른 칩용 기본 모드로 돌려 둠
}

void vadj_init(void) {
    delay_us(250);                                   // POR 뒤 통신 가능
    dacl_write(DACL_GAIN, 0x01FF);                   // REFDIV-EN=1, BUFF0..7-GAIN=1 → 0..2.5 V
    if (dacl_read(DACL_GAIN) != 0x01FF) report(FAULT_VADJ_DAC);
}

void vadj_write(int n, float v) {                    // n = 0..7 → V_ADJ_CH(n+1)
    uint16_t code = (uint16_t)fminf(4095.0f, roundf(v / 2.5f * 4096.0f));
    dacl_write(DACL_DAC0 + n, code << 4);            // 12비트, MSB 정렬
}
```

- 방식 A(`I_MON`을 보고 DAC 출력을 0 V로 내려 끊음)는 DAC를 넣기 전의 시제품이나 DAC 고장 때의 예비 동작으로 남겨 두었습니다.
- 채널 출력을 끊는 스위치는 없습니다. "채널 끄기"는 출력 DAC8830을 0 V로 하고 V_ADJ를 최대(제한 약 1 mA)로 하는 것을 뜻합니다.

## 상수

```c
// TMP1075 (SBOS854F)
#define TS_ADDR          0x48      // A2..A0 = GND, 표 7-2
#define TS_REG_TEMP      0x00
#define TS_REG_CONFIG    0x01
#define TS_REG_TLOW      0x02
#define TS_REG_THIGH     0x03
#define TS_REG_DEVID     0x0F
#define TS_DEVID         0x7500
// 설정: R=10(110 ms), F=10(3회 연속), POL=0(Low 활성), TM=0(비교기), SD=0
#define TS_CONFIG        0x50FF    // MSB 0101 0000, LSB 는 FFh 유지
#define TS_THIGH_C       90.0      // ALERT Low (기본값 80 °C에서 올림)
#define TS_TLOW_C        80.0      // ALERT 해제

// 열 모델 (README "LMH6321 발열 대책")
#define TJ_MAX           130.0     // °C, 설계 상한
#define THETA_JA         38.0      // °C/W, 4층 JEDEC (시제품 실측으로 고침)
#define P_IDLE           0.27      // W, 최대 대기 손실
#define V_PLUS           10.52     // V, +10V5_CH
#define R_SER            0.55      // Ω, R_CS + F1 + 배선
#define I_CAP            0.200     // A, 사양 상한
#define I_HW_MIN         0.244     // A, V_ADJ 0 V 일 때 하드웨어 루프 제한 최소값
#define V_LIM2           2.511     // V, 2 x V_LIM (R301 10.0k / R302 4.42k)
#define V_ADJ_MAX        2.500     // V, DAC 내부 기준

// 온도 보정
#define T_FALLBACK       85.0      // 센서를 못 읽을 때 쓰는 온도
#define T_GRAD           5.0       // 센서 → LMH6321 주변 온도 차, 시제품에서 잼
#define T_ALERT_FORCE    100.0     // ALERT 중 강제로 쓰는 온도

// 시간
#define T_TEMP_PERIOD_MS 1000
#define T_LOOP_PERIOD_MS 10
#define T_TRIP_MS        100       // 방식 A: 허용 초과가 이만큼 이어지면 끊음
#define T_ALERT_OFF_MS   10000     // ALERT가 이만큼 이어지면 모든 채널 끔
#define FAN_RISE_C_PER_MIN 10.0    // 팬 고장 판단
```

## 온도 센서

```c
float t_board = T_FALLBACK;        // 마지막으로 믿을 수 있는 보드 온도
bool  ts_ok = false;
bool  ts_seen = false;            // 정상 값을 한 번이라도 읽었는지
int   ts_fail = 0;

void ts_init(void) {
    if (i2c_read16(TS_ADDR, TS_REG_DEVID) != TS_DEVID) { ts_fault("ID"); return; }
    i2c_write16(TS_ADDR, TS_REG_CONFIG, TS_CONFIG);
    i2c_write16(TS_ADDR, TS_REG_THIGH, c_to_reg(TS_THIGH_C));   // 90 °C → 0x5A00
    i2c_write16(TS_ADDR, TS_REG_TLOW,  c_to_reg(TS_TLOW_C));    // 80 °C → 0x5000
    if (i2c_read16(TS_ADDR, TS_REG_CONFIG) != TS_CONFIG) { ts_fault("CFG"); return; }
    delay_ms(120);                 // 첫 변환(110 ms + 0.3 ms) 전에는 0 °C가 읽힘
    ts_ok = true;
}

uint16_t c_to_reg(float c) { return (uint16_t)((int16_t)(c / 0.0625) << 4); }
float    reg_to_c(uint16_t r) { return ((int16_t)r >> 4) * 0.0625; }   // 12비트, 2의 보수

// 1초마다 (변환 주기 110 ms 와 겹쳐도 무방, 통신은 짧게 한 번)
void ts_task(void) {
    uint16_t raw;
    if (!ts_ok || !i2c_read16_ok(TS_ADDR, TS_REG_TEMP, &raw)) { ts_bad(); return; }
    float t = reg_to_c(raw);
    // 범위·급변 검사: 1초에 10 °C 넘게 바뀌면 통신 오류로 봄
    bool jump = ts_seen && fabs(t - t_board) > 10.0;
    if (t < -40 || t > 125 || jump) { ts_bad(); return; }
    ts_fail = 0;
    ts_seen = true;
    t_board = t;
    fan_check(t);
}

void ts_bad(void) {
    if (++ts_fail >= 3) { t_board = T_FALLBACK; ts_seen = false; report(WARN_TS_LOST); }
}
```

## 허용 전류 계산

표를 저장하지 않고 README의 식을 바로 풉니다. 표 값(예: 85 °C·0 V → 87 mA, 70 °C·3.7 V → 195 mA)과 같은 결과가 나옵니다.

```c
// 계산에 쓸 온도: 센서 오차와 센서-LMH6321 온도 차를 더함
float t_eff(void) {
    float margin = (t_board > 75.0) ? 2.0 : 1.0;     // DSG 정확도: 75 °C 위 ±2 °C
    float t = t_board + margin + T_GRAD;
    if (alert_active) t = fmaxf(t, T_ALERT_FORCE);
    return t;
}

// (V_PLUS − V − R_SER·I)·I + P_IDLE ≤ (TJ_MAX − T)/THETA_JA 를 I에 대해 풂
float i_allow(float v_out, float t) {
    float p = (TJ_MAX - t) / THETA_JA - P_IDLE;
    if (p <= 0) return 0;
    float a = V_PLUS - v_out;
    float disc = a * a - 4 * R_SER * p;
    if (disc < 0) return I_CAP;                      // 어떤 전류에서도 P_MAX 아래
    float i = (a - sqrtf(disc)) / (2 * R_SER);
    return fminf(i, I_CAP);
}
```

## 채널 루프 (10 ms마다, 채널 8개)

```c
struct ch {
    float v_set;         // 사용자가 설정한 셀 전압
    float i_user;        // 사용자가 설정한 전류 제한
    int   over_ms;       // 방식 A: 허용 초과 누적 시간
    bool  tripped;
};

void ch_loop(struct ch *c, int n) {
    float i_meas = adc_read(I_MON[n]) / 10.0;          // 10 V/A
    float v_meas = adc_read(V_P_MON[n]) * 2.5;         // ÷2.5 분압
    float v = fminf(c->v_set, v_meas);                 // 낮은 쪽이 손실이 큼
    float i_lim = fminf(c->i_user, i_allow(v, t_eff()));

#if VADJ_DAC_PRESENT                                      // 방식 B (기본)
    float v_adj = V_LIM2 - i_lim * 10.0;               // I_LIM = (2.511 - V_ADJ) / 10 Ω
    vadj_write(n, fminf(fmaxf(v_adj, 0.0), V_ADJ_MAX));
#else                                                     // 방식 A
    if (c->tripped) return;
    if (i_lim < I_HW_MIN && i_meas > i_lim) {
        c->over_ms += T_LOOP_PERIOD_MS;
        if (c->over_ms >= T_TRIP_MS) {
            dac_write(n, 0.0);                         // 출력 0 V
            c->tripped = true;
            report(FAULT_OVERLOAD, n, i_meas, v_meas, t_board);
        }
    } else {
        c->over_ms = max(0, c->over_ms - T_LOOP_PERIOD_MS);
    }
#endif
}
```

- 셀 전압 설정을 바꿀 때도 같은 식을 다시 적용합니다. 방식 B에서는 V_ADJ를 먼저 써서 제한을 낮추고 출력 DAC를 바꿉니다(전압이 내려가는 순간 손실이 커지므로).
- 방식 A에서 끊긴 채널은 사용자가 다시 켜거나, 온도가 내려가 `i_allow`가 측정 전류보다 커진 뒤 다시 켭니다(예: 5초 기다린 뒤 한 번만 자동 재시도).

## 경보와 차단

```c
void ch_off(int n) {
    vadj_write(n, V_ADJ_MAX);                          // 제한 약 1 mA (DAC 없으면 무시)
    dac_write(n, 0.0);                                 // 출력 0 V
}

volatile bool alert_active = false;
uint32_t alert_since;

// TEMP_ALERT_N EXTI (양쪽 에지)
void temp_alert_isr(void) {
    alert_active = (gpio_read(TEMP_ALERT_N) == 0);     // 비교기 모드: 90 °C에서 Low, 80 °C 아래에서 High
    if (alert_active) alert_since = now_ms();
}

// BUF_EF_N EXTI (하강 에지): LMH6321 열 차단
void buf_ef_isr(void) {
    for (n = 0; n < 8; n++) ch_off(n);
    report(FAULT_BUF_THERMAL, t_board);
}

// 1초마다
void alert_task(void) {
    if (alert_active && now_ms() - alert_since > T_ALERT_OFF_MS) {
        for (n = 0; n < 8; n++) ch_off(n);
        report(FAULT_BOARD_OVERTEMP, t_board);
    }
}
```

- `TEMP_ALERT_N`은 펌웨어가 멈춰도 TMP1075가 스스로 내립니다. 부팅 전 기본값은 80 °C / 75 °C이고, `ts_init()`이 90 °C / 80 °C로 바꿉니다.
- ALERT 동안에는 `t_eff()`가 100 °C 이상을 쓰므로 모든 채널 허용 전류가 바로 줄어듭니다(0 V에서 약 50 mA).

## 팬 고장 감지

```c
float t_hist[60]; int k;                           // 1분 이력

void fan_check(float t) {
    t_hist[k] = t; k = (k + 1) % 60;
    float rise = t - t_hist[k];                    // 60초 전 대비
    if (rise > FAN_RISE_C_PER_MIN && total_load_power_steady())
        report(WARN_FAN, rise);
}
```

- 부하 전력(Σ V × I)이 크게 바뀌지 않았는데 1분에 10 °C 넘게 오르면 팬이 멈췄다고 봅니다.

## 시제품에서 정할 값

| 값 | 지금 | 정하는 방법 |
|---|---|---|
| `THETA_JA` | 38 °C/W | 8채널 동시 부하에서 LMH6321 윗면 온도 TT를 재서 TJ ≈ TT + 2.5 × PD로 구함, 팬 켬/끔 각각 |
| `T_GRAD` | 5 °C | 같은 시험에서 TMP1075 값과 LMH6321 옆 보드 온도의 차 |
| `T_TRIP_MS` | 100 ms | LMH6321 열 시정수보다 충분히 짧은지 확인 |
| `FAN_RISE_C_PER_MIN` | 10 °C/분 | 팬을 끈 상태의 실제 상승 속도로 맞춤 |
