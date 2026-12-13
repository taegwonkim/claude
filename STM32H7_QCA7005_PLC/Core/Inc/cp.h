/*
 * cp.h - IEC 61851-1 Control Pilot: measurement (both roles), PWM (EVSE), S2 (EV)
 *
 * The hardware part (ADC, TIM1, S2 GPIO) is in cp.c. The signal processing
 * (ADC -> CP voltage, high/low split, state A..F) is in cp_logic.c, which has
 * no HAL dependency and is unit tested on the PC (tests/test_cp.c).
 */
#ifndef CP_H
#define CP_H

#include <stdint.h>

typedef enum {
  CP_STATE_A = 0,   /* +12 V   not connected            */
  CP_STATE_B,       /* +9 V    connected, not ready      */
  CP_STATE_C,       /* +6 V    charging                  */
  CP_STATE_D,       /* +3 V    charging, ventilation     */
  CP_STATE_E,       /*  0 V    short / EVSE off           */
  CP_STATE_F,       /* -12 V   EVSE not available         */
  CP_STATE_INVALID
} cp_state_t;

typedef struct {
  int32_t    high_mv;        /* mean level while CP is positive          */
  int32_t    low_mv;         /* mean level while CP is negative          */
  uint16_t   duty_permille;  /* share of positive samples, 0..1000       */
  uint16_t   samples;
  uint8_t    pwm;            /* 1 if a PWM (not DC) was seen             */
  uint8_t    diode_ok;       /* PWM seen and low level <= -10 V (EV D1)  */
  cp_state_t state;
} cp_meas_t;

/* ---- classification thresholds (CP volts, in mV) ---------------------------------
 * Nominal levels 12 / 9 / 6 / 3 / 0 / -12 V. The bins meet half way between two
 * nominal levels, so every voltage maps to exactly one state and each state keeps
 * a +-1.5 V window around its nominal level. That window contains the IEC 61851-1
 * detection range (nominal +-1 V) and the generator / R1 / R2 / R3 / diode
 * tolerances (e.g. state B 8.37..9.59 V, state C 5.47..6.53 V).
 * See docs/CP_인터페이스_회로.md, section 4-4. */
#define CP_SPLIT_MV      (-3000)   /* sample > split -> "high" half of the PWM     */
#define CP_A_MAX_MV      13500     /* above: generator out of range -> INVALID     */
#define CP_A_MIN_MV      10500
#define CP_B_MIN_MV       7500
#define CP_C_MIN_MV       4500
#define CP_D_MIN_MV       1500
#define CP_E_MIN_MV     (-1500)    /* E: -1.5 .. +1.5 V                            */
#define CP_F_MAX_MV     (-10000)   /* DC below this -> F; PWM low below -> diode ok */
#define CP_PWM_MIN_PERMILLE  10u   /* 1 % .. 99 %: PWM, else DC                    */
#define CP_PWM_MAX_PERMILLE 990u

/* ---- pure functions (cp_logic.c, no HAL) ----------------------------------------- */
/* High samples are also sorted into 0.5 V bins. The high level is the mean of
 * the bins within +-1.5 V of the fullest bin (the plateau), so samples taken on
 * the PWM edges do not pull it down. At 5 % duty the high time is only 50 us
 * and 3 us edges would otherwise move state B by about -0.5 V. */
#define CP_HIST_STEP_MV  500
#define CP_HIST_N        34        /* -3 V .. +14 V */
#define CP_HIST_SPAN     3         /* +-3 bins = +-1.5 V around the plateau */

typedef struct {
  int64_t  sum_hi, sum_lo;
  uint32_t n_hi, n_lo;
  int64_t  bin_sum[CP_HIST_N];
  uint32_t bin_n[CP_HIST_N];
} cp_acc_t;

/* raw 12-bit ADC code -> CP voltage in mV for a front end
 * V_adc = zero_mv + V_cp * mv_per_v / 1000 (3.3 V reference) */
int32_t     cp_adc_to_mv(uint32_t raw, int32_t zero_mv, int32_t mv_per_v);
void        cp_acc_reset(cp_acc_t *a);
void        cp_acc_add(cp_acc_t *a, int32_t cp_mv);
/* fills high/low/duty/samples/pwm/diode_ok/state from the accumulated samples */
void        cp_acc_finish(const cp_acc_t *a, cp_meas_t *m);
cp_state_t  cp_classify(const cp_meas_t *m);
const char *cp_state_name(cp_state_t s);

/* ---- hardware (cp.c) --------------------------------------------------------------- */
void        cp_init(void);
/* samples the CP for 2 PWM periods (2 ms, blocking) */
void        cp_measure(cp_meas_t *m);

/* EVSE: 0 = -12 V, 1000 = +12 V DC, 50 = 5 % (digital communication) */
void        cp_evse_set_duty(uint16_t permille);
/* EV: close / open S2 (state B <-> C) */
void        cp_ev_set_s2(int closed);

#endif
