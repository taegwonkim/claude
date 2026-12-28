# TMP1075 온도 기반 채널 보호 펌웨어 의사코드

LMH6321 출력 버퍼(채널 8개)의 손실을 보드 온도에 맞춰 감시하고, 넘으면 채널을 끄는 펌웨어입니다. 근거는 `kicad/README.md`의 "LMH6321 발열 대책", "TMP1075 보드 온도 센서 점검", "전류 제한 고정 220 mA", "공유 SPI 버스 모드" 절과 TI 데이터시트 SBOS854F(TMP1075), SLVSE84D(TLV767)입니다.

## 하드웨어

- **전류 제한은 고정입니다.** V_LIM = 4.096 V × 12.3k / 22.9k = 2.200 V(R301 10.6 kΩ, R302 12.3 kΩ, 0.1 %)이고 **I_LIM = V_LIM / 10 Ω = 220 mA**입니다. 오차를 넣으면 212.6–227.4 mA입니다. 펌웨어는 이 값을 바꿀 수 없고, 정전류 동작은 이 값에서만 일어납니다.
- **채널 끄기는 LDO EN으로 합니다.** 채널마다 시트 4 U601 TLV76701의 EN이 MCU GPIO `LDO_EN_CHn`에 연결되어 있고, R603 R_EN 100 kΩ이 GND_PWR로 당깁니다.
  - EN 문턱(SLVSE84D): High 최소 1.2 V, Low 최대 0.4 V. EN 내부 풀업 400 nA × 100 kΩ = 40 mV라 GPIO가 Hi-Z이면 꺼진 상태입니다.
  - 꺼지면 LDO 출력 풀다운(1.2 mA)이 +10V5_CHn을 방전하고, LMH6321 V+가 0 V로 내려가 출력단이 멈춥니다. 출력은 노드 P의 R_PD 10 kΩ으로 0 V 쪽으로 내려갑니다.
  - **MCU 리셋·부팅·워치독 리셋 동안** GPIO가 Hi-Z라 모든 채널이 꺼집니다. 펌웨어가 멈추면 워치독 리셋으로 모든 채널이 꺼지는 쪽으로 갑니다.
- **LMH6321 열 차단(EF)은 채널마다 따로 읽습니다.** EF(오픈 컬렉터)를 채널마다 `BUF_EF_N_CHn` → R_EF 10 kΩ(`+3V3_D` 풀업) → MCU GPIO로 받습니다. 이전에는 8채널을 한 넷으로 묶었는데, LDO EN으로 꺼진 채널은 V+가 0 V라 EF 핀 상태가 데이터시트에 정해져 있지 않아 공유선을 Low로 잡을 수 있었습니다. 지금은 켜진 채널의 EF만 보고, Low인 채널만 끕니다.
- 펌웨어 보호는 "허용값을 넘는 상태가 100 ms 이어지면 끈다" 한 가지입니다. 허용값은 사용자 전류 설정과 온도·출력 전압으로 계산한 열 한계 중 작은 쪽입니다. 온도에 따라 전류를 단계적으로 줄이는 동작은 없습니다.

```c
// 채널 n = 0..7 → LDO_EN_CH(n+1), 푸시풀 3.3 V 출력. 부팅 전에는 Hi-Z (R_EN이 Low로 당김)
void ldo_en(int n, bool on) {
    gpio_write(LDO_EN[n], on ? 1 : 0);
}
```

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
#define I_CAP            0.200     // A, 사양 상한 (사용자 설정 최대, I_LIM_HW 최소 212.6 mA보다 작음)

