/* CAN FD 포트 (FDCAN1 + TCAN337G): Nominal 500 kbit/s, Data 2 Mbit/s */
#ifndef CAN_H
#define CAN_H
#include "main.h"

HAL_StatusTypeDef CAN_Start(FDCAN_HandleTypeDef *hfdcan);   /* MX_FDCAN1_Init() 다음에 한 번 */
void CAN_Task(void);                                        /* while(1)에서 반복 호출 */
/* 11비트 ID, CAN FD + BRS. len은 0~8, 12, 16, 20, 24, 32, 48, 64 중 하나 */
HAL_StatusTypeDef CAN_Send(uint16_t id, const uint8_t *data, uint8_t len);
void CAN_OnReceive(uint32_t id, const uint8_t *data, uint8_t len);   /* 필요하면 main.c에 새로 정의 */
uint8_t CAN_FaultPin(void);                                 /* U3 FAULT 핀의 현재 레벨 */
extern volatile uint32_t can_rx_count, can_tx_count, can_busoff_count;   /* 디버거에서 확인 */
#endif
