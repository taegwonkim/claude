# TMP1075 온도 기반 전류 제한 펌웨어 의사코드

LMH6321 출력 버퍼(채널 8개)의 손실을 보드 온도에 맞춰 제한하는 펌웨어입니다. 근거는 `kicad/README.md`의 "LMH6321 발열 대책", "TMP1075 보드 온도 센서 점검", "V_LIM 펌웨어 조정 (R_ADJ 추가)", "공유 SPI 버스 모드" 절과 TI 데이터시트 SBOS854F(TMP1075), SLASEL1D(DAC60508)입니다.

## 하드웨어

- 채널마다 R308 R_ADJ 10 kΩ이 보드 DAC 출력 `V_ADJ_CHn`을 전류 제한 적분기에 넣습니다.
- **I_LIM = (2.511 V − V_ADJ) / 10 Ω.** V_ADJ 0 V가 최대 251 mA이고, V_ADJ를 올릴수록 제한이 내려갑니다(2.5 V에서 1.1 mA).
- 단락에서도 V_ADJ로 정한 전류까지 내려가므로, 아래에서 계산한 허용 전류를 그대로 하드웨어 제한으로 씁니다(방식 B).
- 보드 DAC는 U303 DAC60508ZRTER입니다(12비트, 8채널, 내부 기준 2.5 V, CS = `DAC_CS_LIM`).

V_ADJ가 어떤 상태일 때 제한이 얼마가 되는지는 아래와 같습니다.

| V_ADJ 상태 | 제한 (공칭) | 펌웨어 대응 |
|---|---|---|
| POR 뒤 코드 0, 기준 경보(REF-ALM), DAC 파워다운(1 kΩ → GND) | 251 mA | 방식 A로 바꿈 |
| DAC 미실장이나 `V_ADJ` 배선 끊김 (R308 끝이 뜸) | 126 mA (I_MON = V_LIM) | 방식 A. 200 mA 사양은 못 냄 |
| `V_ADJ`가 3.3 V/5 V에 단락 | 0 mA 쪽 | 출력이 안 나옴 → 출고 시험에서 잡힘 |