// 전류 제한 회로 (README "전류 제한 고정 220 mA")
#define I_LIM_HW         0.220     // A, V_LIM 2.200 V (R301 10.6k / R302 12.3k, VREF 4.096 V) / 10 Ω
// 제한 전류 오차: I_real = I_LIM_HW x (1 ± I_ERR_REL) ± I_ERR_ABS → 212.6–227.4 mA
#define I_ERR_REL        0.027     // INA181 이득 ±1 % + R_CS ±1 % + R_CS TCR ±100 ppm × 65 °C (±0.65 %)
#define I_ERR_ABS        0.0015    // A: INA181 오프셋 1 mA + V_LIM 0.5 mA
// 노드 P 블리드: R_CS를 지나지만 부하로 가지 않는 전류 (R_PD 10k 1 % ∥ R_MON1+R_MON2 25k)
#define R_BLEED          7143.0    // Ω. 5.12 V에서 0.72 mA. 보정 뒤 남는 오차 약 5 µA

// 온도 보정
#define T_FALLBACK       85.0      // 센서를 못 읽을 때 쓰는 최저 온도 (마지막 정상 값이 더 높으면 그 값)
#define T_GRAD           5.0       // 센서 → LMH6321 주변 온도 차, 시제품에서 잼
#define T_ALERT_FORCE    100.0     // ALERT 중 강제로 쓰는 온도

// 시간
#define T_TEMP_PERIOD_MS 1000
#define T_LOOP_PERIOD_MS 10
#define T_TRIP_MS        100       // 허용 초과가 이만큼 이어지면 채널 끔
#define T_EN_MS          2         // EN High 뒤 +10V5_CH 상승 대기 (소프트스타트 약 0.5 ms + 여유)
#define T_EF_MASK_MS     10        // 켠 직후 EF를 무시하는 시간 (V+가 오르는 동안 EF 상태 불확실)
#define T_RETRY_MS       5000      // 과부하로 꺼진 뒤 자동 재시도까지 (한 번만)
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

// 하드웨어 제한에 걸려 있는지 (정전류 상태): 리드백 진단에서 제외할 때 씀
bool limiting(float i_rcs) {
    return i_rcs >= I_LIM_HW * (1 - I_ERR_REL) - I_ERR_ABS;    // 220 × 0.973 − 1.5 = 212.6 mA
}
```

- 0 V·85 °C: 열 한계 87.3 mA, 70 °C·3.7 V: 195 mA. 이 값을 넘는 전류가 100 ms 이어지면 채널을 끕니다.
- 사용자 전류 설정(`i_user` ≤ 200 mA)은 이제 **차단 문턱**입니다. 부하 전류가 이 값을 넘으면 끄고, 220 mA보다 낮은 값으로 정전류를 만들지는 않습니다.
- 단락: 하드웨어가 220 mA(최대 227.4 mA)로 막고, 이 값은 항상 `i_user`(200 mA 이하)보다 크므로 100 ms 안에 반드시 꺼집니다. 그동안 LMH6321 손실은 약 2.6 W, 에너지 약 0.26 J입니다.
- 블리드(`R_BLEED`)는 R_PD와 V_P_MON 분압기로 흐르는 전류입니다. R_CS를 지나 I_MON에는 잡히지만 부하로는 가지 않습니다. 전압에 비례하는 정해진 값이라 계산해서 뺍니다. 하드웨어 제한 최소 212.6 mA에서 블리드 0.72 mA를 빼도 부하 쪽은 약 212 mA라 200 mA 사양을 지킵니다.
- I_MON 읽기에는 D301 BAT54S 클램프 누설도 들어갑니다. 누설이 R304 1 kΩ에 걸려 I_MON 전압이 어긋나고, 10 V/A라 1 µA가 0.1 mA입니다. 가장 큰 것은 부하 전류가 0 근처일 때 상부 다이오드(역전압 약 3.3 V)로 VDDA에서 들어오는 누설이라 읽기가 커지는 쪽입니다: 50 °C 이하 0.2 mA 미만, 70 °C 약 0.9 mA, 85 °C 최대 약 2.8 mA(BAT54S 데이터시트 곡선에서 추정, 최대값 기준). 전류 제한(INA181 → U7, R303 쪽)에는 들어가지 않고 MCU 읽기(보고·차단 판정)에만 들어갑니다. 크게 읽어 일찍 끊는 안전 쪽이고, 열 판정 오차는 200 mA 대비 1.4 % 이하입니다. 정밀한 저전류 읽기가 필요하면 리드백 ADC(MCP3564R)를 씁니다.

## 채널 루프 (10 ms마다, 채널 8개)

```c
struct ch {
    bool  on;            // false면 EN Low, 출력 DAC 0 V
    float v_set;         // 사용자가 설정한 셀 전압
    float i_user;        // 사용자가 설정한 차단 전류 (≤ I_CAP)
    int   over_ms;       // 허용 초과 누적 시간
    int   sns_ms;        // 센스 경로 이상 누적 시간
    bool  tripped;       // 과부하·열로 꺼짐 (자동 재시도 대상)
    bool  retried;       // 자동 재시도를 이미 했는지
    uint32_t trip_at;    // 꺼진 시각
    uint32_t on_at;      // 켠 시각 (EF 무시 구간)
};

