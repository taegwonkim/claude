/*
 * tests/test_cp.c - Control Pilot state detection (Core/Src/cp_logic.c)
 *
 * A circuit model produces the ADC codes the STM32 would read:
 *
 *   generator (+-12 V) -- R1 -- CP --+-- EV: diode D1 -> R2 (|| R3 when S2 closed)
 *                                    +-- measurement divider (docs/CP_인터페이스_회로.md 4-2):
 *                                        R31 200k to CP, R32 44.2k to 3.3 V, R33 56.2k to GND
 *
 * The codes go through the same functions as on the target (cp_adc_to_mv with
 * the app_conf.h constants 1650 mV / 110 mV per V, cp_acc_add, cp_acc_finish).
 * Every state is checked at all tolerance corners:
 *   generator  +-0.6 V      (IEC 61851-1: 12 V +-0.6 V)
 *   R1         1000 +-3 %
 *   R2, R3     +-3 %
 *   D1 Vf      0.55 .. 0.85 V
 *   R31..R33   +-1 % (all 8 combinations)
 *   ADC        +-4 LSB offset, +-2 LSB noise
 *   PWM edges  3 us and 10 us (IEC 61851-1 limit for the rise time)
 * and the high level has to stay at least CP_MARGIN_MV away from the bin edges.
 */
#include <math.h>
#include <string.h>
#include "test_common.h"
#include "cp.h"

/* app_conf.h defaults (kept in sync by hand: app_conf.h needs the HAL) */
#define ZERO_MV    1650
#define MV_PER_V   110

/* samples per 1 ms PWM period: ADC1 continuous at 8.5 + 12.5 cycles is well
 * above 1 MS/s on the target; 1000 is a conservative model */
#define SPP        1000
#define WINDOW     (2 * SPP)     /* cp_measure() looks at 2 periods */
#define CP_MARGIN_MV 400

typedef struct {
    double vg_hi, vg_lo;         /* generator output levels        */
    double r1;
    double r31, r32, r33;        /* measurement divider            */
    int    adc_offset_lsb;
} hw_t;

typedef enum { EV_NONE, EV_B, EV_C, EV_D, EV_NO_DIODE_B, EV_SHORT } ev_t;

typedef struct {
    ev_t   ev;
    double r2, r3, r3d, vf;
} ev_hw_t;

static unsigned s_rng = 12345u;
static int noise_lsb(void)
{
    s_rng = s_rng * 1103515245u + 12345u;
    return (int)((s_rng >> 16) % 5u) - 2;          /* -2 .. +2 */
}

/* CP node voltage for a generator level vg */
static double cp_node(const hw_t *h, const ev_hw_t *e, double vg)
{
    double rin = h->r31 + (h->r32 * h->r33) / (h->r32 + h->r33);
    double vth = 3.3 * h->r33 / (h->r32 + h->r33);
    double g = 1.0 / h->r1 + 1.0 / rin;
    double i = vg / h->r1 + vth / rin;
    double rl = 0.0, vf = e->vf;

    switch (e->ev) {
    case EV_NONE:  return i / g;
    case EV_SHORT: return 0.0;
    case EV_B:     rl = e->r2; break;
    case EV_C:     rl = e->r2 * e->r3 / (e->r2 + e->r3); break;
    case EV_D:     rl = e->r2 * e->r3d / (e->r2 + e->r3d); break;
    case EV_NO_DIODE_B: rl = e->r2; vf = 0.0; break;
    }
    {
        double v = (i + vf / rl) / (g + 1.0 / rl);
        if (e->ev == EV_NO_DIODE_B || v > vf)      /* diode conducts */
            return v;
        return i / g;                              /* diode blocks   */
    }
}

static uint32_t adc_code(const hw_t *h, double vcp)
{
    double g31 = 1.0 / h->r31, g32 = 1.0 / h->r32, g33 = 1.0 / h->r33;
    double vadc = (vcp * g31 + 3.3 * g32) / (g31 + g32 + g33);
    long code = lround(vadc / 3.3 * 4095.0) + h->adc_offset_lsb + noise_lsb();
    if (code < 0) code = 0;
    if (code > 4095) code = 4095;
    return (uint32_t)code;
}

