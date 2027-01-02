#include "bridge.h"
#include "io.h"
#include "lan8770.h"
#include <string.h>

/* ---- 프로토콜 ---- */
#define SOF0          0xA5u
#define SOF1          0x5Au
#define HDR_LEN       5u                    /* type, seq, len */
#define MAX_PAYLOAD   1024u
#define MAX_BODY      (HDR_LEN + MAX_PAYLOAD + 2u)
#define T_FORWARD_MAX 0x0Fu
#define T_STATUS_REQ  0x10u
#define T_STATUS      0x11u
#define T_NAK         0x12u
#define NAK_LINK      1u
#define NAK_TX        2u

#define ETH_TYPE      0x88B5u               /* IEEE 802 Local Experimental EtherType */
#define ETH_HDR       14u

/* ---- Ethernet DMA 메모리: D2 SRAM3 (MPU에서 캐시 금지로 설정한 32 KB) ----
 * 주소를 직접 지정하므로 링커 스크립트를 고칠 필요가 없다. RAM_D2 끝부분(0x30040000~)을
 * 다른 용도로 쓰지 말 것. */
#ifndef ETH_RAM_BASE
#define ETH_RAM_BASE  0x30040000u
#endif
#define RX_DESC       ((ETH_DMADescTypeDef *)(ETH_RAM_BASE))
#define TX_DESC       ((ETH_DMADescTypeDef *)(ETH_RAM_BASE + 0x100u))
#define BUF_SIZE      1536u                 /* CubeMX의 Rx Buffers Length와 같아야 한다 */
#define RX_BUFS       8u
#define TX_BUF        ((uint8_t *)(ETH_RAM_BASE + 0x200u))
#define RX_BUF(i)     (TX_BUF + BUF_SIZE * (1u + (i)))

/* ---- 상태 ---- */
typedef struct __attribute__((packed)) {
  uint8_t  version, link, phy_addr, err;
  uint32_t phy_id, uptime_ms;
  uint32_t uart_rx, uart_err;               /* PC에서 받은 정상 / 오류 프레임 */
  uint32_t eth_tx, eth_rx, eth_err;         /* T1 송신 / 수신 / 오류 */
  uint32_t drop;                            /* 링크 끊김, 버퍼 부족으로 버린 프레임 */
  uint32_t mac_crc_err;                     /* MAC이 센 CRC 오류 */
} status_t;

static status_t st = { .version = 1, .phy_addr = LAN8770_ADDR_NONE };
static UART_HandleTypeDef *uart;
static ETH_HandleTypeDef  *eth;

/* 시리얼 수신: 1바이트 인터럽트 -> 링 버퍼 */
#define RXQ 4096u
static uint8_t  rxq[RXQ], rx_byte;
static volatile uint32_t rx_head;
static uint32_t rx_tail;
/* 시리얼 송신: 링 버퍼 -> 인터럽트 */
#define TXQ 8192u
static uint8_t  txq[TXQ];
static volatile uint32_t tx_head, tx_tail, tx_len;

static uint8_t  mac[6];
static uint8_t  rx_used[RX_BUFS];
static uint16_t rx_len[RX_BUFS];

static uint16_t crc16(const uint8_t *p, uint32_t n)
{
  uint16_t c = 0xFFFFu;
  while (n--) {
    c ^= (uint16_t)((uint16_t)*p++ << 8);
    for (uint32_t i = 0; i < 8u; i++) c = (uint16_t)(((uint32_t)c << 1) ^ ((c & 0x8000u) ? 0x1021u : 0u));
  }
  return c;
}

/* ================= 시리얼 ================= */
static void uart_kick(void)                 /* 인터럽트 금지 상태 또는 ISR에서 호출 */
{
  if (tx_len != 0u || tx_head == tx_tail) return;
  uint32_t t = tx_tail % TXQ, n = tx_head - tx_tail;
  if (n > TXQ - t) n = TXQ - t;
  tx_len = n;
  if (HAL_UART_Transmit_IT(uart, &txq[t], (uint16_t)n) != HAL_OK) tx_len = 0;
}

static void uart_write_frame(uint8_t *body, uint32_t n)   /* body = type ~ crc16 */
{
  if (TXQ - (tx_head - tx_tail) < n + 2u) { st.drop++; return; }
  uint32_t h = tx_head;
  txq[h++ % TXQ] = SOF0;
  txq[h++ % TXQ] = SOF1;
  for (uint32_t i = 0; i < n; i++) txq[h++ % TXQ] = body[i];
  __disable_irq();
  tx_head = h;
  uart_kick();
  __enable_irq();
}

