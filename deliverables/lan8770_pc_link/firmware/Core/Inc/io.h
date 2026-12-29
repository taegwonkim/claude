/* LED 3개, 스위치 3개.
 * LED1 (PE9)  MCU 동작: 1초 주기 점멸 = 정상, 빠른 점멸 = 오류
 * LED2 (PE11) Ethernet: 꺼짐 = 링크 없음, 켜짐 = 링크 연결, 깜박임 = 송수신 중
 * LED3 (PE13) 여분: IO_Led3()로 직접 켜고 끈다
 * SW1~SW3 (PE2, PE3, PE4): 누르면 IO_OnKey()가 한 번 불린다 */
#ifndef IO_H
#define IO_H
#include "main.h"

void    IO_Task(void);               /* 주 루프에서 반복 호출 */
void    IO_Led3(uint8_t on);
uint8_t IO_KeyDown(uint8_t n);       /* n = 1~3, 누르고 있으면 1 */
void    IO_OnKey(uint8_t n);         /* 필요할 때 main.c에 다시 정의해서 쓴다 */
#endif
