/*
 * board_pins.h - NUCLEO-H743ZI2 pin map for the QCA7005 module + CP circuit
 *
 * Included from main.h ("USER CODE BEGIN Private defines"), i.e. after the
 * <LABEL>_Pin / <LABEL>_GPIO_Port macros that CubeMX generates from the
 * User Labels in the .ioc.
 *
 * The SPI / INT / RESET pins are the ones of Config_N144_H743Z.ioc (the
 * user's pin-only CubeMX file) and of STM32H7_QCA7005_PLC.ioc; both put them
 * on the same pins. The two files differ only in label names and in the pins
 * the user file does not have yet (CP, LEDs as labels), so:
 *   - a label of the user file (e.g. SPI1_NSS) is mapped to the project name
 *   - a missing label falls back to the pin of the table below
 * Either .ioc therefore builds with the same application code.
 *
 *   label       pin   Nucleo (Zio)  function
 *   QCA_SCK     PA5   D13           SPI1_SCK  -> module SCK
 *   QCA_MISO    PA6   D12           SPI1_MISO <- module SDO
 *   QCA_MOSI    PB5   D11           SPI1_MOSI -> module SDI
 *   QCA_CS      PD14  D10           GPIO out  -> module CS   (user file: SPI1_NSS)
 *   QCA_INT     PE13  D3            EXTI13    <- module INT  (rising edge)
 *   QCA_RST     PE14  D4            GPIO out  -> module RST  (low = reset)
 *   (UART7)     PE7/PE8 D41/D42     module RX/TX: reserved, not used (SPI host mode)
 *   CP_PWM      PE9   D6            TIM1_CH1  -> CP generator (EVSE only)
 *   CP_ADC      PA3   A0            ADC1_INP15 <- CP divider (both roles)
 *   CP_S2       PE11  D5            GPIO out  -> S2 MOSFET (EV only)
 *   LED_GREEN   PB0   LD1, LED_YELLOW PE1 LD2, LED_RED PB14 LD3
 */
#ifndef BOARD_PINS_H
#define BOARD_PINS_H

/* ---- labels of Config_N144_H743Z.ioc -> project names ------------------------ */
#if !defined(QCA_CS_Pin) && defined(SPI1_NSS_Pin)
#define QCA_CS_Pin        SPI1_NSS_Pin
#define QCA_CS_GPIO_Port  SPI1_NSS_GPIO_Port
#endif

/* ---- fallbacks for labels that are not in the .ioc -------------------------- */
#ifndef QCA_CS_Pin
#define QCA_CS_Pin        GPIO_PIN_14
#define QCA_CS_GPIO_Port  GPIOD
#endif
#ifndef QCA_INT_Pin
#define QCA_INT_Pin       GPIO_PIN_13
#define QCA_INT_GPIO_Port GPIOE
#endif
#ifndef QCA_INT_EXTI_IRQn
#define QCA_INT_EXTI_IRQn EXTI15_10_IRQn
#endif
#ifndef QCA_RST_Pin
#define QCA_RST_Pin       GPIO_PIN_14
#define QCA_RST_GPIO_Port GPIOE
#endif
#ifndef CP_PWM_Pin
#define CP_PWM_Pin        GPIO_PIN_9
#define CP_PWM_GPIO_Port  GPIOE
#endif
#ifndef CP_ADC_Pin
#define CP_ADC_Pin        GPIO_PIN_3
#define CP_ADC_GPIO_Port  GPIOA
#endif
#ifndef CP_S2_Pin
#define CP_S2_Pin         GPIO_PIN_11
#define CP_S2_GPIO_Port   GPIOE
#endif
#ifndef LED_GREEN_Pin
#define LED_GREEN_Pin     GPIO_PIN_0
#define LED_GREEN_GPIO_Port GPIOB
#endif
#ifndef LED_YELLOW_Pin
#define LED_YELLOW_Pin    GPIO_PIN_1
#define LED_YELLOW_GPIO_Port GPIOE
#endif
#ifndef LED_RED_Pin
#define LED_RED_Pin       GPIO_PIN_14
#define LED_RED_GPIO_Port GPIOB
#endif

#endif /* BOARD_PINS_H */