static uint32_t make_body(uint8_t *b, uint8_t type, uint16_t seq, const void *pl, uint16_t n)
{
  b[0] = type;
  b[1] = (uint8_t)seq;  b[2] = (uint8_t)(seq >> 8);
  b[3] = (uint8_t)n;    b[4] = (uint8_t)(n >> 8);
  memcpy(&b[HDR_LEN], pl, n);
  uint16_t c = crc16(b, HDR_LEN + n);
  b[HDR_LEN + n] = (uint8_t)c;
  b[HDR_LEN + n + 1u] = (uint8_t)(c >> 8);
  return HDR_LEN + n + 2u;
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h)
{
  if (h != uart) return;
  if (rx_head - rx_tail < RXQ) { rxq[rx_head % RXQ] = rx_byte; rx_head++; }
  HAL_UART_Receive_IT(uart, &rx_byte, 1);
}

void HAL_UART_TxCpltCallback(UART_HandleTypeDef *h)
{
  if (h != uart) return;
  tx_tail += tx_len;
  tx_len = 0;
  uart_kick();
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *h)   /* 노이즈, 오버런: 수신 재개 */
{
  if (h == uart) HAL_UART_Receive_IT(uart, &rx_byte, 1);
}

/* ================= 이더넷 ================= */
void HAL_ETH_RxAllocateCallback(uint8_t **buff)
{
  *buff = NULL;
  for (uint32_t i = 0; i < RX_BUFS; i++)
    if (!rx_used[i]) { rx_used[i] = 1; *buff = RX_BUF(i); return; }
}

void HAL_ETH_RxLinkCallback(void **pStart, void **pEnd, uint8_t *buff, uint16_t Length)
{
  uint32_t i = (uint32_t)(buff - RX_BUF(0)) / BUF_SIZE;
  if (*pStart == NULL) { *pStart = buff; rx_len[i] = Length; }
  else rx_used[i] = 0;                      /* 1536바이트를 넘는 프레임: 이 시험에서는 버림 */
  *pEnd = buff;
}

static HAL_StatusTypeDef eth_send(const uint8_t *body, uint32_t n)
{
  ETH_BufferTypeDef b = {0};
  ETH_TxPacketConfigTypeDef c = {0};
  uint8_t *f = TX_BUF;

  memset(f, 0xFF, 6);
  memcpy(f + 6, mac, 6);
  f[12] = (uint8_t)(ETH_TYPE >> 8);
  f[13] = (uint8_t)ETH_TYPE;
  memcpy(f + ETH_HDR, body, n);

  b.buffer = f;
  b.len = ETH_HDR + n;                      /* 60바이트 미만은 MAC이 채운다 */
  c.Attributes = ETH_TX_PACKETS_FEATURES_CRCPAD;
  c.CRCPadCtrl = ETH_CRC_PAD_INSERT;
  c.ChecksumCtrl = ETH_CHECKSUM_DISABLE;
  c.Length = b.len;
  c.TxBuffer = &b;
  return HAL_ETH_Transmit(eth, &c, 20);
}

static void eth_poll(void)
{
  void *p;
  static uint8_t body[MAX_BODY];

  while (HAL_ETH_ReadData(eth, &p) == HAL_OK) {
    uint8_t *f = p;
    uint32_t i = (uint32_t)(f - RX_BUF(0)) / BUF_SIZE, n = rx_len[i];
    if (n >= ETH_HDR + HDR_LEN + 2u && f[12] == (uint8_t)(ETH_TYPE >> 8) && f[13] == (uint8_t)ETH_TYPE) {
      uint8_t *b = f + ETH_HDR;
      uint32_t len = HDR_LEN + (b[3] | ((uint32_t)b[4] << 8)) + 2u;
      if (len <= MAX_BODY && ETH_HDR + len <= n && b[0] <= T_FORWARD_MAX) {
        memcpy(body, b, len);
        if (crc16(body, len - 2u) == (body[len - 2u] | (body[len - 1u] << 8))) {
          st.eth_rx++;
          uart_write_frame(body, len);
        } else st.eth_err++;
      } else st.eth_err++;
    }
    rx_used[i] = 0;
  }
}

/* ================= PC에서 온 프레임 처리 ================= */
static void send_status(uint16_t seq)
{
  static uint8_t b[HDR_LEN + sizeof(status_t) + 2u];
  st.uptime_ms = HAL_GetTick();
  if (eth != NULL && st.err != BRIDGE_ERR_ETH_INIT) st.mac_crc_err = eth->Instance->MMCRCRCEPR;
  uart_write_frame(b, make_body(b, T_STATUS, seq, &st, sizeof st));
}

static void send_nak(uint16_t seq, uint8_t why)
{
  uint8_t b[HDR_LEN + 1u + 2u];
  uart_write_frame(b, make_body(b, T_NAK, seq, &why, 1));
}

