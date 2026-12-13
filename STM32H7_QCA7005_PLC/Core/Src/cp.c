/*
 * cp.c - IEC 61851-1 Control Pilot (hardware part)
 *
 * Measurement: ADC1 runs continuously on PA3 (ADC1_INP15); for 2 ms (two
 * 1 kHz periods, timed with the DWT cycle counter) every conversion goes to
 * cp_acc_add() (cp_logic.c), which puts it into the high or low half of the
 * PWM. cp_acc_finish() gives the duty cycle and the state (A..F).
 *
 * Front end scaling: see CP_ADC_ZERO_MV / CP_ADC_MV_PER_V in app_conf.h.
 * Pins: CP_PWM PE9 (TIM1_CH1), CP_ADC PA3, CP_S2 PE11 (board_pins.h).
 */
#include "main.h"
#include "cp.h"

#define CP_WINDOW_MS   2u

void cp_init(void)
{
  if (HAL_ADC_Start(&hadc1) != HAL_OK)        /* continuous conversions */
    Error_Handler();
#if PLC_ROLE == PLC_ROLE_EVSE
  cp_evse_set_duty(1000);                     /* +12 V DC: state A / B1 */
  if (HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1) != HAL_OK)
    Error_Handler();
#else
  cp_ev_set_s2(0);
#endif
}

void cp_measure(cp_meas_t *m)
{
  ADC_TypeDef *adc = hadc1.Instance;
  uint32_t window = (SystemCoreClock / 1000u) * CP_WINDOW_MS;
  uint32_t t0 = DWT->CYCCNT;
  cp_acc_t acc;

  cp_acc_reset(&acc);
  (void)adc->DR;                              /* drop a stale sample */
  while ((DWT->CYCCNT - t0) < window)
  {
    if (!(adc->ISR & ADC_ISR_EOC))
      continue;
    /* reading DR clears EOC */
    cp_acc_add(&acc, cp_adc_to_mv(adc->DR, CP_ADC_ZERO_MV, CP_ADC_MV_PER_V));
  }
  adc->ISR = ADC_ISR_OVR;                     /* clear a possible overrun flag */

  cp_acc_finish(&acc, m);
}

void cp_evse_set_duty(uint16_t permille)
{
#if PLC_ROLE == PLC_ROLE_EVSE
  /* PWM1: CCR > ARR (999) gives a constant high level */
  __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, permille >= 1000 ? 1000u : permille);
#else
  (void)permille;
#endif
}

void cp_ev_set_s2(int closed)
{
  HAL_GPIO_WritePin(CP_S2_PORT, CP_S2_PIN, closed ? GPIO_PIN_SET : GPIO_PIN_RESET);
}
