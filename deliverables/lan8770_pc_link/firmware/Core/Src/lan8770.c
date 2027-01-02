#include "lan8770.h"

#define PHY_ID1       0x02u
#define PHY_ID2       0x03u
#define T1_MODE_STAT  0x11u   /* bit 0 = link up */

static uint8_t  phy_addr = LAN8770_ADDR_NONE;
static uint32_t phy_id;

void LAN8770_HwReset(void)
{
  HAL_GPIO_WritePin(PHY_NRST_GPIO_Port, PHY_NRST_Pin, GPIO_PIN_RESET);
  HAL_Delay(20);                                /* 전원, 50 MHz 클록 안정 대기 (여유값) */
  HAL_GPIO_WritePin(PHY_NRST_GPIO_Port, PHY_NRST_Pin, GPIO_PIN_SET);
  HAL_Delay(50);                                /* RC 상승 + PHY 기동 (여유값) */
}

HAL_StatusTypeDef LAN8770_Find(ETH_HandleTypeDef *heth)
{
  uint32_t id1, id2;
  phy_addr = LAN8770_ADDR_NONE;
  for (uint8_t a = 0; a < 32u; a++) {
    if (HAL_ETH_ReadPHYRegister(heth, a, PHY_ID1, &id1) != HAL_OK) continue;
    if (HAL_ETH_ReadPHYRegister(heth, a, PHY_ID2, &id2) != HAL_OK) continue;
    if (id1 == 0x0007u && (id2 & 0xFFF0u) == 0xC150u) {
      phy_addr = a;
      phy_id = (id1 << 16) | id2;
      return HAL_OK;
    }
  }
  return HAL_ERROR;
}

HAL_StatusTypeDef LAN8770_GetLink(ETH_HandleTypeDef *heth, uint8_t *up)
{
  uint32_t v;
  *up = 0;
  if (phy_addr == LAN8770_ADDR_NONE) return HAL_ERROR;
  if (HAL_ETH_ReadPHYRegister(heth, phy_addr, T1_MODE_STAT, &v) != HAL_OK) return HAL_ERROR;
  if (v == 0xFFFFu) return HAL_ERROR;           /* MDIO 응답 없음 */
  *up = (uint8_t)(v & 1u);
  return HAL_OK;
}

uint8_t  LAN8770_Addr(void) { return phy_addr; }
uint32_t LAN8770_Id(void)   { return phy_id; }