// 메인 루프 10 ms 틱
void tick_10ms(void) {
    for (int n = 0; n < 8; n++) ch_loop(&chs[n], n);
}

// LMH6321 열 차단: 켜진 채널의 BUF_EF_N_CHn만 봄 (꺼진 채널은 V+ = 0 V라 EF 상태가 정해지지 않음)
// LMH6321은 스스로 출력을 끊으므로 10 ms 늦게 읽어도 됨. 그 채널만 끄고 자동 재시도는 하지 않음
bool ef_check(struct ch *c, int n) {
    if (now_ms() - c->on_at < T_EF_MASK_MS) return false;
    if (gpio_read(BUF_EF_N[n]) != 0) return false;
    ch_off(n);                                         // DAC 0 V → EN Low, tripped 지움
    report(FAULT_BUF_THERMAL, n, t_board);
    return true;
}

void ch_loop(struct ch *c, int n) {
    if (c->tripped) { retry_check(c, n); return; }
    if (!c->on) return;
    if (ef_check(c, n)) return;                        // 이 채널 LMH6321 열 차단이면 끄고 끝
    float i_rcs  = adc_read(I_MON[n]) / 10.0;          // MCU ADC, 10 V/A: R_CS 전류 (부하 + 블리드)
    float v_meas = adc_read(V_P_MON[n]) * 2.5;         // MCU ADC, R505 15k / R506 10k
    float i_meas = i_rcs - v_meas / R_BLEED;           // 부하 전류 (보고·판정용)
    float v = fminf(c->v_set, v_meas);                 // 낮은 쪽이 손실이 큼 (단락이면 0 V)
    if (sense_check(c, n, v_meas, i_meas)) return;      // 센스 고장이면 채널을 끄고 끝
    float i_th = i_allow(v, t_eff());

    // 사용자 문턱은 부하 전류(i_meas), 열 한계는 LMH6321 전체 전류(i_rcs)로 판정
    if (i_meas > c->i_user || i_rcs > i_th) {
        c->over_ms += T_LOOP_PERIOD_MS;
        if (c->over_ms >= T_TRIP_MS) {
            ch_off(n);                                 // 출력 DAC 0 V → EN Low
            c->tripped = true;
            c->trip_at = now_ms();
            report(FAULT_OVERLOAD, n, i_meas, v_meas, t_board);
        }
    } else {
        c->over_ms = max(0, c->over_ms - T_LOOP_PERIOD_MS);
    }
}

// 과부하·열로 꺼진 채널: 5초 뒤, 0 V 기준 열 한계가 사용자 문턱보다 크면 한 번만 다시 켬
void retry_check(struct ch *c, int n) {
    if (c->retried || now_ms() - c->trip_at < T_RETRY_MS) return;
    if (i_allow(0.0f, t_eff()) < c->i_user) return;   // 아직 뜨거움: 기다림
    c->retried = true;
    ch_on(c, n);
}

