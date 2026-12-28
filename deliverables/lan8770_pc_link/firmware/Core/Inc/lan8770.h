/* LAN8770 (EVB-LAN8770-RMII) 최소 드라이버: 스트랩 설정을 그대로 쓴다. */
#ifndef LAN8770_H
#define LAN8770_H
#include "main.h"

#define LAN8770_ADDR_NONE  0xFFu

void              LAN8770_HwReset(void);                      /* MX_ETH_Init() 전에 호출 */
HAL_StatusTypeDef LAN8770_Find(ETH_HandleTypeDef *heth);      /* MDIO 주소 0~31 검색 */
HAL_StatusTypeDef LAN8770_GetLink(ETH_HandleTypeDef *heth, uint8_t *up);
uint8_t           LAN8770_Addr(void);
uint32_t          LAN8770_Id(void);                           /* 정상: 0x0007C15x */
#endif