/* duty in permille (1000 = +V DC, 0 = -V DC), edge time in us, phase in us */
static void measure(const hw_t *h, const ev_hw_t *e, unsigned duty, unsigned edge,
                    unsigned phase, cp_meas_t *m)
{
    double v_hi = cp_node(h, e, h->vg_hi), v_lo = cp_node(h, e, h->vg_lo);
    unsigned t_hi = duty * SPP / 1000u;
    cp_acc_t acc;

    cp_acc_reset(&acc);
    for (unsigned k = 0; k < WINDOW; k++) {
        unsigned t = (k + phase) % SPP;
        double v;
        if (duty >= 1000)      v = v_hi;
        else if (duty == 0)    v = v_lo;
        else if (t < edge)     v = v_lo + (v_hi - v_lo) * (t + 0.5) / edge;          /* rise */
        else if (t < t_hi)     v = v_hi;
        else if (t < t_hi + edge) v = v_hi + (v_lo - v_hi) * (t - t_hi + 0.5) / edge; /* fall */
        else                   v = v_lo;
        cp_acc_add(&acc, cp_adc_to_mv(adc_code(h, v), ZERO_MV, MV_PER_V));
    }
    cp_acc_finish(&acc, m);
}

static hw_t nominal_hw(void)
{
    hw_t h = { 12.0, -12.0, 1000.0, 200e3, 44.2e3, 56.2e3, 0 };
    return h;
}

static ev_hw_t nominal_ev(ev_t ev)
{
    ev_hw_t e = { ev, 2740.0, 1300.0, 270.0, 0.7 };
    return e;
}

/* ---- 1. pure classification boundaries ------------------------------------- */
static cp_state_t cls(int32_t high_mv, int32_t low_mv, uint16_t duty)
{
    cp_meas_t m;
    memset(&m, 0, sizeof m);
    m.samples = 2000;
    m.high_mv = high_mv;
    m.low_mv = low_mv;
    m.duty_permille = duty;
    m.pwm = duty > CP_PWM_MIN_PERMILLE && duty < CP_PWM_MAX_PERMILLE;
    m.diode_ok = m.pwm && low_mv <= CP_F_MAX_MV;
    return cp_classify(&m);
}

static void test_boundaries(void)
{
    /* DC levels */
    CHECK_EQ(cls(12000, 12000, 1000), CP_STATE_A);
    CHECK_EQ(cls(13500, 13500, 1000), CP_STATE_A);
    CHECK_EQ(cls(13501, 13501, 1000), CP_STATE_INVALID);
    CHECK_EQ(cls(10500, 10500, 1000), CP_STATE_A);
    CHECK_EQ(cls(10499, 10499, 1000), CP_STATE_B);
    CHECK_EQ(cls(7500, 7500, 1000), CP_STATE_B);
    CHECK_EQ(cls(7499, 7499, 1000), CP_STATE_C);
    CHECK_EQ(cls(4500, 4500, 1000), CP_STATE_C);
    CHECK_EQ(cls(4499, 4499, 1000), CP_STATE_D);
    CHECK_EQ(cls(1500, 1500, 1000), CP_STATE_D);
    CHECK_EQ(cls(1499, 1499, 1000), CP_STATE_E);
    CHECK_EQ(cls(0, 0, 1000), CP_STATE_E);
    CHECK_EQ(cls(-1500, -1500, 1000), CP_STATE_E);
    CHECK_EQ(cls(-1501, -1501, 1000), CP_STATE_INVALID);
    CHECK_EQ(cls(0, -12000, 0), CP_STATE_F);
    CHECK_EQ(cls(0, -10000, 0), CP_STATE_F);
    CHECK_EQ(cls(0, -9999, 0), CP_STATE_INVALID);
    /* PWM: diode check on the low level */
    CHECK_EQ(cls(9000, -12000, 50), CP_STATE_B);
    CHECK_EQ(cls(6000, -12000, 50), CP_STATE_C);
    CHECK_EQ(cls(9000, -9000, 50), CP_STATE_INVALID);
    /* no samples (ADC not running) */
    {
        cp_meas_t m;
        memset(&m, 0, sizeof m);
        CHECK_EQ(cp_classify(&m), CP_STATE_INVALID);
    }
    CHECK(!strcmp(cp_state_name(CP_STATE_C), "C"));
    CHECK(!strcmp(cp_state_name(CP_STATE_INVALID), "?"));
}

