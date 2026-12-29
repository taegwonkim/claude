#include "io.h"
#include "bridge.h"

#define DEBOUNCE_MS  20u
#define BLINK_MS     40u             /* 송수신 표시로 LED2를 끄는 시간 */

static GPIO_TypeDef *const key_port[3] = { SW1_IN_GPIO_Port, SW2_IN_GPIO_Port, SW3_IN_GPIO_Port };
static const uint16_t      key_pin[3]  = { SW1_IN_Pin, SW2_IN_Pin, SW3_IN_Pin };
static uint8_t  key_state[3];        /* 확정된 상태, 1 = 눌림 */
static uint32_t key_since[3];

__weak void IO_OnKey(uint8_t n) { (void)n; }

void IO_Led3(uint8_t on)
{
  HAL_GPIO_WritePin(LED3_SPARE_GPIO_Port, LED3_SPARE_Pin, on ? GPIO_PIN_SET : GPIO_PIN_RESET);
}

uint8_t IO_KeyDown(uint8_t n)
{
  return (n >= 1u && n <= 3u) ? key_state[n - 1u] : 0u;
}

void IO_Task(void)
{
  static uint32_t t_led1, t_led2, last_cnt;
  static uint8_t  led1, dark;
  uint32_t now = HAL_GetTick();

  /* LED1: 이 함수가 멈추면 점멸도 멈춘다 */
  if (now - t_led1 >= (Bridge_Error() != BRIDGE_OK ? 100u : 500u)) {
    t_led1 = now;
    led1 ^= 1u;
    HAL_GPIO_WritePin(LED1_MCU_GPIO_Port, LED1_MCU_Pin, led1 ? GPIO_PIN_SET : GPIO_PIN_RESET);
  }

  /* LED2: 프레임이 오가면 40 ms 끄고, 이어서 최소 40 ms 켠다 */
  if (now - t_led2 >= BLINK_MS) {
    uint32_t cnt = Bridge_EthCount();
    t_led2 = now;
    dark = (uint8_t)(cnt != last_cnt && !dark);
    if (dark) last_cnt = cnt;
  }
  HAL_GPIO_WritePin(LED2_ETH_GPIO_Port, LED2_ETH_Pin, (Bridge_Link() && !dark) ? GPIO_PIN_SET : GPIO_PIN_RESET);

  /* 스위치: 20 ms 동안 같은 값이면 확정 */
  for (uint8_t i = 0; i < 3u; i++) {
    uint8_t down = (HAL_GPIO_ReadPin(key_port[i], key_pin[i]) == GPIO_PIN_RESET);
    if (down == key_state[i]) key_since[i] = now;
    else if (now - key_since[i] >= DEBOUNCE_MS) {
      key_state[i] = down;
      if (down) IO_OnKey((uint8_t)(i + 1u));
    }
  }
}
