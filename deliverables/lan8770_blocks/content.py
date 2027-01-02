"""설계 문서의 글: 블록별 동작 설명, CubeMX 설정, 펌웨어, 시험 순서. 핀 표는 .ioc와 KiCad 넷리스트에서 만든다."""
import csv, html, pathlib, re
from draw import NET, K, N
here=pathlib.Path(__file__).resolve().parent; FW=here.parent/'lan8770_pc_link/firmware'
def tbl(head,rows,c=''): return f'<div class="scroll"><table class="{c}"><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+f'<th scope="row">{r[0]}</th>'+''.join(f'<td>{x}</td>' for x in r[1:])+'</tr>' for r in rows)+'</tbody></table></div>'
ul=lambda *x:'<ul>'+''.join(f'<li>{i}</li>' for i in x)+'</ul>'
ol=lambda *x:'<ol>'+''.join(f'<li>{i}</li>' for i in x)+'</ol>'

# ================= 블록별 동작 설명 =================
EXPL={
'power-in':'외부 5 V는 F1(과전류), Q1(역극성), D12(순간 과전압)를 차례로 지나 EXT_5V가 됩니다. Q1은 P채널 MOSFET이라 정상 극성에서는 거의 전압 손실 없이 켜지고, 반대로 꽂으면 꺼집니다. USB 쪽은 R33, R34가 충전기에 “5 V를 받는 장치”라고 알려야 전원이 나옵니다. U6은 R31과 R32로 나눈 전압(PR1)이 1 V보다 높으면 외부 전원을, 낮으면 USB를 +5V로 연결합니다.',
'ldo':'U4는 입력과 출력의 차이를 열로 버리는 선형 레귤레이터입니다. MCU, LAN8770 모듈, CAN, RS-485, Y1이 모두 이 3.3 V를 함께 씁니다. 전환 순간의 전압 저하는 C41이 줄입니다.',
'mcu-power':'VDD 핀마다 100 nF를 두어 순간 전류를 가까운 곳에서 공급하고, C31과 C32가 전체 전원을 받칩니다. 코어 전압은 칩 안의 레귤레이터가 만들어 VCAP으로 내보내므로 C33, C34가 꼭 필요합니다. CubeMX의 전원 공급 설정이 LDO인 것도 이 회로와 맞춘 값입니다.',
'mcu-system':'X1의 25 MHz가 모든 내부 클록의 기준입니다. NRST에는 내부 풀업이 있어 C40과 SW4만으로 리셋이 됩니다. BOOT0는 R18이 Low로 잡아 항상 플래시에서 시작합니다. SWD 신호는 직렬 저항으로 반사를 줄이고 D17로 정전기를 막습니다.',
'rmii':'RMII는 송신 데이터 2선과 TX_EN, 수신 데이터 2선과 CRS_DV, 그리고 공통 50 MHz 클록으로 100 Mbps를 전달합니다. MCU는 MDC와 MDIO로 LAN8770의 레지스터를 읽어 링크를 확인합니다. PD14가 리셋을 풀 때 LAN8770이 RXD0, RXD1, CRS_DV의 전압을 읽어 주소와 동작 모드를 정하므로, 이 세 핀은 MCU 쪽에서도 풀업과 풀다운을 끕니다.',
'clock':'RMII에서는 MCU와 PHY가 같은 50 MHz에 맞춰 움직여야 합니다. Y1 출력 하나를 R4와 R5로 나누어 MCU의 PA1과 모듈의 CLK에 보냅니다. MCU의 이더넷 블록은 이 클록이 있어야 초기화가 끝나므로, 클록이 없으면 HAL_ETH_Init()에서 멈춥니다.',
'tc10':'TC10은 케이블로 상대를 재우고 깨우는 기능입니다. ENABLE과 WAKE_IN은 MCU가 내보내고, INH는 PHY가 전원 제어용으로 내보냅니다. 이 신호들은 PHY의 VBAT 전원 영역에 속합니다.',
'can':'MCU의 CAN_TX가 Low면 U3가 CANH와 CANL 사이에 전압 차를 만들고, High면 버스를 놓습니다. R38과 R39는 신호가 나가는 쪽에서 반사를 줄이고, R41은 리셋 중에도 TXD를 High로 유지해 버스를 막지 않게 합니다. 종단은 60.4 Ω 두 개로 나누고 가운데를 C8로 GND에 연결해, 두 선에 함께 실린 잡음을 흘려보냅니다.',
'uart':'보드에는 USB 시리얼 칩이 없으므로 PC와는 이 헤더로 연결합니다. 3.3 V 신호용 USB-UART 케이블을 꽂으면 PC에 COM 포트로 나타납니다. R26과 R27은 한쪽 전원만 켜졌을 때 흐르는 전류를 줄이고, R28은 선이 빠졌을 때 잘못된 데이터가 들어오지 않게 합니다.',
'led':'핀이 High가 되면 1 kΩ을 지나 LED로 전류가 흐릅니다. 세 LED 모두 펌웨어의 io.c가 제어합니다.',
'switch':'평소에는 10 kΩ이 입력을 High로 유지하고, 누르면 GND로 연결됩니다. 외부 풀업이 있으므로 CubeMX에서는 Pull 없음으로 둡니다.',
'rs485':'U5는 DE가 High일 때 송신하고 Low일 때 수신합니다. RE를 DE와 묶어 송신 중에는 수신이 꺼지므로 자기가 보낸 데이터가 되돌아오지 않습니다. UART4의 DE 기능이 첫 비트 직전에 DE를 올리고 마지막 비트 뒤에 내려, 펌웨어가 핀을 직접 다룰 필요가 없습니다.'}