/* ---- 2. conversion: the table of docs/CP_인터페이스_회로.md 4-3 ----------------- */
static void test_conversion(void)
{
    /* ADC codes of the doc table -> CP voltage within 0.1 V */
    static const struct { uint32_t code; int32_t cp_mv; } t[] = {
        { 3679, 12000 }, { 3269, 9000 }, { 2860, 6000 }, { 2040, 0 }, { 401, -12000 },
    };
    for (unsigned i = 0; i < sizeof t / sizeof t[0]; i++) {
        int32_t mv = cp_adc_to_mv(t[i].code, ZERO_MV, MV_PER_V);
        if (labs((long)(mv - t[i].cp_mv)) > 100) {
            printf("  FAIL conversion code %u -> %ld mV (want %ld)\n",
                   (unsigned)t[i].code, (long)mv, (long)t[i].cp_mv);
            g_failures++;
        }
    }
    /* model and doc table agree (nominal parts, no offset, no noise for this check) */
    {
        hw_t h = nominal_hw();
        double g31 = 1.0 / h.r31, g32 = 1.0 / h.r32, g33 = 1.0 / h.r33;
        double vadc = (12.0 * g31 + 3.3 * g32) / (g31 + g32 + g33);
        CHECK(fabs(vadc - 2.965) < 0.002);
    }
}

/* ---- 3. full chain at every tolerance corner -------------------------------- */
typedef struct {
    const char *name;
    ev_t        ev;
    unsigned    duty;        /* generator duty, permille */
    int         gen_dc_low;  /* 1: generator -12 V DC (state F) */
    cp_state_t  want;
} case_t;