static void on_frame(uint8_t *b, uint32_t n)
{
  uint16_t seq = (uint16_t)(b[1] | (b[2] << 8));
  st.uart_rx++;
  if (b[0] == T_STATUS_REQ) { send_status(seq); return; }
  if (b[0] == 0u || b[0] > T_FORWARD_MAX) return;
  if (!st.link)                        { st.drop++;    send_nak(seq, NAK_LINK); return; }
  if (eth_send(b, n) != HAL_OK)        { st.eth_err++; send_nak(seq, NAK_TX);   return; }
  st.eth_tx++;
}

static void uart_poll(void)
{
  static uint8_t  b[MAX_BODY];
  static uint32_t pos, need, state, last;

  if (uart->RxState == HAL_UART_STATE_READY) HAL_UART_Receive_IT(uart, &rx_byte, 1);
  if (state != 0u && HAL_GetTick() - last > 100u) { state = 0; st.uart_err++; }  /* 중간에 끊김 */

  while (rx_tail != rx_head) {
    uint8_t c = rxq[rx_tail % RXQ];
    rx_tail++;
    last = HAL_GetTick();
    switch (state) {
    case 0: if (c == SOF0) state = 1; break;
    case 1:
      if (c == SOF1) { state = 2; pos = 0; need = HDR_LEN; }
      else if (c != SOF0) state = 0;
      break;
    default:
      b[pos++] = c;
      if (pos == HDR_LEN) {
        need = HDR_LEN + (b[3] | ((uint32_t)b[4] << 8)) + 2u;
        if (need > MAX_BODY) { state = 0; st.uart_err++; break; }
      }
      if (pos == need) {
        state = 0;
        if (crc16(b, need - 2u) == (b[need - 2u] | (b[need - 1u] << 8))) on_frame(b, need);
        else st.uart_err++;
      }
      break;
    }
  }
}

/* ================= 외부 함수 ================= */
void Bridge_Init(UART_HandleTypeDef *huart)
{
  uart = huart;
  HAL_UARTEx_EnableFifoMode(uart);
  HAL_UART_Receive_IT(uart, &rx_byte, 1);
}

void Bridge_EthPreInit(ETH_HandleTypeDef *heth)
{
  uint32_t u = HAL_GetUIDw0() ^ (HAL_GetUIDw1() << 8) ^ HAL_GetUIDw2();
  __HAL_RCC_D2SRAM3_CLK_ENABLE();
  mac[0] = 0x02; mac[1] = 0x00;             /* 로컬 관리 주소 + 칩 고유번호 */
  memcpy(&mac[2], &u, 4);
  heth->Init.MACAddr = mac;
  heth->Init.RxDesc = RX_DESC;
  heth->Init.TxDesc = TX_DESC;
  heth->Init.RxBuffLen = BUF_SIZE;
}

void Bridge_Start(ETH_HandleTypeDef *heth)
{
  ETH_MACConfigTypeDef m = {0};
  eth = heth;
  HAL_ETH_GetMACConfig(eth, &m);
  m.Speed = ETH_SPEED_100M;                 /* 100BASE-T1은 항상 100 Mbps 전이중 */
  m.DuplexMode = ETH_FULLDUPLEX_MODE;
  HAL_ETH_SetMACConfig(eth, &m);
  CLEAR_BIT(eth->Instance->MACPFR, ETH_MACPFR_DBF);   /* 브로드캐스트 수신 허용 */
  if (HAL_ETH_Start(eth) != HAL_OK) Bridge_Fatal(BRIDGE_ERR_OTHER);
}

void Bridge_Task(void)
{
  static uint32_t t_link, t_find;
  uint32_t now = HAL_GetTick();

  if (LAN8770_Addr() == LAN8770_ADDR_NONE) {          /* PHY를 못 찾으면 1초마다 재검색 */
    if (t_find == 0u || now - t_find >= 1000u) {
      t_find = now | 1u;
      st.err = (LAN8770_Find(eth) == HAL_OK) ? BRIDGE_OK : BRIDGE_ERR_PHY;
      st.phy_addr = LAN8770_Addr();
      st.phy_id = LAN8770_Id();
    }
  } else if (now - t_link >= 50u) {
    t_link = now;
    st.err = (LAN8770_GetLink(eth, &st.link) == HAL_OK) ? BRIDGE_OK : BRIDGE_ERR_PHY;
  }
  eth_poll();
  uart_poll();
}

uint8_t  Bridge_Link(void)     { return st.link; }
uint8_t  Bridge_Error(void)    { return st.err; }
uint32_t Bridge_EthCount(void) { return st.eth_tx + st.eth_rx; }

void Bridge_Fatal(uint8_t err)
{
  if (uart == NULL) { __disable_irq(); while (1) { } }
  st.err = err;
  st.link = 0;
  while (1) {                               /* PC 프로그램에 원인을 계속 알린다 */
    uint32_t t = HAL_GetTick();
    send_status(0);
    while (HAL_GetTick() - t < 500u) IO_Task();
  }
}