```c
// DAC60508 (SLASEL1D 8.5, 8.6): 24비트 프레임 = RW(1) | 000 | ADDR(4) | DATA(16)
#define DACL_NOP     0x00
#define DACL_ID      0x01
#define DACL_GAIN    0x04
#define DACL_TRIGGER 0x05
#define DACL_STATUS  0x07          // bit 0 = REF-ALM
#define DACL_DAC0    0x08          // DAC0..7 = 0x08..0x0F
#define DACL_GAIN_SET 0x01FF       // REFDIV-EN=1, BUFF0..7-GAIN=1 → 0..2.5 V

// SPI는 메인 루프에서만 씀 (인터럽트 안에서 쓰지 않음 → 다른 칩 전송 중간에 끼어들 일이 없음).
// 모드: DAC60508 = 모드 1 (CPOL 0, CPHA 1, SDI를 SCLK 하강 에지에서 받음).
//       DAC8830·MCP3564R = 모드 0. 모든 CS가 High일 때만 CPHA를 바꾼다.
// 클럭: 버스 16 MHz 이하 (DAC60508 읽기 최대 18 MHz, FSDO = 0).
static uint32_t dacl_xfer(uint8_t rw_addr, uint16_t data) {
    spi_set_mode(CPOL0, CPHA1);
    cs_low(DAC_CS_LIM);
    uint32_t rx = spi_txrx3(rw_addr, data >> 8, data & 0xFF);
    cs_high(DAC_CS_LIM);
    spi_set_mode(CPOL0, CPHA0);                      // 다른 칩용 기본 모드로 돌려 둠
    return rx;
}

void dacl_write(uint8_t addr, uint16_t data) { dacl_xfer(addr & 0x0F, data); }

// 읽기는 두 프레임: 읽기 명령 → 다음 프레임(NOP)에서 SDO로 데이터가 나옴 (표 3)
uint16_t dacl_read(uint8_t addr) {
    dacl_xfer(0x80 | (addr & 0x0F), 0x0000);
    return (uint16_t)(dacl_xfer(DACL_NOP, 0x0000) & 0xFFFF);
}

bool vadj_ok = false;                                // false면 방식 A로 동작

void vadj_init(void) {
    delay_us(250);                                   // POR 뒤 250 µs가 지나야 통신 가능 (8.3.3.1)
    dacl_write(DACL_GAIN, DACL_GAIN_SET);
    for (int n = 0; n < 8; n++) vadj_write(n, V_ADJ_MAX);   // 출력 켜기 전에는 제한 약 1 mA
    vadj_ok = (dacl_read(DACL_GAIN) == DACL_GAIN_SET)
           && ((dacl_read(DACL_STATUS) & 0x0001) == 0);
    if (!vadj_ok) report(FAULT_VADJ_DAC);
}

uint16_t vadj_code[8];                               // 마지막으로 쓴 코드 (점검용)

void vadj_write(int n, float v) {                    // n = 0..7 → V_ADJ_CH(n+1)
    v = fminf(fmaxf(v, 0.0f), V_ADJ_MAX);
    // 올림: V_ADJ가 목표보다 낮아지지 않게 → 제한이 목표보다 커지지 않게
    uint16_t code = (uint16_t)fminf(4095.0f, ceilf(v / 2.5f * 4096.0f));
    vadj_code[n] = code;
    dacl_write(DACL_DAC0 + n, code << 4);            // 12비트, MSB 정렬
}

// 1초마다: 기준 경보와 레지스터 값 확인 (채널 하나씩 돌아가며)
void vadj_check(void) {
    static int k = 0;
    if (!vadj_ok) return;
    bool bad = (dacl_read(DACL_STATUS) & 0x0001)
            || (dacl_read(DACL_GAIN) != DACL_GAIN_SET)
            || ((dacl_read(DACL_DAC0 + k) >> 4) != vadj_code[k]);
    k = (k + 1) % 8;
    if (bad) { vadj_ok = false; report(FAULT_VADJ_DAC); }   // 이후 방식 A
}
```

- **방식 A**(`I_MON`을 보고 출력 DAC를 0 V로 내려 끊음)는 DAC를 실장하지 않은 시제품이나 DAC 고장 때의 예비 동작입니다. `vadj_ok`로 실행 중에 바뀝니다.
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
#define I_CAP            0.200     // A, 사양 상한 (사용자 설정 최대)

// 전류 제한 회로 (README "V_LIM 펌웨어 조정")
#define V_LIM2           2.511     // V, 2 x V_LIM (R301 10.0k / R302 4.42k, VREF 4.096 V)
#define V_ADJ_MAX        2.500     // V, DAC 내부 기준 (코드 4095 = 2.4994 V)
#define R_LIM            10.0      // Ω = R_CS 0.5 x INA181A1 20 V/V
// 제한 전류 오차: I_real = I_set x (1 ± I_ERR_REL) ± I_ERR_ABS
#define I_ERR_REL        0.027     // INA181 이득 ±1 % + R_CS ±1 % + R_CS TCR ±100 ppm × 65 °C (±0.65 %)
#define I_ERR_ABS        0.0024    // A: INA181 오프셋 1 mA + V_LIM 0.5 + DAC TUE·영점 0.5 + R3/R_ADJ 비율 0.3 + 여유 0.1
// 노드 P 블리드: R_CS를 지나지만 부하로 가지 않는 전류 (R_PD 10k 1 % ∥ R_MON1+R_MON2 25k)
#define R_BLEED          7143.0    // Ω. 5.12 V에서 0.72 mA. 보정 뒤 남는 오차 약 5 µA

// 온도 보정
#define T_FALLBACK       85.0      // 센서를 못 읽을 때 쓰는 최저 온도 (마지막 정상 값이 더 높으면 그 값)
#define T_GRAD           5.0       // 센서 → LMH6321 주변 온도 차, 시제품에서 잼
#define T_ALERT_FORCE    100.0     // ALERT 중 강제로 쓰는 온도