# ================= .ioc에서 핀 표 =================
ioc={}
for l in (FW/'LAN8770_Link.ioc').read_text().split('\n'):
    if '=' in l: k,v=l.split('=',1); ioc[k.replace('\\ ',' ')]=v
PINNO={}
net=(K/f'{N}.net').read_text()
for p,fn in re.findall(r'\(node \(ref "U1"\) \(pin "(\d+)"\) \(pinfunction "([^"]*)"',net): PINNO[re.match(r'P[A-H]\d+|.*',fn)[0]]=p
WANT={'ETH_REF_CLK':'REF_CLK','ETH_MDIO':'MDIO','ETH_MDC':'MDC','ETH_CRS_DV':'RMII_CRS_DV','ETH_RXD0':'RMII_RXD0','ETH_RXD1':'RMII_RXD1','ETH_TX_EN':'RMII_TX_EN','ETH_TXD0':'RMII_TXD0','ETH_TXD1':'RMII_TXD1','USART1_TX':'UART1_TX','USART1_RX':'UART1_RX','UART4_TX':'RS485_TX','UART4_RX':'RS485_RX','UART4_DE':'RS485_DE','FDCAN1_RX':'CAN_RX','FDCAN1_TX':'CAN_TX','DEBUG_JTMS-SWDIO':'SWDIO','DEBUG_JTCK-SWCLK':'SWCLK','RCC_OSC_IN':'OSC_IN','RCC_OSC_OUT':'OSC_OUT','LED1_MCU':'LED1_MCU','LED2_ETH':'LED2_ETH','LED3_SPARE':'LED3_SPARE','SW1_IN':'SW1_IN','SW2_IN':'SW2_IN','SW3_IN':'SW3_IN','PHY_NRST':'MCU_PHY_nRST','PHY_NINT':'PHY_nINT','CAN_FAULT':'CAN_FAULT','CAN_SILENT':'CAN_SILENT'}
GRP=[('이더넷 (ETH, RMII)','ETH_'),('UART 헤더 (USART1)','USART1_'),('RS-485 (UART4)','UART4_'),('CAN FD (FDCAN1)','FDCAN1_'),('GPIO','GPIO_'),('클록, 디버그','')]
rows=[]; n=0
for i in range(int(ioc['Mcu.PinsNb'])):
    full=ioc[f'Mcu.Pin{i}']
    if full.startswith('VP_'): continue
    p=re.match(r'P[A-H]\d+',full)[0]; sig=ioc[full+'.Signal']; lab=ioc.get(full+'.GPIO_Label',''); key=lab or sig
    assert NET['U1',PINNO[p]]==WANT[key],(p,key,NET['U1',PINNO[p]])
    g=next(j for j,(_,pre) in enumerate(GRP) if sig.startswith(pre))
    how={'GPIO_Output':'출력 Push-Pull, 초기값 Low','GPIO_Input':'입력, Pull 없음'}.get(sig,'')
    if lab=='PHY_NRST': how='출력 <b>Open Drain</b>, 초기값 Low'
    if g==0: how='AF11, Very High, Pull 없음'
    if sig.startswith('USART1'): how='AF7'
    if sig.startswith('UART4'): how='AF8'
    if sig.startswith('FDCAN1'): how='AF9'
    rows.append((g,int(PINNO[p]),[p,PINNO[p],sig,lab or '–',how or '–',WANT[key]])); n+=1