static void test_corners(void)
{
    static const case_t cases[] = {
        { "A  +12 V DC, no EV",          EV_NONE, 1000, 0, CP_STATE_A },
        { "B1 +12 V DC, EV R2",          EV_B,    1000, 0, CP_STATE_B },
        { "B2 5 % PWM, EV R2",           EV_B,      50, 0, CP_STATE_B },
        { "C2 5 % PWM, EV R2||R3",       EV_C,      50, 0, CP_STATE_C },
        { "C2 50 % PWM, EV R2||R3",      EV_C,     500, 0, CP_STATE_C },
        { "D2 5 % PWM, EV R2||270",      EV_D,      50, 0, CP_STATE_D },
        { "E  CP shorted to PE",         EV_SHORT, 1000, 0, CP_STATE_E },
        { "F  -12 V DC",                 EV_NONE,    0, 1, CP_STATE_F },
        { "F  -12 V DC, EV plugged",     EV_B,       0, 1, CP_STATE_F },
        { "B  5 % PWM, diode missing",   EV_NO_DIODE_B, 50, 0, CP_STATE_INVALID },
    };
    static const double gen_tol[] = { -0.6, 0.6 };
    static const double r_tol3[] = { 0.97, 1.03 };
    static const double vf[] = { 0.55, 0.85 };
    static const int adc_off[] = { -4, 4 };
    static const unsigned edges[] = { 3, 10 };
    unsigned runs = 0, fails = 0;

    for (unsigned c = 0; c < sizeof cases / sizeof cases[0]; c++) {
        const case_t *k = &cases[c];
        int32_t hi_min = INT32_MAX, hi_max = INT32_MIN;
        for (unsigned a = 0; a < 2; a++)
        for (unsigned b = 0; b < 2; b++)
        for (unsigned r1 = 0; r1 < 2; r1++)
        for (unsigned r2 = 0; r2 < 2; r2++)
        for (unsigned r3 = 0; r3 < 2; r3++)
        for (unsigned d = 0; d < 2; d++)
        for (unsigned div = 0; div < 8; div++)
        for (unsigned o = 0; o < 2; o++)
        for (unsigned ed = 0; ed < 2; ed++) {
            hw_t h = nominal_hw();
            ev_hw_t e = nominal_ev(k->ev);
            cp_meas_t m;

            h.vg_hi = 12.0 + gen_tol[a];
            h.vg_lo = -12.0 - gen_tol[b];
            if (k->gen_dc_low)
                h.vg_hi = h.vg_lo;            /* unused, duty 0 */
            h.r1 *= r_tol3[r1];
            h.r31 *= (div & 1) ? 1.01 : 0.99;
            h.r32 *= (div & 2) ? 1.01 : 0.99;
            h.r33 *= (div & 4) ? 1.01 : 0.99;
            h.adc_offset_lsb = adc_off[o];
            e.r2 *= r_tol3[r2];
            e.r3 *= r_tol3[r3];
            e.r3d *= r_tol3[r3];
            e.vf = vf[d];

            measure(&h, &e, k->duty, edges[ed], (runs * 37u) % SPP, &m);
            runs++;
            if (m.high_mv < hi_min) hi_min = m.high_mv;
            if (m.high_mv > hi_max) hi_max = m.high_mv;

            if (m.state != k->want) {
                if (fails < 10)
                    printf("  FAIL %s: got %s (high %ld mV, low %ld mV, duty %u)\n",
                           k->name, cp_state_name(m.state), (long)m.high_mv,
                           (long)m.low_mv, m.duty_permille);
                fails++;
            }
            if (k->duty > 0 && k->duty < 1000) {
                /* duty within +-0.5 % absolute */
                if (!m.pwm || abs((int)m.duty_permille - (int)k->duty) > 5) {
                    if (fails < 10)
                        printf("  FAIL %s: duty %u permille\n", k->name, m.duty_permille);
                    fails++;
                }
                if (k->ev != EV_NO_DIODE_B && !m.diode_ok) {
                    if (fails < 10)
                        printf("  FAIL %s: diode not seen (low %ld mV)\n", k->name, (long)m.low_mv);
                    fails++;
                }
            } else if (m.pwm) {
                if (fails < 10)
                    printf("  FAIL %s: DC seen as PWM (duty %u)\n", k->name, m.duty_permille);
                fails++;
            }
        }
        if (k->want != CP_STATE_INVALID && k->want != CP_STATE_F) {
            static const int32_t lo_edge[] = { CP_A_MIN_MV, CP_B_MIN_MV, CP_C_MIN_MV,
                                               CP_D_MIN_MV, CP_E_MIN_MV };
            static const int32_t hi_edge[] = { CP_A_MAX_MV, CP_A_MIN_MV, CP_B_MIN_MV,
                                               CP_C_MIN_MV, CP_D_MIN_MV };
            if (hi_min < lo_edge[k->want] + CP_MARGIN_MV ||
                hi_max > hi_edge[k->want] - CP_MARGIN_MV) {
                printf("  FAIL %s: high %ld..%ld mV is closer than %d mV to %ld / %ld\n",
                       k->name, (long)hi_min, (long)hi_max, CP_MARGIN_MV,
                       (long)lo_edge[k->want], (long)hi_edge[k->want]);
                g_failures++;
            }
        }
        if (g_verbose)
            printf("    %-28s high %6ld .. %6ld mV -> %s\n", k->name,
                   (long)hi_min, (long)hi_max, cp_state_name(k->want));
    }
    g_failures += (int)fails;
    if (g_verbose)
        printf("    %u corner runs\n", runs);
}

void test_cp(void)
{
    printf("CP state detection\n");
    test_boundaries();
    test_conversion();
    test_corners();
}