// 시간
#define T_TEMP_PERIOD_MS 1000
#define T_LOOP_PERIOD_MS 10
#define T_TRIP_MS        100       // 방식 A: 허용 초과가 이만큼 이어지면 끊음
#define R_PATH_MAX       1.0       // Ω, 노드 P → 부하 → 보드 GND 왕복 허용 저항 (F1 + 케이블 + 커넥터)
#define V_SNS_MARGIN     0.10      // V, V_P_MON·리드백 오차 + 정착 과도분
#define V_OV_MARGIN      0.15      // V, 노드 P 과전압 판정 여유
#define T_SNS_MS         100       // 센스 이상이 이만큼 이어지면 채널 끔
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
    // 마지막 정상 값이 더 뜨거우면 그대로 둠: 식었다는 근거 없이 온도를 낮춰 허용 전류를 올리지 않음
    if (++ts_fail >= 3) { t_board = fmaxf(t_board, T_FALLBACK); ts_seen = false; report(WARN_TS_LOST); }
}
```

## 허용 전류 계산

표를 저장하지 않고 README의 식을 바로 풉니다. 표 값(예: 85 °C·0 V → 87 mA, 70 °C·3.7 V → 195 mA, 100 °C·0 V → 50 mA)과 같은 결과가 나옵니다.

```c
volatile bool alert_active = false;   // TEMP_ALERT_N 상태 (부팅 때 핀을 읽어 초기화)
volatile bool ef_pending = false;     // BUF_EF_N 하강 에지가 있었음
uint32_t alert_since;

// 계산에 쓸 온도: 센서 오차와 센서-LMH6321 온도 차를 더함
float t_eff(void) {
    float margin = (t_board > 75.0) ? 2.0 : 1.0;     // DSG 정확도: 75 °C 위 ±2 °C
    float t = t_board + margin + T_GRAD;
    if (alert_active) t = fmaxf(t, T_ALERT_FORCE);
    return t;
}

// (V_PLUS − V − R_SER·I)·I + P_IDLE ≤ (TJ_MAX − T)/THETA_JA 를 I에 대해 풂.
// 사양 상한(I_CAP)으로 자르지 않은 열 한계를 돌려줌 (상한은 사용자 설정 쪽에서 자름).
float i_allow(float v_out, float t) {
    float p = (TJ_MAX - t) / THETA_JA - P_IDLE;
    if (p <= 0) return 0;
    float a = V_PLUS - v_out;
    float disc = a * a - 4 * R_SER * p;
    if (disc < 0) return 1.0;                        // 어떤 전류에서도 P_MAX 아래
    return (a - sqrtf(disc)) / (2 * R_SER);
}

// 하드웨어 제한 목표값 (공칭). 제한은 R_CS 전류(= 부하 + 블리드)에 걸리므로:
//  - 열 한계(i_th)는 LMH6321을 지나는 전체 전류라 그대로 쓰고, 오차 위쪽 끝에서도 넘지 않게 낮추고,
//  - 사용자 설정은 부하 전류라 블리드를 더한 뒤 오차 아래쪽 끝에서도 그 전류가 나오게 올림 (200 mA 사양 보장).
float i_target(float i_user, float i_th, float i_bleed) {
    float i_hi = (i_th - I_ERR_ABS) / (1 + I_ERR_REL);
    float i_lo = (i_user + i_bleed) * (1 + I_ERR_REL) + I_ERR_ABS;
    return fmaxf(0.0f, fminf(i_lo, i_hi));
}
```

- 0 V·85 °C: 열 한계 87.3 mA → 목표 82.7 mA. 70 °C·3.7 V: 195 → 188 mA. 25 °C·5.12 V에서 사용자 200 mA → 블리드 0.72 mA를 더해 목표 208.5 mA(V_ADJ 0.43 V)라 하드웨어 최대 251 mA 안입니다.
- 블리드(`R_BLEED`)는 R_PD와 V_P_MON 분압기로 흐르는 전류입니다. R_CS를 지나 I_MON에는 잡히지만 부하로는 가지 않습니다. 전압에 비례하는 정해진 값이라 계산해서 뺍니다.
- I_MON 읽기에는 D301 BAT54S 클램프 누설도 들어갑니다. 누설이 R304 1 kΩ에 걸려 I_MON 전압이 어긋나고, 10 V/A라 1 µA가 0.1 mA입니다. 가장 큰 것은 부하 전류가 0 근처일 때 상부 다이오드(역전압 약 3.3 V)로 VDDA에서 들어오는 누설이라 읽기가 커지는 쪽입니다: 50 °C 이하 0.2 mA 미만, 70 °C 약 0.9 mA, 85 °C 최대 약 2.8 mA(BAT54S 데이터시트 곡선에서 추정, 최대값 기준). 전류 제한(INA181 → U7, R303 쪽)에는 들어가지 않고 MCU 읽기(보고·방식 A·열 판정)에만 들어갑니다. 방식 A는 크게 읽어 일찍 끊는 안전 쪽이고, 열 판정 오차는 200 mA 대비 1.4 % 이하입니다. 정밀한 저전류 읽기가 필요하면 리드백 ADC(MCP3564R)를 씁니다.

## 채널 루프 (10 ms마다, 채널 8개)

```c
struct ch {
    bool  on;            // false면 V_ADJ_MAX, 출력 0 V 유지
    float v_set;         // 사용자가 설정한 셀 전압
    float i_user;        // 사용자가 설정한 전류 제한 (≤ I_CAP)
    int   over_ms;       // 방식 A: 허용 초과 누적 시간
    int   sns_ms;        // 센스 경로 이상 누적 시간
    bool  tripped;       // 방식 A로 끊김
};