PINT=''.join(f'<h3>{t}</h3>'+tbl(['핀','번호','CubeMX 신호','User Label','설정','회로도 신호'],[r for g,_,r in sorted(rows,key=lambda r:(r[0],r[1])) if g==j],'pin6') for j,(t,_) in enumerate(GRP))
used={NET['U1',r[2][1]] for r in rows}
rest=sorted(v for (r,p),v in NET.items() if r=='U1' and not v.startswith('unconnected') and v not in used and v not in('GND','+3V3','VDDA') and not v.startswith('VCAP'))
assert set(rest)=={'NRST','BOOT0','SWO','MCO2','MCU_PHY_EN','MCU_WAKE_IN','MCU_INH'},rest

def ck(*kv):
    for k,v in kv: assert ioc[k]==str(v),(k,ioc.get(k),v)
ck(('RCC.DIVM1',5),('RCC.DIVN1',160),('RCC.SYSCLKFreq_VALUE',400000000),('RCC.HCLKFreq_Value',200000000),('RCC.DIVM2',5),('RCC.DIVN2',80),('RCC.DIVQ2',5),('RCC.FDCANFreq_Value',80000000),('ETH.RxBuffLen',1536),
   ('FDCAN1.NominalTimeSeg1',127),('FDCAN1.NominalTimeSeg2',32),('FDCAN1.NominalSyncJumpWidth',32),('FDCAN1.DataTimeSeg1',31),('FDCAN1.DataTimeSeg2',8),('FDCAN1.DataSyncJumpWidth',8),('USART1.BaudRate',115200),('UART4.BaudRate',115200))
assert 25/5*80/5==80 and 80e6/(1+127+32)==500e3 and 80e6/(1+31+8)==2e6 and 25/5*160/2==400

key_ex='''/* main.c의 USER CODE BEGIN 4 아래에 넣는 시험용 예 */
void IO_OnKey(uint8_t n)                  /* 스위치를 누를 때 한 번 호출된다 */
{
  static uint8_t d[8], on;
  if (n == 1) { d[0]++; CAN_Send(0x123, d, 8); }                         /* SW1: CAN FD 송신 */
  if (n == 2) HAL_UART_Transmit(&huart4, (uint8_t *)"hello\\r\\n", 7, 100);  /* SW2: RS-485 송신 */
  if (n == 3) { on ^= 1; IO_Led3(on); }                                  /* SW3: LED3 켜고 끄기 */
}

void CAN_OnReceive(uint32_t id, const uint8_t *data, uint8_t len)
{
  if (id == 0x123 && len > 0) IO_Led3(data[0] & 1);
}'''
loop_ex='''/* while (1) 안의 USER CODE BEGIN 3 아래: RS-485로 '1'이 오면 LED3을 켜고 '0'이 오면 끈다 */
uint8_t c;
if (HAL_UART_Receive(&huart4, &c, 1, 0) == HAL_OK && (c == '0' || c == '1')) IO_Led3(c == '1');'''
pre=lambda t:f'<pre>{html.escape(t)}</pre>'
bom=list(csv.reader(open(K/f'{N}_BOM.csv',encoding='utf-8-sig')))[1:]
fit=sum(int(r[2]) for r in bom if r[8]=='실장'); tot=sum(int(r[2]) for r in bom)

