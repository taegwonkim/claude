/*
 * cp_logic.c - Control Pilot signal processing (no HAL, unit tested on the PC)
 *
 * Every ADC sample is converted to a CP voltage and put into the "high" half
 * (sample > CP_SPLIT_MV) or the "low" half of the PWM. The share of high
 * samples is the duty cycle, the mean of the high samples gives the state.
 *
 * The high level is the mean of the plateau (see CP_HIST_* in cp.h), not of
 * all high samples, so the PWM edges do not bias it.
 *
 * CP_SPLIT_MV is -3 V and not 0 V so that state E (0 V DC, noisy) is seen as
 * a DC level with all samples in the high half, instead of a random duty.
 */
#include <string.h>
#include "cp.h"

int32_t cp_adc_to_mv(uint32_t raw, int32_t zero_mv, int32_t mv_per_v)
{
  int32_t adc_mv = (int32_t)((raw * 3300u) / 4095u);
  return (adc_mv - zero_mv) * 1000 / mv_per_v;
}

void cp_acc_reset(cp_acc_t *a)
{
  a->sum_hi = 0;
  a->sum_lo = 0;
  a->n_hi = 0;
  a->n_lo = 0;
  memset(a->bin_sum, 0, sizeof a->bin_sum);
  memset(a->bin_n, 0, sizeof a->bin_n);
}

void cp_acc_add(cp_acc_t *a, int32_t cp_mv)
{
  if (cp_mv > CP_SPLIT_MV)
  {
    int32_t b = (cp_mv - CP_SPLIT_MV) / CP_HIST_STEP_MV;
    if (b >= CP_HIST_N)
      b = CP_HIST_N - 1;
    a->sum_hi += cp_mv;
    a->n_hi++;
    a->bin_sum[b] += cp_mv;
    a->bin_n[b]++;
  }
  else
  {
    a->sum_lo += cp_mv;
    a->n_lo++;
  }
}

cp_state_t cp_classify(const cp_meas_t *m)
{
  int32_t h = m->high_mv;

  if (m->samples == 0)
    return CP_STATE_INVALID;
  if (m->duty_permille == 0)                  /* never above the split: -12 V DC */
    return (m->low_mv <= CP_F_MAX_MV) ? CP_STATE_F : CP_STATE_INVALID;
  if (m->pwm && !m->diode_ok)                 /* EV diode missing / shorted      */
    return CP_STATE_INVALID;
  if (h >  CP_A_MAX_MV) return CP_STATE_INVALID;
  if (h >= CP_A_MIN_MV) return CP_STATE_A;
  if (h >= CP_B_MIN_MV) return CP_STATE_B;
  if (h >= CP_C_MIN_MV) return CP_STATE_C;
  if (h >= CP_D_MIN_MV) return CP_STATE_D;
  if (h >= CP_E_MIN_MV) return CP_STATE_E;
  return CP_STATE_INVALID;                    /* between -3 V and -1.5 V        */
}

/* mean of the bins around the fullest one */
static int32_t plateau_mv(const cp_acc_t *a)
{
  int peak = 0, lo, hi;
  int64_t sum = 0;
  uint32_t n = 0;

  for (int b = 1; b < CP_HIST_N; b++)
    if (a->bin_n[b] > a->bin_n[peak])
      peak = b;
  lo = peak - CP_HIST_SPAN < 0 ? 0 : peak - CP_HIST_SPAN;
  hi = peak + CP_HIST_SPAN >= CP_HIST_N ? CP_HIST_N - 1 : peak + CP_HIST_SPAN;
  for (int b = lo; b <= hi; b++)
  {
    sum += a->bin_sum[b];
    n += a->bin_n[b];
  }
  return n ? (int32_t)(sum / (int64_t)n) : 0;
}

void cp_acc_finish(const cp_acc_t *a, cp_meas_t *m)
{
  uint32_t n = a->n_hi + a->n_lo;

  m->samples = (uint16_t)(n > 0xFFFFu ? 0xFFFFu : n);
  m->high_mv = a->n_hi ? plateau_mv(a) : 0;
  m->low_mv  = a->n_lo ? (int32_t)(a->sum_lo / (int64_t)a->n_lo) : m->high_mv;
  m->duty_permille = n ? (uint16_t)(((uint64_t)a->n_hi * 1000u) / n) : 0;
  m->pwm = (m->duty_permille > CP_PWM_MIN_PERMILLE && m->duty_permille < CP_PWM_MAX_PERMILLE);
  m->diode_ok = (uint8_t)(m->pwm && m->low_mv <= CP_F_MAX_MV);
  m->state = cp_classify(m);
}

const char *cp_state_name(cp_state_t s)
{
  static const char *const n[] = {"A", "B", "C", "D", "E", "F", "?"};
  return (unsigned)s <= CP_STATE_INVALID ? n[s] : "?";
}