// 메인 루프 10 ms 틱: 인터럽트가 남긴 일을 먼저 처리한 뒤 채널 루프
void tick_10ms(void) {
    if (ef_pending) {
        ef_pending = false;
        for (int n = 0; n < 8; n++) ch_off(n);
        report(FAULT_BUF_THERMAL, t_board);
    }
    for (int n = 0; n < 8; n++) ch_loop(&chs[n], n);
}

void ch_loop(struct ch *c, int n) {
    if (!c->on) return;                                // 꺼진 채널은 제한을 다시 올리지 않음
    float i_rcs  = adc_read(I_MON[n]) / 10.0;          // MCU ADC, 10 V/A: R_CS 전류 (부하 + 블리드)
    float v_meas = adc_read(V_P_MON[n]) * 2.5;         // MCU ADC, R505 15k / R506 10k
    float i_bleed = fmaxf(c->v_set, v_meas) / R_BLEED; // 높은 쪽: 사용자 전류를 줄이지 않게
    float i_meas = i_rcs - v_meas / R_BLEED;           // 부하 전류 (보고·판정용)
    float v = fminf(c->v_set, v_meas);                 // 낮은 쪽이 손실이 큼 (단락이면 0 V)
    if (sense_check(c, n, v_meas, i_meas)) return;      // 센스 고장이면 채널을 끄고 끝
    float i_th = i_allow(v, t_eff());

    if (vadj_ok) {                                         // 방식 B (기본)
        float i_set = i_target(c->i_user, i_th, i_bleed);
        vadj_write(n, V_LIM2 - i_set * R_LIM);         // I_LIM = (2.511 − V_ADJ) / 10 Ω
        return;
    }
    // 방식 A: 하드웨어 제한은 126 mA(DAC 없음)나 251 mA(DAC 0 V)로 고정
    if (c->tripped) return;
    // 사용자 제한은 부하 전류(i_meas), 열 한계는 LMH6321 전체 전류(i_rcs)로 판정
    if (i_meas > c->i_user || i_rcs > i_th) {
        c->over_ms += T_LOOP_PERIOD_MS;
        if (c->over_ms >= T_TRIP_MS) {
            dac_write(n, 0.0);                         // 출력 0 V
            c->tripped = true;
            report(FAULT_OVERLOAD, n, i_meas, v_meas, t_board);
        }
    } else {
        c->over_ms = max(0, c->over_ms - T_LOOP_PERIOD_MS);
    }
}