# (id, 제목, 본문)
DOC=[
('mx-start','CubeMX: 프로젝트와 핀','<p>제공한 <code>firmware/LAN8770_Link.ioc</code>를 열면 아래 설정이 들어 있습니다. 새 프로젝트를 만들 때는 이 표대로 입력하세요. 표의 핀은 .ioc 파일과 회로도를 대조해 만들었습니다.</p>'
 +ol('STM32CubeMX에서 <b>ACCESS TO MCU SELECTOR</b>를 누르고 <b>STM32H743VIT6</b>(LQFP100)을 고릅니다.','먼저 RCC, SYS, ETH, USART1, UART4, FDCAN1을 켭니다. 아래 「주변장치 설정」의 순서를 따르면 됩니다.','CubeMX가 다른 핀을 잡으면 아래 표의 핀으로 옮깁니다. Ctrl을 누른 채 핀을 끌면 됩니다.','GPIO 핀을 누르고 Input 또는 Output을 고른 뒤 User Label을 표와 똑같이 입력합니다. 펌웨어가 이 이름을 씁니다.','핀을 오른쪽 클릭해 <b>Signal Pinning</b>으로 고정합니다.')+PINT
 +'<h3>CubeMX에서 설정하지 않는 핀</h3>'+tbl(['핀','회로도 신호','이유'],[['PB3 (89)','SWO','디버그 추적 출력. 쓸 때만 SYS의 Debug를 Trace Asynchronous Sw로 바꿈'],['PC9 (66)','MCO2','Y1 대신 MCU가 50 MHz를 만들 때만 사용'],['PD4 – PD6 (85 – 87)','MCU_PHY_EN, MCU_WAKE_IN, MCU_INH','TC10 옵션. R8–R11이 미실장이라 기본 시험에서는 쓰지 않음'],['PD8, PD9, 그 밖의 핀','–','비어 있음']])),
('mx-clock','CubeMX: 클록','<p>RCC에서 HSE를 <b>Crystal/Ceramic Resonator</b>로 고른 뒤 Clock Configuration 화면에서 HSE에 <b>25</b> MHz를 입력합니다. 주파수는 모두 HSE를 기준으로 합니다.</p>'
 +tbl(['항목','설정','결과'],[['PLL 소스','HSE 25 MHz','HSI는 정확도가 낮아 CAN FD에 쓸 수 없음'],['PLL1 (시스템)','M = 5, N = 160, P = 2','25 ÷ 5 × 160 ÷ 2 = <b>400 MHz</b> (SYSCLK, CPU)'],['HPRE','÷ 2','HCLK, AXI = 200 MHz'],['D1PPRE, D2PPRE1, D2PPRE2, D3PPRE','모두 ÷ 2','APB1–APB4 = 100 MHz. USART1과 UART4의 클록'],['PLL2 (CAN)','M = 5, N = 80, Q = 5','25 ÷ 5 × 80 ÷ 5 = <b>80 MHz</b>'],['FDCAN Clock Mux','PLL2Q','80 MHz'],['이더넷 REF_CLK','설정 없음','외부 Y1의 50 MHz가 PA1로 들어옴']])
 +ul('RCC의 Power Parameters는 <b>Supply Source = LDO</b>, <b>Regulator Voltage Scale 1</b>입니다. 이 보드는 VCAP에 커패시터만 있으므로 SMPS나 외부 공급을 고르면 켜지지 않을 수 있습니다.','Flash Latency는 2 WS입니다. CubeMX가 자동으로 정합니다.','Clock 화면에 빨간 표시가 없어야 합니다.','MCU로 50 MHz를 만들 때(R7 실장, Y1 미실장)만 PLL2의 P를 8로 두고 PC9를 RCC_MCO_2, 소스 PLL2P, 분주 1로 설정합니다. M, N, Q는 CAN과 같은 값이라 함께 쓸 수 있습니다.')),
('mx-periph','CubeMX: 주변장치 설정','<p>왼쪽 Categories에서 차례로 설정합니다. 적지 않은 항목은 CubeMX 기본값을 그대로 둡니다.</p>'
 +'<h3>SYS</h3>'+tbl(['항목','값'],[['Debug','Serial Wire'],['Timebase Source','SysTick']])
 +'<h3>CORTEX_M7 (캐시와 MPU)</h3>'+tbl(['항목','값'],[['CPU ICache / DCache','Enabled / Enabled'],['MPU Control Mode','Background Region Privileged accesses only + MPU Disabled during hard fault, NMI and FAULTMASK handlers'],['Region 0','CubeMX 기본값 유지 (Base 0x0, 4 GB, Sub Region 0x87, No access)'],['Region 1 Base Address / Size','<b>0x30040000</b> / <b>32 KB</b>'],['Region 1 TEX / Access','level 1 / ALL ACCESS PERMITTED'],['Region 1 Instruction Access','Disable'],['Region 1 Shareable / Cacheable / Bufferable','Enable / Disable / Disable']])
 +'<p>Region 1은 이더넷 DMA가 쓰는 SRAM3입니다. 캐시를 끄지 않으면 CPU와 DMA가 서로 다른 내용을 보게 되어 송수신이 깨집니다.</p>'
 +'<h3>ETH</h3>'+tbl(['항목','값'],[['Mode','RMII'],['Ethernet MAC Address','기본값. 펌웨어가 칩 고유번호로 바꿈'],['First Rx Descriptor Address','0x30040000'],['First Tx Descriptor Address','0x30040100'],['Rx Buffers Length','<b>1536</b>'],['NVIC','사용 안 함. 펌웨어가 폴링으로 읽음'],['GPIO Settings','9개 핀 모두 Very High, <b>No pull-up and no pull-down</b>']])
 +'<h3>USART1 (J18, PC 연결)</h3>'+tbl(['항목','값'],[['Mode','Asynchronous, Hardware Flow Control 없음'],['Baud Rate / 형식','115200 bps / 8 Bits, Parity None, Stop 1'],['NVIC','USART1 global interrupt <b>Enable</b>, Preemption Priority 5']])
 +'<h3>UART4 (J19, RS-485)</h3>'+tbl(['항목','값'],[['Mode','Asynchronous'],['Hardware Flow Control','<b>RS485</b>'],['Baud Rate / 형식','115200 bps / 8 Bits, Parity None, Stop 1'],['Polarity (DE)','High'],['Assertion Time / Deassertion Time','<b>16 / 16</b> (오버샘플링 16이므로 1비트)'],['NVIC','필요할 때 Enable']])
 +'<p><b>Assertion Time과 Deassertion Time은 직접 확인하세요.</b> 제공한 main.c에는 16이 들어 있지만 .ioc에는 이 항목의 저장 형식을 확인하지 못해 넣지 않았습니다. 코드를 생성하기 전에 16을 입력하지 않으면 0으로 바뀝니다.</p>'
 +'<h3>FDCAN1 (J15, CAN FD)</h3>'+tbl(['항목','값'],[['Mode','Activated'],['Frame Format','FD mode with BitRate Switching'],['Mode (동작)','Normal mode. 혼자 시험할 때는 Internal LoopBack mode'],['Auto Retransmission','Enable'],['Nominal Prescaler / Seg1 / Seg2 / SJW','<b>1 / 127 / 32 / 32</b> → 500 kbit/s, 샘플 포인트 80 %'],['Data Prescaler / Seg1 / Seg2 / SJW','<b>1 / 31 / 8 / 8</b> → 2 Mbit/s, 샘플 포인트 80 %'],['Std Filters Nbr / Ext Filters Nbr','0 / 0 (모든 ID를 받음)'],['Rx Fifo0 Elmts Nbr / Size','8 / 64 bytes'],['Tx Fifo Queue Elmts Nbr / Mode / Elmt Size','8 / FIFO mode / 64 bytes'],['NVIC','사용 안 함. 펌웨어가 폴링으로 읽음']])
 +'<p>상대 장치와 Nominal, Data 속도가 모두 같아야 합니다. 샘플 포인트도 비슷하게 맞추세요.</p>'
 +'<h3>Project Manager</h3>'+tbl(['항목','값'],[['Project → Toolchain / IDE','STM32CubeIDE, Generate Under Root 체크'],['Project → Stack / Heap','0x1000 / 0x200'],['Project → Firmware Package','STM32Cube FW_H7 V1.12.1 이상'],['Code Generator','Copy only the necessary library files, Keep User Code when re-generating 체크'],['Advanced Settings → MX_ETH_Init','<b>Do Not Generate Function Call</b> 체크. PHY 리셋이 끝난 뒤 펌웨어가 직접 부름']])),
('firmware','펌웨어',''
 +'<p>CubeMX가 만든 코드에 아래 파일을 더한 구조입니다. 운영체제는 쓰지 않습니다.</p>'
 +tbl(['파일','하는 일','main.c에서 부르는 곳'],[['bridge.c / .h','USART1과 이더넷 사이의 중계, 상태 보고','USER CODE 2, while(1), MACADDRESS, Error_Handler'],['lan8770.c / .h','PHY 리셋, 주소와 ID 확인, 링크 상태 읽기','USER CODE 2'],['io.c / .h','LED 표시, 스위치 입력','while(1)'],['can.c / .h','CAN FD 시작, 송수신, Bus-Off 복구','USER CODE 2, while(1)']])
 +'<h3>시작 순서</h3>'+ol('MPU와 캐시를 켜고 400 MHz로 올립니다.','GPIO, USART1, UART4, FDCAN1을 초기화합니다. PHY는 아직 리셋 상태입니다.','<code>Bridge_Init(&amp;huart1)</code>로 PC 통신을, <code>CAN_Start(&amp;hfdcan1)</code>로 CAN을 시작합니다.','<code>LAN8770_HwReset()</code>이 PHY 리셋을 풀고, 이어서 <code>MX_ETH_Init()</code>을 부릅니다.','<code>Bridge_Start(&amp;heth)</code> 뒤에 <code>Bridge_Task()</code>, <code>IO_Task()</code>, <code>CAN_Task()</code>를 반복합니다.')
 +'<h3>코드 생성과 쓰기</h3>'+ol('<code>firmware</code> 폴더를 한글과 공백이 없는 경로로 옮기고 .ioc를 엽니다.','위의 설정표와 비교한 뒤 <b>GENERATE CODE</b>를 누릅니다. USER CODE 구역은 유지됩니다.','STM32CubeIDE에서 File → Import → Existing Projects into Workspace로 열고 빌드합니다.','J17에 ST-LINK를 연결하고 프로그램을 씁니다. 보드가 두 대면 같은 프로그램을 씁니다.')
 +'<h3>CAN과 RS-485 시험용 코드</h3><p>기본 펌웨어는 CAN에서 받은 메시지 수만 세고(<code>can_rx_count</code>), RS-485로는 아무것도 보내지 않습니다. 아래 예를 넣으면 스위치로 시험할 수 있습니다.</p>'+pre(key_ex)+pre(loop_ex)
 +ul('<code>CAN_OnReceive()</code>와 SW3이 모두 LED3을 쓰므로 필요한 쪽만 남기세요.','PC 프로그램을 쓰는 동안에는 <code>printf</code>를 USART1로 내보내지 마세요. 프레임 사이에 글자가 섞입니다.','FAULT 핀은 <code>CAN_FaultPin()</code>으로 읽습니다.')),
('bringup','시험 순서','<p>앞 단계를 통과한 뒤에 다음으로 넘어가세요.</p>'
 +tbl(['단계','할 일','통과 기준'],[
 ['1. 전원 끄고 확인','+5V와 GND, 3.3 V와 GND 사이의 저항을 잽니다. 모듈은 아직 꽂지 않습니다.','단락 없음. Y1과 R7 중 하나만 실장'],
 ['2. 전원','J16에 5.0 V, 전류 제한 0.5 A로 켭니다. 그다음 J20만으로도 켭니다.','+5V 약 5 V, 3.3 V ± 3 %, D13 켜짐'],
 ['3. 전원 전환','둘 다 연결하고 J16을 뺐다 꽂습니다.','3.3 V 유지, MCU가 리셋되지 않음'],
 ['4. SWD','ST-LINK를 J17에 연결하고 펌웨어를 씁니다.','장치가 인식되고 LED1이 점멸 (모듈이 없으면 빠르게 점멸)'],
 ['5. 50 MHz','전원을 끄고 J6을 닫은 모듈을 꽂습니다. 다시 켜고 PA1과 J10의 8번을 오실로스코프로 봅니다.','50 MHz, 3.3 V 진폭'],
 ['6. PC 연결','J18의 2, 3, 4번을 3.3 V USB-UART 케이블에 연결하고 PC 프로그램을 엽니다.','상태에 “PHY 2번, ID 0007C15x”'],
 ['7. T1 링크','보드 A는 J5를 닫고(Master) 보드 B는 엽니다(Slave). 꼬임쌍선으로 연결합니다.','“T1 링크 연결”, LED2 켜짐'],
 ['8. PC 간 전송','양쪽에서 256바이트 100회, 1024바이트 100회를 보냅니다.','실패 0, 재전송 0, 내용 불일치 0'],
 ['9. CAN FD','전원을 끄고 CANH–CANL 저항을 잰 뒤, CAN FD를 지원하는 USB-CAN 어댑터나 두 번째 보드를 연결하고 SW1을 누릅니다. 「펌웨어」의 시험용 코드가 필요합니다.','양 끝 종단이면 약 60 Ω. ID 0x123 수신'],
 ['10. RS-485','A끼리, B끼리, GND끼리 연결하고 양 끝의 JP3을 닫습니다. SW2를 누릅니다. 역시 시험용 코드가 필요합니다.','상대에서 “hello” 수신. 반대 방향도 확인']],'step')
 +'<h3>안 될 때</h3>'+tbl(['증상','먼저 볼 곳'],[
 ['LED1이 켜지지 않음','3.3 V, VCAP 전압(약 1.2 V), JP2가 열려 있는지, X1 발진'],
 ['LED1이 빠르게 점멸','PC 프로그램의 오류 문구를 확인. 50 MHz 없음 또는 MDIO 응답 없음'],
 ['보드 응답 없음','J18의 TX/RX 교차, GND, 115200 bps, USART1 인터럽트 Enable'],
 ['HAL_ETH_Init()에서 오류','PA1의 50 MHz, Y1 전원, R4'],
 ['PHY ID가 0xFFFF','MDC/MDIO 배선, PD14 레벨, 모듈 3.3 V, J6'],
 ['ID는 정상, 링크 없음','양쪽 J5가 서로 반대인지, TRXP/TRXN 배선'],
 ['링크는 되나 데이터 없음','MPU Region 1, Rx Buffers Length 1536, RMII 배선'],
 ['CAN 송신 오류만 늘어남','상대 장치가 없거나 속도가 다름. 종단, CANH/CANL, PD3 Low'],
 ['RS-485 첫 글자나 마지막 글자가 깨짐','Assertion/Deassertion Time 16, JP3 종단'],
 ['RS-485가 전혀 안 됨','A/B가 뒤바뀌었는지, PC10–PC11–PA15 핀, GND']])),
('bom','부품표 (BOM)',f'<p>보드 한 대에 실장 {fit}개, 미실장 {tot-fit}개입니다. 품번은 예시이므로 재고와 데이터시트를 확인한 뒤 확정하세요. 풋프린트는 KiCad 폴더의 엑셀 파일에 있습니다.</p>'
 +tbl(['번호','기호','1대','2대','값','사양','품번 예시','실장'],[[r[0],r[1],r[2],r[3],html.escape(r[4]),html.escape(r[5]),html.escape(r[7]),'<b class="no">미실장</b>' if r[8]!='실장' else r[8]] for r in bom],'bom')
 +'<p>따로 준비할 것(2대 시험): EVB-LAN8770-RMII 2개, 100 Ω 꼬임쌍선, 3.3 V USB-UART 케이블 2개, 5 V 1 A 이상 전원 2개, ST-LINK.</p>'),
('open','제작 전에 확인할 것','<p>실제 보드에서는 아직 시험하지 않았습니다. PCB를 주문하기 전에 아래 항목을 확인하세요.</p>'
 +tbl(['항목','확인 방법'],[
 ['모듈 소켓의 줄 간격과 1번 핀','EVB 실물을 재거나 Microchip PCB 파일로 확인. 실크 그림으로 계산한 J1-1과 J1-3의 간격 약 17.8 mm는 추정값'],
 ['U3 TCAN337GDR의 핀 배치와 FAULT 극성','TI 데이터시트 원본'],
 ['U5 ST1480ABDR의 핀 배치','ST 데이터시트 원본. 75176 계열의 표준 배치를 적용함'],
 ['L1의 권선 배치','Coilcraft 데이터시트. 기본은 미실장'],
 ['U6 TPS2116의 심볼과 풋프린트','직접 만든 심볼이므로 TI 데이터시트와 대조'],
 ['X1의 부하 커패시터','PCB 기생 용량에 따라 C10, C11을 조정'],
 ['CubeMX 설정','.ioc는 CubeMX에서 열어 보지 못함. 특히 FDCAN1과 PLL2 값이 표와 같은지 확인'],
 ['LAN8770 모듈의 소모 전류','정식 데이터시트로 확인하고 U4의 발열을 다시 계산']])
 +'<h3>확인을 마친 것</h3>'+ul('회로도의 배선은 따로 작성한 연결표, KiCad 넷리스트, 이 문서의 그림이 모두 일치합니다.','CubeMX 핀 표는 .ioc 파일과 회로도 넷리스트를 대조했습니다.','펌웨어는 STM32H7 HAL과 GCC로 경고 없이 빌드했습니다. 이더넷 중계 부분은 PC 시뮬레이션으로 양방향 전송과 오류 복구를 시험했습니다. CAN과 RS-485는 빌드만 확인했습니다.')),
]