// 셀 전압 설정 바꾸기
// 꺼졌거나 끊긴 채널은 값만 저장하고 출력은 0 V로 둠 (다시 켜는 것은 ch_on()만)
void ch_set_v(struct ch *c, int n, float v_new) {
    c->v_set = v_new;
    if (!c->on || c->tripped) return;
    dac_write(n, v_new);                               // DAC8830, SPI 모드 0
}

// 채널 켜기 (사용자 명령, 자동 재시도): 보호 상태를 지운 뒤
// 출력 DAC 0 V → EN High → T_EN_MS 대기 → 출력 DAC. 출력을 다시 내는 경로는 이것 하나뿐
void ch_on(struct ch *c, int n) {
    bool user = !c->tripped;                           // 사용자 명령이면 재시도 기록도 지움
    c->tripped = false;
    c->over_ms = 0;
    c->sns_ms  = 0;
    if (user) c->retried = false;
    dac_write(n, 0.0);
    ldo_en(n, true);
    delay_ms(T_EN_MS);                                 // 메인 루프에서만 부름
    c->on = true;
    c->on_at = now_ms();
    dac_write(n, c->v_set);
}
```

- **끊긴 채널 보호:** 꺼진 채널(`on` 거짓)이나 끊긴 채널(`tripped`)에서 `ch_set_v()`는 값만 저장합니다. 출력은 `ch_on()`으로만 다시 내므로, EN을 켜고 기다리는 순서를 건너뛰지 않습니다.
- **켜는 순서:** 출력 DAC를 먼저 0 V로 두고 EN을 올립니다. +10V5_CHn이 오르는 동안(약 0.5 ms) 전압·전류 루프가 0 V 목표에서 출발하므로 출력이 튀지 않아야 합니다. 시제품에서 EN을 켤 때 출력 파형을 확인하세요.
- 전압을 바꿔도 하드웨어 제한은 그대로라 순서 제약이 없습니다. 낮은 전압에서 손실이 커지면 다음 판정(10 ms마다, 100 ms 누적)에서 끕니다.
- 자동 재시도는 한 번만 합니다. 다시 꺼지면 사용자가 켤 때까지 꺼진 채로 둡니다.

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
    ch_off(n);                                         // on = false, 출력 DAC 0 V, EN Low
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
    chs[n].tripped = false;                            // 자동 재시도 취소 (과부하 판정만 다시 세움)
    dac_write(n, 0.0);                                 // 출력 DAC 0 V
    ldo_en(n, false);                                  // LMH6321 V+ 끔 → 출력 0 V 쪽
}

// TEMP_ALERT_N EXTI (양쪽 에지)
void temp_alert_isr(void) {
    alert_active = (gpio_read(TEMP_ALERT_N) == 0);     // 비교기 모드: 90 °C에서 Low, 80 °C 아래에서 High
    if (alert_active) alert_since = now_ms();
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
- ALERT 동안에는 `t_eff()`가 100 °C 이상을 쓰므로 모든 채널 열 한계가 바로 낮아집니다(0 V에서 50 mA). 이를 넘는 채널은 100 ms 뒤 꺼집니다.
- 열 차단(EF)은 그 채널만 끕니다. EF가 풀려도 채널은 꺼진 채로 두고, 사용자가 다시 켜야 합니다(`ch_off()`는 `tripped`를 지워 자동 재시도도 하지 않음). 한 채널이 열 차단될 만큼 보드가 뜨거우면 TMP1075 ALERT와 열 한계 판정이 나머지 채널을 따로 처리합니다.
- EF는 인터럽트를 쓰지 않고 10 ms 루프에서 읽습니다. 8개 핀이 STM32 EXTI 번호(핀 번호 0–15)를 나눠 쓸 필요가 없고, LMH6321 열 차단은 칩이 스스로 출력을 끊으므로 늦어도 10 ms면 충분합니다.

## 부팅 순서

```c
void board_init(void) {
    // 리셋 직후 SPI·CS·LDO_EN 핀은 기본값(아날로그 입력, 고임피던스) 그대로 둠
    // → R_EN이 모든 EN을 Low로 당겨 채널 LDO 8개가 꺼져 있음
    delay_ms(T_RAIL_MS);               // +5V_A(DAC8830 VDD, +3V3_ADC 원천)가 오를 때까지 대기
    gpio_init();                       // LDO_EN_CH1..8 출력 Low, BUF_EF_N_CH1..8 입력, 모든 CS High, SPI 모드 0, 16 MHz 이하
    dac8830_all(0.0);                  // 출력 DAC 8개 0 V (켜질 때 값은 DAC8830 POR)
    alert_since = now_ms();
    alert_active = (gpio_read(TEMP_ALERT_N) == 0);   // 에지를 놓쳤을 수 있으니 핀을 직접 읽음
    exti_enable(TEMP_ALERT_N, BOTH_EDGES);
    ts_init();                         // 실패하면 t_board = T_FALLBACK(85 °C)으로 동작
    for (int n = 0; n < 8; n++) chs[n].on = false;   // 사용자가 켤 때 ch_on()
}
```

- `T_RAIL_MS` = 20 ms: DAC8830 디지털 입력 절대 최대가 VDD + 0.3 V라, `+3V3_D`(MCU)가 `+5V_A_CH1`보다 먼저 올라온 상태에서 CS·SCLK·SDI를 High로 구동하면 DAC 입력 보호 다이오드로 전류가 흘러 꺼진 `+5V_A_CH1`를 거꾸로 띄웁니다. `+5V_A`는 `+12V_ISO`가 오른 뒤 약 1.4 ms(U10 C_NR 1 nF)에 올라오므로 20 ms면 넉넉합니다. MCP3564R(`+3V3_ADC`, `+5V_A`에서 만듦)도 같은 이유로 이 대기의 덕을 봅니다. 데이터시트의 "VDD 상승 → CS Low 최소 10 µs" 조건도 함께 만족합니다.
- 부팅하는 동안 채널 LDO는 R_EN으로 꺼져 있어 출력이 나오지 않습니다. 출력 DAC를 0 V로 만든 뒤 사용자가 켜는 채널만 `ch_on()`으로 켭니다.
- SPI 공유 버스의 칩(DAC8830, MCP3564R)은 모두 모드 0이라 모드를 바꾸지 않습니다.
- 메인 루프: 10 ms마다 `tick_10ms()`, 1초마다 `ts_task()`, `alert_task()`. 워치독을 켜 두면 펌웨어가 멈출 때 리셋 → 모든 EN Low로 채널이 꺼집니다.

## 시제품에서 정할 값

| 값 | 지금 | 정하는 방법 |
|---|---|---|
| `THETA_JA` | 38 °C/W | 8채널 동시 부하에서 LMH6321 윗면 온도 TT를 재서 TJ ≈ TT + 2.5 × PD로 구함, 팬 켬/끔 각각 |
| `T_GRAD` | 5 °C | 같은 시험에서 TMP1075 값과 LMH6321 옆 보드 온도의 차 |
| `T_TRIP_MS` | 100 ms | LMH6321 열 시정수보다 충분히 짧은지 확인 |
| `FAN_RISE_C_PER_MIN` | 10 °C/분 | 팬을 끈 상태의 실제 상승 속도로 맞춤 |
| `R_BLEED` | 7143 Ω | 출력을 띄운 채(부하 없음) 0 V·2.5 V·5 V에서 I_MON을 읽어 기울기로 확인. 채널마다 저장해도 됨 |
| `I_ERR_REL`, `I_ERR_ABS` | 2.7 %, 1.5 mA | 출고 시험: 채널마다 단락 전류(공칭 220 mA)를 재서 212.6–227.4 mA 안인지 확인 |
| `T_EN_MS` | 2 ms | EN을 켤 때 +10V5_CHn 상승과 출력 파형(튐 없음)을 오실로스코프로 확인 |
| `T_EF_MASK_MS` | 10 ms | 채널을 켠 뒤 `BUF_EF_N_CHn`이 High로 서는 시간, 채널을 끈 상태에서 그 핀 전압(참고용)을 측정 |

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