// 셀 전압 설정 바꾸기: 제한을 먼저 쓰고 출력 DAC를 바꿈
// 꺼졌거나 방식 A로 끊긴 채널은 값만 저장하고 출력은 0 V로 둠 (다시 켜는 것은 ch_on()만)
void ch_set_v(struct ch *c, int n, float v_new) {
    if (!c->on || c->tripped) { c->v_set = v_new; return; }
    float v_p = adc_read(V_P_MON[n]) * 2.5;
    float v = fminf(v_new, fminf(c->v_set, v_p));
    float i_bleed = fmaxf(fmaxf(v_new, c->v_set), v_p) / R_BLEED;
    if (vadj_ok)
        vadj_write(n, V_LIM2 - i_target(c->i_user, i_allow(v, t_eff()), i_bleed) * R_LIM);
    c->v_set = v_new;
    dac_write(n, v_new);                               // DAC8830, SPI 모드 0
}

// 채널 켜기 (사용자 명령, 방식 A 자동 재시도): 보호 상태를 모두 지운 뒤
// 0 V 기준 제한을 먼저 쓰고 출력 DAC를 씀. 출력을 다시 내는 경로는 이것 하나뿐
void ch_on(struct ch *c, int n) {
    c->tripped = false;
    c->over_ms = 0;
    c->sns_ms  = 0;
    if (vadj_ok)
        vadj_write(n, V_LIM2 - i_target(c->i_user, i_allow(0.0f, t_eff()), c->v_set / R_BLEED) * R_LIM);
    c->on = true;
    dac_write(n, c->v_set);
}
```

- **끊긴 채널 보호:** 방식 A로 끊긴 채널(`tripped`)은 `on`이 참이어도 `ch_loop()`가 바로 돌아가므로, 이때 출력 DAC를 쓰면 과부하·열 판정 없이 출력이 다시 나옵니다. 그래서 `ch_set_v()`는 꺼졌거나 끊긴 채널에서 값만 저장하고, 출력은 `ch_on()`으로만 다시 냅니다.

- 전압을 내리는 순간 손실이 커지므로, 이전 전압과 새 전압 중 낮은 쪽으로 계산한 제한을 출력 DAC보다 먼저 씁니다. DAC60508 정착 시간은 수 µs라 바로 이어서 출력 DAC를 써도 됩니다.
- 제한이 걸려 출력 전압이 내려가면 `v_meas`가 낮아져 다음 틱(10 ms)에 제한이 더 내려갑니다. 단락이면 0 V 기준 허용 전류(25 °C 약 200 mA 이상, 85 °C 83 mA)로 수렴합니다.
- 방식 A에서 끊긴 채널은 사용자가 다시 켜거나, 온도가 내려가 `i_allow`가 측정 전류보다 커진 뒤 `ch_on()`으로 다시 켭니다(예: 5초 기다린 뒤 한 번만 자동 재시도).

## 센스 경로 진단 (V_P_MON)

정밀 루프(INA188)와 리드백(MCP3564R)은 둘 다 S+/S−를 봅니다. 센스선이 단락되거나(S+ = S−) 역결선되면 둘이 함께 "출력이 낮다"고 보고, 루프는 노드 P를 D2 클램프(6.7–7.7 V: 항복 시작 6.70 V, CL 전류·85 °C에서 최대 약 7.7 V)까지 올려 셀 입력에 과전압이 걸립니다. S+/S−와 무관하게 노드 P를 직접 재는 것은 V_P_MON뿐이라 이것으로 잡습니다.

```c
// ch_loop()에서 10 ms마다. true면 채널을 껐다는 뜻
bool sense_check(struct ch *c, int n, float v_p, float i_load) {
    float v_rb  = rb_volts(n);                         // MCP3564R 리드백 (S+ − S−), 채널당 약 30 Hz 갱신
    float drop  = fmaxf(i_load, 0.0f) * R_PATH_MAX;    // 정상일 때 V_P − V_LOAD의 최대값
    bool  ov    = v_p > c->v_set + drop + V_OV_MARGIN; // 노드 P가 설정보다 높음 (리드백과 무관)
    bool  gap   = (v_p - v_rb) > drop + V_SNS_MARGIN   // 리드백이 노드 P보다 너무 낮음 (센스 단락·역결선)
               || (v_rb - v_p) > V_SNS_MARGIN;         // 리드백이 노드 P보다 높음 (다른 채널에 물림·외부 전원)
    if (ov || gap) c->sns_ms += T_LOOP_PERIOD_MS;
    else           c->sns_ms = 0;
    if (c->sns_ms < T_SNS_MS) return false;
    ch_off(n);                                         // on = false, V_ADJ 최대(제한 약 1 mA), 출력 DAC 0 V
    report(FAULT_SENSE, n, v_p, v_rb, i_load);         // 사용자가 배선을 고치고 다시 켤 때까지 유지
    return true;
}
```

- **판정 기준:** 정상이면 V_P − V_LOAD = 부하 전류 × (F1 + 포스선 + 귀환선)입니다. `R_PATH_MAX` 1 Ω이면 200 mA에서 0.2 V까지 정상으로 봅니다. 긴 케이블을 쓰면 늘립니다.
- **과전압 판정(`ov`)이 핵심:** 리드백 ADC까지 함께 틀린 경우에도 노드 P만으로 판정합니다. 설정 5 V·200 mA에서 노드 P가 5.35 V를 넘으면 걸립니다. D2 항복 시작(최소 6.70 V, −40 °C에서 약 6.44 V)보다 아래라 D2가 도통하기 전에 판정합니다.
- **시간 거름:** 전압 설정을 바꾸면 정착(약 40 µs)과 리드백 갱신 지연(약 33 ms) 동안 차이가 생기므로 100 ms 이어질 때만 끕니다. 그동안 셀 입력에 걸리는 전압은 최대 D2 클램프 수준(약 7.7 V)이라 BMS 셀 입력 허용 범위를 시제품에서 확인하세요.
- **감지선 끊김:** R_SL±(1 kΩ)가 커넥터 전압으로 대신 조정하므로 위험하지 않습니다. 이때 V_P − V_LOAD가 F1 강하 수준까지 줄어드는 것은 기존 배선 저항 진단(경고)이 맡습니다.
- **채널을 켠 직후:** 리드백 첫 값이 들어오기 전(최대 약 33 ms)에는 `rb_volts()`가 이전 값을 줄 수 있으니, 켠 뒤 첫 갱신까지 `gap` 판정은 건너뜁니다(`ov`는 바로 적용).

## 경보와 차단

```c
void ch_off(int n) {                                   // 메인 루프에서만 부름 (SPI 사용)
    chs[n].on = false;
    if (vadj_ok) vadj_write(n, V_ADJ_MAX);             // 제한 약 1 mA (오차 포함 0–3.3 mA)
    dac_write(n, 0.0);                                 // 출력 0 V
}

