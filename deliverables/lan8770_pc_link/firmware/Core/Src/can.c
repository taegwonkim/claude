#include "can.h"

volatile uint32_t can_rx_count, can_tx_count, can_busoff_count;
static FDCAN_HandleTypeDef *can;
static const uint8_t dlc_len[16] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64};

__weak void CAN_OnReceive(uint32_t id, const uint8_t *data, uint8_t len)
{
  UNUSED(id); UNUSED(data); UNUSED(len);
}

HAL_StatusTypeDef CAN_Start(FDCAN_HandleTypeDef *hfdcan)
{
  can = hfdcan;
  HAL_GPIO_WritePin(CAN_SILENT_GPIO_Port, CAN_SILENT_Pin, GPIO_PIN_RESET);   /* S = Low: 정상 동작 */
  if (HAL_FDCAN_ConfigGlobalFilter(can, FDCAN_ACCEPT_IN_RX_FIFO0, FDCAN_ACCEPT_IN_RX_FIFO0,
                                   FDCAN_REJECT_REMOTE, FDCAN_REJECT_REMOTE) != HAL_OK) return HAL_ERROR;
  /* 데이터 구간의 송신 지연 보상: offset = DataPrescaler x DataTimeSeg1 */
  if (HAL_FDCAN_ConfigTxDelayCompensation(can, can->Init.DataPrescaler * can->Init.DataTimeSeg1, 0) != HAL_OK) return HAL_ERROR;
  if (HAL_FDCAN_EnableTxDelayCompensation(can) != HAL_OK) return HAL_ERROR;
  return HAL_FDCAN_Start(can);
}

HAL_StatusTypeDef CAN_Send(uint16_t id, const uint8_t *data, uint8_t len)
{
  FDCAN_TxHeaderTypeDef h = {0};
  uint32_t code = 0;
  while (code < 16u && dlc_len[code] != len) code++;
  if (can == NULL || code == 16u || id > 0x7FFu) return HAL_ERROR;
  if (HAL_FDCAN_GetTxFifoFreeLevel(can) == 0u) return HAL_BUSY;
  h.Identifier = id;
  h.IdType = FDCAN_STANDARD_ID;
  h.TxFrameType = FDCAN_DATA_FRAME;
  h.DataLength = code * FDCAN_DLC_BYTES_1;
  h.ErrorStateIndicator = FDCAN_ESI_ACTIVE;
  h.BitRateSwitch = FDCAN_BRS_ON;
  h.FDFormat = FDCAN_FD_CAN;
  h.TxEventFifoControl = FDCAN_NO_TX_EVENTS;
  if (HAL_FDCAN_AddMessageToTxFifoQ(can, &h, (uint8_t *)data) != HAL_OK) return HAL_ERROR;
  can_tx_count++;
  return HAL_OK;
}

void CAN_Task(void)
{
  static uint8_t rx[64];
  FDCAN_RxHeaderTypeDef h;
  FDCAN_ProtocolStatusTypeDef ps;
  if (can == NULL) return;

  while (HAL_FDCAN_GetRxFifoFillLevel(can, FDCAN_RX_FIFO0) > 0u) {
    if (HAL_FDCAN_GetRxMessage(can, FDCAN_RX_FIFO0, &h, rx) != HAL_OK) break;
    can_rx_count++;
    CAN_OnReceive(h.Identifier, rx, dlc_len[(h.DataLength / FDCAN_DLC_BYTES_1) & 15u]);
  }
  HAL_FDCAN_GetProtocolStatus(can, &ps);
  if (ps.BusOff != 0u && (can->Instance->CCCR & FDCAN_CCCR_INIT) != 0u) {   /* Bus-Off 복구 시작 */
    can_busoff_count++;
    CLEAR_BIT(can->Instance->CCCR, FDCAN_CCCR_INIT);
  }
}

uint8_t CAN_FaultPin(void)
{
  return (uint8_t)HAL_GPIO_ReadPin(CAN_FAULT_GPIO_Port, CAN_FAULT_Pin);
}
