/* PC(USART1, J18) <-> 100BASE-T1(ETH) 중계기. 두 보드에 같은 펌웨어를 쓴다.
 *
 * 시리얼 프레임 (리틀 엔디언)
 *   A5 5A | type(1) | seq(2) | len(2) | payload(0..1024) | crc16(2)
 *   CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF), 범위: type ~ payload
 *
 * type 0x01..0x0F : 상대 보드로 중계 (0x01 텍스트, 0x02 ACK, 0x03 시험 데이터)
 * type 0x10       : 상태 요청  -> 보드가 0x11로 응답
 * type 0x12       : 보드가 보내는 NAK (payload[0] = 1 링크 끊김, 2 송신 실패)
 *
 * 이더넷 프레임: 브로드캐스트, EtherType 0x88B5(실험용), 본문 = type ~ crc16
 */
#ifndef BRIDGE_H
#define BRIDGE_H
#include "main.h"

enum { BRIDGE_OK = 0, BRIDGE_ERR_PHY = 1, BRIDGE_ERR_ETH_INIT = 2, BRIDGE_ERR_OTHER = 3 };

void Bridge_Init(UART_HandleTypeDef *huart);        /* MX_USART1_UART_Init() 다음 */
void Bridge_EthPreInit(ETH_HandleTypeDef *heth);    /* MX_ETH_Init() 안, HAL_ETH_Init() 직전 */
void Bridge_Start(ETH_HandleTypeDef *heth);         /* MX_ETH_Init() 다음 */
void Bridge_Task(void);                             /* while(1)에서 반복 호출 */
uint8_t  Bridge_Link(void);                         /* 1 = T1 링크 연결 */
uint8_t  Bridge_Error(void);                        /* BRIDGE_OK 또는 오류 번호 */
uint32_t Bridge_EthCount(void);                     /* 이더넷 송수신 프레임 수 */
void Bridge_Fatal(uint8_t err);                     /* Error_Handler()에서 호출, 반환하지 않음 */
#endif