// TEMP_ALERT_N EXTI (양쪽 에지)
void temp_alert_isr(void) {
    alert_active = (gpio_read(TEMP_ALERT_N) == 0);     // 비교기 모드: 90 °C에서 Low, 80 °C 아래에서 High
    if (alert_active) alert_since = now_ms();
}

// BUF_EF_N EXTI (하강 에지): LMH6321 열 차단. R405 10k가 +3V3_D로 당김.
// SPI를 쓰지 않고 표시만 남김 → 다음 10 ms 틱에서 모든 채널 끔.
// LMH6321은 스스로 출력을 끊으므로 10 ms 늦어도 됨.
void buf_ef_isr(void) {
    ef_pending = true;
}

// 1초마다
void alert_task(void) {
    if (alert_active && now_ms() - alert_since > T_ALERT_OFF_MS) {
        for (int n = 0; n < 8; n++) if (chs[n].on) ch_off(n);
        report(FAULT_BOARD_OVERTEMP, t_board);
    }
}
```

- `TEMP_ALERT_N`은 펌웨어가 멈춰도 TMP1075가 스스로 내립니다. 부팅 전 기본값은 80 °C / 75 °C이고, `ts_init()`이 90 °C / 80 °C로 바꿉니다.
- ALERT 동안에는 `t_eff()`가 100 °C 이상을 쓰므로 모든 채널 허용 전류가 바로 줄어듭니다(0 V에서 열 한계 50 mA, 오차를 빼면 목표 46 mA).
- 열 차단(EF)이 풀려도 채널은 꺼진 채로 둡니다. 사용자가 다시 켜야 합니다.

## 부팅 순서

```c
void board_init(void) {
    // 리셋 직후 SPI·CS 핀은 기본값(아날로그 입력, 고임피던스) 그대로 둠
    delay_ms(T_RAIL_MS);               // +5V_A(DAC8830 VDD, +3V3_ADC 원천)가 오를 때까지 대기
    gpio_init();                       // 모든 CS High, SPI 모드 0, 16 MHz 이하
    dac8830_all(0.0);                  // 출력 DAC 8개 0 V (켜질 때 값은 DAC8830 POR)
    vadj_init();                       // GAIN 설정 + 모든 V_ADJ = 2.5 V (제한 약 1 mA), 점검
    alert_since = now_ms();
    alert_active = (gpio_read(TEMP_ALERT_N) == 0);   // 에지를 놓쳤을 수 있으니 핀을 직접 읽음
    ef_pending   = (gpio_read(BUF_EF_N) == 0);
    exti_enable(TEMP_ALERT_N, BOTH_EDGES);
    exti_enable(BUF_EF_N, FALLING_EDGE);
    ts_init();                         // 실패하면 t_board = T_FALLBACK(85 °C)으로 동작
    for (int n = 0; n < 8; n++) chs[n].on = false;   // 사용자가 켤 때 on = true, ch_set_v()
}
```

- `T_RAIL_MS` = 20 ms: DAC8830 디지털 입력 절대 최대가 VDD + 0.3 V라, `+3V3_D`(MCU)가 `+5V_A_CH1`보다 먼저 올라온 상태에서 CS·SCLK·SDI를 High로 구동하면 DAC 입력 보호 다이오드로 전류가 흘러 꺼진 `+5V_A_CH1`를 거꾸로 띄웁니다. `+5V_A`는 `+12V_ISO`가 오른 뒤 약 1.4 ms(U10 C_NR 1 nF)에 올라오므로 20 ms면 넉넉합니다. MCP3564R(`+3V3_ADC`, `+5V_A`에서 만듦)도 같은 이유로 이 대기의 덕을 봅니다. 데이터시트의 "VDD 상승 → CS Low 최소 10 µs" 조건도 함께 만족합니다.
- 출력 DAC를 0 V로 만들고 V_ADJ를 올린 뒤에 채널을 켭니다. `vadj_init()` 전까지는 V_ADJ가 0 V라 제한이 251 mA인데, 출력이 0 V이고 부하(셀 입력)는 전류를 거의 끌지 않아 문제없습니다.
- 메인 루프: 10 ms마다 `tick_10ms()`, 1초마다 `ts_task()`, `alert_task()`, `vadj_check()`.

## 시제품에서 정할 값

| 값 | 지금 | 정하는 방법 |
|---|---|---|
| `THETA_JA` | 38 °C/W | 8채널 동시 부하에서 LMH6321 윗면 온도 TT를 재서 TJ ≈ TT + 2.5 × PD로 구함, 팬 켬/끔 각각 |
| `T_GRAD` | 5 °C | 같은 시험에서 TMP1075 값과 LMH6321 옆 보드 온도의 차 |
| `T_TRIP_MS` | 100 ms | LMH6321 열 시정수보다 충분히 짧은지 확인 |
| `FAN_RISE_C_PER_MIN` | 10 °C/분 | 팬을 끈 상태의 실제 상승 속도로 맞춤 |
| `R_BLEED` | 7143 Ω | 출력을 띄운 채(부하 없음) 0 V·2.5 V·5 V에서 I_MON을 읽어 기울기로 확인. 채널마다 저장해도 됨 |
| `I_ERR_REL`, `I_ERR_ABS` | 2.7 %, 2.4 mA | 출고 시험: 채널마다 V_ADJ 0 / 1 / 2 V에서 단락 전류(공칭 251 / 151 / 51 mA)를 재서 확인. 126 mA 근처에서 멈추면 `V_ADJ` 배선 끊김 |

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
