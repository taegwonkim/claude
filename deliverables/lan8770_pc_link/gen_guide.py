"""PC 간 양방향 시험 가이드 생성기: python3 gen_guide.py [화면캡처.png] -> index.html
회로 그림 함수와 보드 회로도는 ../lan8770_stm32h7/gen.py 것을 그대로 쓴다."""
import base64, pathlib, re, sys
here=pathlib.Path(__file__).parent
base=(here.parent/'lan8770_stm32h7/gen.py').read_text()
exec(base.split("html=f'''")[0])
css=re.search(r'<style>.*?</style>',(here.parent/'lan8770_stm32h7/index.html').read_text(),re.S)[0]
shot=here/'pc_screen.png'
if len(sys.argv)>1: shot.write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
img='data:image/png;base64,'+base64.b64encode(shot.read_bytes()).decode()

# ---------- 전체 구성 ----------
def bx(x,y,w,h,t,*sub,c='box'):
    B(x,y,w,h,c); T(x+w/2,y+28,t,'middle','b')
    for i,s_ in enumerate(sub): T(x+w/2,y+50+i*19,s_,'middle','s')
for x,n,j in ((190,'A','J5 닫음 = Master'),(700,'B','J5 열음 = Slave')):
    B(x,30,310,150,'pcb'); T(x+155,54,f'보드 {n}','middle','h')
inner=[(205,'STM32H743VIT6','USART1 ↔ ETH'),(355,'EVB-LAN8770','J5 닫음'),(715,'EVB-LAN8770','J5 열음'),(865,'STM32H743VIT6','ETH ↔ USART1')]
for x,t,s_ in inner: bx(x,80,130,80,t,s_,c='part')
L((335,120),(355,120)); L((845,120),(865,120)); T(345,72,'RMII','middle','s'); T(855,72,'RMII','middle','s')
bx(10,80,120,80,'PC (A)','COM5'); bx(1070,80,120,80,'PC (B)','COM6')
L((130,120),(205,120)); L((995,120),(1070,120)); T(167,109,'USB-UART','middle','s'); T(1033,109,'USB-UART','middle','s')
L((485,112),(715,112),c='w clk'); L((485,128),(715,128),c='w clk'); T(600,100,'100BASE-T1','middle','n'); T(600,150,'꼬임쌍선 1쌍','middle','s')
L((70,215),(1130,215)); arrow(1130,215,1); T(600,207,'① PC A에서 보낸 데이터를 PC B에서 확인','middle','n')
L((70,250),(1130,250)); arrow(70,250,-1); T(600,242,'② PC B에서 보낸 데이터를 PC A에서 확인','middle','n')
S1=svg(1200,270,'PC A, 보드 A, 100BASE-T1 케이블, 보드 B, PC B로 이어지는 양방향 시험 구성')

# ---------- 보드 간 연결 ----------
for x,n,j,m in ((30,'A','J5 닫음','Master'),(880,'B','J5 열음','Slave')):
    B(x,30,290,300); T(x+145,58,f'EVB {n} ({m})','middle','h')
for y,p in ((110,'TRXP'),(160,'TRXN')):
    pn(320,y,f'J2 {p}','end'); L((320,y),(880,y),c='w clk'); pn(880,y,f'J2 {p}','start'); T(600,y-9,p,'middle','n')
T(600,190,'100 Ω 꼬임쌍선 1쌍, 처음에는 1 m 이내','middle','s')
for x,a,o1,o2 in ((50,'start','J5: 닫음 (Master)','J6: 닫음 (VBAT = 3.3 V)'),(1150,'end','J5: 열음 (Slave)','J6: 닫음 (VBAT = 3.3 V)')):
    T(x,220,o1,a,'b'); T(x,245,o2,a,'b')
pn(320,300,'GND','end'); L((320,300),(880,300)); pn(880,300,'GND','start'); T(600,290,'별도 GND 선 없음 (같은 PC에 연결하면 USB로 이어짐)','middle','s')
S2=svg(1200,350,'두 EVB의 J2를 TRXP끼리, TRXN끼리 연결하는 회로도')
S2=S2.replace('<polyline class="w" points="320,300 880,300"/>','<polyline class="w dash" points="320,300 880,300"/>')

files=tbl(['파일','역할'],[
['<code>firmware/LAN8770_Link.ioc</code>','CubeMX 설정 (핀, 클록, MPU, ETH, USART1, UART4, FDCAN1, GPIO)'],
['<code>firmware/Core/Src/main.c</code>','초기화와 주 루프. 직접 쓴 코드는 모두 USER CODE 구역 안에 있음'],
['<code>firmware/Core/Src/bridge.c</code>, <code>Inc/bridge.h</code>','시리얼 ↔ 이더넷 중계, 상태 보고'],
['<code>firmware/Core/Src/lan8770.c</code>, <code>Inc/lan8770.h</code>','PHY 리셋, 검색, 링크 확인'],
['<code>firmware/Core/Src/io.c</code>, <code>Inc/io.h</code>','LED1(MCU 동작), LED2(Ethernet), LED3(여분), 스위치 SW1–SW3'],
['<code>firmware/Core/Src/can.c</code>, <code>Inc/can.h</code>','CAN FD 송수신과 Bus-Off 복구. 이 시험에서는 쓰지 않음'],
['<code>pc/LAN8770Link.exe</code>, <code>LAN8770SelfTest.exe</code>','PC 프로그램: 화면용, 명령창 자동 시험용'],
['<code>pc/LAN8770Link.sln</code>','PC 프로그램 C# 소스 (Visual Studio 2022). <code>Protocol.cs</code> 프레임과 CRC, <code>BoardLink.cs</code> 시리얼 통신, <code>BoardPanel.cs</code> 화면']])
mx=tbl(['CubeMX 항목','값'],[
['MCU','STM32H743VITx (LQFP100)'],
['RCC','HSE = Crystal/Ceramic Resonator, 25 MHz'],
['Clock','PLL1 소스 HSE, M=5, N=160, P=2 → SYSCLK 400 MHz, HCLK 200 MHz, APB 100 MHz'],
['SYS','Debug = Serial Wire, Timebase = SysTick'],
['ETH','Mode = RMII, Rx Buffers Length = <strong>1536</strong>. 핀 PB11, PB12, PB13, PC4, PC5, PA7, PA1, PC1, PA2'],
['USART1','Asynchronous, 115200 8N1, 핀 PA9/PA10 (J18, PC 연결), NVIC에서 USART1 global interrupt <strong>Enable</strong>'],
['UART4','Asynchronous + Hardware Flow Control (RS485), 115200 8N1, DE 극성 High, Assertion/Deassertion Time <strong>16</strong>, 핀 PC10/PC11/PA15 (J19 RS-485, 이 시험에서는 쓰지 않음)'],
['FDCAN1','Activated, FD + BRS, 500 kbit/s / 2 Mbit/s, 핀 PD0/PD1, 클록 PLL2Q 80 MHz. 자세한 값은 설계 문서의 「STM32CubeMX 설정」 (이 시험에서는 쓰지 않음)'],
['PD2 / PD3','GPIO_Input <code>CAN_FAULT</code> / GPIO_Output Low <code>CAN_SILENT</code>'],
['PE9, PE11, PE13','GPIO_Output, 초기값 Low, User Label <code>LED1_MCU</code>, <code>LED2_ETH</code>, <code>LED3_SPARE</code>'],
['PE2, PE3, PE4','GPIO_Input, Pull 없음, User Label <code>SW1_IN</code>, <code>SW2_IN</code>, <code>SW3_IN</code>'],
['PD14','GPIO_Output, <strong>Output Open Drain</strong>, 초기값 Low, User Label <code>PHY_NRST</code>'],
['PD15','GPIO_Input, User Label <code>PHY_NINT</code>'],
['CORTEX_M7','I-Cache, D-Cache Enable. MPU Region 1 = 0x30040000, <strong>32 KB</strong>, TEX level 1, Full access, Shareable, Cacheable/Bufferable 끔'],
['Project Manager → Advanced Settings','MX_ETH_Init의 <strong>Do Not Generate Function Call</strong> 체크'],
['Project Manager → Project','Toolchain = STM32CubeIDE, Stack 0x1000']])
user=tbl(['main.c 위치','넣을 코드'],[
['USER CODE Includes','<code>#include "bridge.h"</code>, <code>#include "can.h"</code>, <code>#include "io.h"</code>, <code>#include "lan8770.h"</code>'],
['USER CODE PV','<code>static uint8_t fatal_code = BRIDGE_ERR_OTHER;</code>'],
['USER CODE 2','<code>Bridge_Init(&amp;huart1);</code> → <code>CAN_Start(&amp;hfdcan1);</code> → <code>LAN8770_HwReset();</code> → <code>fatal_code = BRIDGE_ERR_ETH_INIT;</code> → <code>MX_ETH_Init();</code> → <code>fatal_code = BRIDGE_ERR_OTHER;</code> → <code>Bridge_Start(&amp;heth);</code>'],
['USER CODE MACADDRESS','<code>Bridge_EthPreInit(&amp;heth);</code>'],
['while(1) 안','<code>Bridge_Task();</code>, <code>IO_Task();</code>, <code>CAN_Task();</code>'],
['USER CODE Error_Handler_Debug','기존 내용을 지우고 <code>Bridge_Fatal(fatal_code);</code>']])
proto=tbl(['항목','내용'],[
['시리얼 프레임','<code>A5 5A</code> | 종류 1 | 순번 2 | 길이 2 | 데이터 0–1024 | CRC-16 2 (리틀 엔디언)'],
['종류','0x01 텍스트, 0x02 수신 확인(ACK), 0x03 시험 데이터, 0x10 상태 요청, 0x11 상태, 0x12 거절(NAK)'],
['CRC-16','CCITT-FALSE (다항식 0x1021, 초기값 0xFFFF), 종류부터 데이터까지'],
['이더넷 프레임','브로드캐스트, EtherType 0x88B5, 본문은 시리얼 프레임에서 <code>A5 5A</code>를 뺀 것']])
faults2=tbl(['화면 표시','확인할 곳'],[
['보드 응답 없음','COM 포트 번호, 115200 설정, 보드 전원(J16 또는 J20), J18과 케이블의 TX/RX 교차와 GND 연결, 펌웨어를 썼는지'],
['ETH 초기화 실패','PA1(23번)에 50 MHz REF_CLK가 없음. Y1 전원과 출력, R4 확인'],
['PHY 응답 없음','PC1(MDC), PA2(MDIO) 배선, PD14 리셋이 High인지, EVB 3.3 V, J6 닫힘'],
['T1 링크 끊김','J5가 한쪽만 닫혀 있는지, TRXP/TRXN 배선, 양쪽 보드 모두 전원이 켜졌는지'],
['링크는 연결, 상대 PC의 응답이 없음','상대 PC에서 이 프로그램이 포트를 연 상태인지. 응답은 상대 프로그램이 보냄'],
['MAC CRC 오류 증가','RMII 배선 길이, PA1과 EVB CLK의 50 MHz 파형, GND 연결'],
['시리얼 오류 증가','J18 배선과 GND, 속도 설정 차이. 속도를 높였다면 115200으로 되돌려 비교']])

html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LAN8770 보드 간 PC 데이터 시험</title>
<meta name="claude:search" content="STM32H743VIT6와 EVB-LAN8770-RMII 보드 두 대를 100BASE-T1로 연결하고 PC에서 보낸 데이터를 반대쪽 PC에서 확인하는 양방향 시험 가이드. 회로도, STM32CubeMX와 STM32CubeIDE 절차, 중계 펌웨어, C# PC 프로그램, 시험 순서와 고장 진단을 담은 한국어 기술 문서.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/static/pretendard.min.css">
{css}<style>img{{max-width:100%;height:auto;display:block;border:1px solid var(--line)}}</style></head><body><main>
<h1>LAN8770 보드 두 대로 PC 간 데이터 주고받기</h1>
<p>PC에서 보낸 데이터가 보드 A, 100BASE-T1 케이블, 보드 B를 거쳐 반대쪽 PC에 도착하는지 확인합니다. 반대 방향도 같은 방법으로 시험합니다.</p>
<div class="key"><ul>
<li><strong>하드웨어:</strong> 같은 보드(STM32H743VIT6 + EVB-LAN8770-RMII) 2대를 꼬임쌍선 1쌍으로 연결합니다.</li>
<li><strong>J5만 다르게:</strong> 보드 A는 닫고(Master) 보드 B는 엽니다(Slave). 나머지 설정과 펌웨어는 같습니다.</li>
<li><strong>PC는 1대나 2대 모두 가능:</strong> 1대면 USB-UART 케이블 2개를 꽂고 한 화면에서 양쪽을 봅니다.</li>
<li><strong>검증 범위:</strong> 펌웨어는 ST HAL로 빌드했고 PC 시뮬레이션을 통과했습니다. 실제 보드에서는 아직 시험하지 않았습니다.</li></ul></div>
<figure><div class="scroll">{S1}</div><figcaption>그림 1. 전체 구성과 데이터가 지나는 길.</figcaption></figure>

<h2>동작 원리</h2>
<ol><li>PC 프로그램이 글이나 시험 데이터를 순번, CRC와 함께 묶어 시리얼(J18)로 보냅니다.</li>
<li>보드 A가 CRC를 확인하고 이더넷 프레임에 실어 T1 케이블로 내보냅니다.</li>
<li>보드 B가 받아 CRC를 다시 확인하고 자기 PC에 시리얼로 전달합니다.</li>
<li>반대쪽 PC 프로그램이 내용을 표시하고 수신 확인(ACK)을 같은 길로 돌려보냅니다.</li>
<li>보낸 쪽은 ACK를 받아야 “상대 수신 확인”을 표시합니다. 응답이 없으면 최대 3번 보내고 실패로 표시합니다.</li></ol>
<p>ACK가 반대 방향으로 돌아오므로 한 번의 전송으로 왕복 경로를 모두 확인합니다. IP 주소 설정은 필요 없습니다. 속도는 시리얼(115200 bps)이 결정하므로 이 시험은 통신이 정확한지 보는 것이며, 100 Mbps 성능 측정은 아닙니다.</p>

<h2>회로도</h2>
<h3>보드 간 연결</h3>
<figure><div class="scroll">{S2}</div><figcaption>그림 2. 두 보드의 T1 연결. TRXP끼리, TRXN끼리 잇습니다.</figcaption></figure>
<p>한 PC에 두 보드를 연결하면 USB를 통해 GND가 이어집니다. 전원 어댑터를 따로 쓸 때는 두 보드의 GND 전위차가 없는지 먼저 확인하세요.</p>
<h3>보드 한 대의 회로 (A, B 동일)</h3>
<figure><div class="scroll">{F1}</div><figcaption>그림 3. MCU와 EVB의 RMII 연결. 괄호 안은 LQFP-100 핀 번호입니다.</figcaption></figure>
<figure><div class="scroll">{F5}</div><figcaption>그림 4. PC 연결. J18에 3.3 V USB-UART 케이블을 연결합니다. TX와 RX는 교차하고, 전원선은 연결하지 않습니다.</figcaption></figure>
<p>MCU 전원과 크리스털, 소켓 치수, 부품표, CAN FD 포트는 먼저 드린 「EVB-LAN8770-RMII를 STM32H743VIT6에 연결하기」를 따릅니다. 회로 전체와 CubeMX 설정은 「LAN8770 시험 보드 설계 문서」에 있습니다.</p>

<h2>펌웨어 만들기 (CubeMX, CubeIDE)</h2>
{files}
<h3>방법 1: 제공한 .ioc 열기</h3>
<ol><li>압축을 풀고 <code>firmware</code> 폴더를 한글과 공백이 없는 경로로 옮깁니다 (예: <code>C:\\work\\firmware</code>).</li>
<li>STM32CubeMX에서 <code>LAN8770_Link.ioc</code>를 엽니다. 버전 이전을 물으면 Migrate, 펌웨어 패키지가 없다고 하면 설치를 고릅니다.</li>
<li>아래 설정표와 비교합니다. Clock 화면에 빨간 표시가 없어야 합니다.</li>
<li><strong>GENERATE CODE</strong>를 누릅니다. 제공한 <code>main.c</code>의 USER CODE 구역은 유지되고 나머지 파일이 만들어집니다.</li>
<li>STM32CubeIDE에서 File → Import → Existing Projects into Workspace로 폴더를 열고 빌드합니다.</li>
<li>ST-LINK로 보드 A와 B에 <strong>같은 프로그램</strong>을 씁니다.</li></ol>
<p>이 .ioc는 CubeMX가 만든 STM32H743VIT6 예제 설정을 고쳐 만들었고, CubeMX에서 직접 열어 보지는 못했습니다. 열리지 않거나 값이 다르면 방법 2로 진행하세요.</p>
<h3>방법 2: 새 프로젝트에서 직접 설정</h3>
{mx}
<p>코드를 생성한 뒤 <code>bridge.c</code>, <code>bridge.h</code>, <code>lan8770.c</code>, <code>lan8770.h</code>, <code>io.c</code>, <code>io.h</code>, <code>can.c</code>, <code>can.h</code>를 같은 폴더 구조로 복사하고 main.c에 아래 코드를 넣습니다.</p>
{user}
<p>생성된 main()에서 <code>MX_ETH_Init();</code>은 USER CODE 2 안에 한 번만 있어야 합니다. PHY 리셋이 먼저 끝나야 하기 때문입니다. 링커 스크립트는 고칠 필요가 없습니다.</p>

<h2>PC 프로그램</h2>
<p>C#(WinForms)으로 만든 Windows용 프로그램입니다. .NET Framework 4.8을 쓰며, Windows 10(1903 이상)과 11에는 이미 들어 있어 따로 설치할 것이 없습니다.</p>
<ol><li>USB-UART 케이블이 장치 관리자에 COM 번호로 보이는지 확인합니다. 보이지 않으면 케이블 제조사의 드라이버를 설치합니다.</li>
<li><code>pc</code> 폴더의 <code>LAN8770Link.exe</code>를 실행합니다. 서명하지 않은 파일이라 Windows가 경고할 수 있습니다. 경고 없이 쓰려면 아래 방법으로 직접 빌드하세요.</li>
<li>보드 A와 B의 COM 포트를 고르고 <strong>연결</strong>을 누릅니다.</li></ol>
<figure><img src="{img}" alt="보드 A와 보드 B의 기록이 좌우로 표시된 PC 프로그램 화면"><figcaption>그림 5. PC 프로그램 화면. 보드 없이 Linux(Mono)에서 시뮬레이션으로 실행한 예라 Windows에서는 단추와 글꼴 모양이 다릅니다.</figcaption></figure>
<ul><li><strong>보내기:</strong> 글을 쓰고 Enter를 누르면 반대쪽 창에 “받음”으로 나타납니다.</li>
<li><strong>반복 시험:</strong> 정한 횟수만큼 데이터를 보내 성공, 실패, 재전송 수와 왕복 시간을 표시합니다.</li>
<li><strong>PC 2대:</strong> 각 PC에서 프로그램을 열고 한쪽 창만 연결합니다.</li></ul>
<h3>명령창 자동 시험</h3>
<p>한 PC에 두 보드가 연결되어 있으면 양방향 시험을 명령 한 줄로 끝낼 수 있습니다. 합격이면 종료 코드가 0입니다.</p>
<pre>LAN8770SelfTest.exe COM5 COM6 --count 100 --size 256</pre>
<h3>소스 고치고 빌드하기</h3>
<ol><li>Visual Studio 2022를 설치할 때 <strong>.NET 데스크톱 개발</strong>을 선택합니다.</li>
<li><code>pc/LAN8770Link.sln</code>을 열고 구성을 Release로 바꾼 뒤 <strong>빌드 → 솔루션 빌드</strong>를 누릅니다. 외부 라이브러리는 쓰지 않습니다.</li>
<li>결과는 <code>LAN8770Link\\bin\\Release\\net48</code> 폴더에 생깁니다. <code>dotnet build -c Release</code> 명령으로도 빌드됩니다.</li></ol>

<h2>시험 순서</h2>
<ol><li><strong>전원 끄고 확인:</strong> 보드 A의 J5만 닫혀 있고, J6은 양쪽 모두 닫혀 있어야 합니다. 3.3 V와 GND가 단락되지 않았는지 잽니다.</li>
<li><strong>한 대씩 켜기:</strong> 보드 전원은 J16(외부 5 V)이나 J20(전원 전용 USB-C)으로 넣고, J18은 USB-UART 케이블로 PC에 연결합니다. T1 케이블 없이 한 대씩 확인합니다. 상태에 “PHY 2번, ID 0007C15x”와 “T1 링크 끊김”이 나오면 MCU, 클록, MDIO는 정상입니다. LED1은 1초 주기로 점멸하고 LED2는 꺼져 있어야 합니다.</li>
<li><strong>T1 연결:</strong> 두 보드를 잇고 전원을 켭니다. 양쪽 모두 “T1 링크 연결”로 바뀌고 LED2가 켜져야 합니다. 데이터를 보내면 LED2가 깜박입니다.</li>
<li><strong>A → B:</strong> 보드 A 창에서 글을 보내고 보드 B 창에 같은 글이 나오는지 확인합니다.</li>
<li><strong>B → A:</strong> 보드 B 창에서 답장을 보내고 보드 A 창에서 확인합니다.</li>
<li><strong>반복 시험:</strong> 양쪽에서 256바이트 100회, 1024바이트 100회를 실행합니다. 실패 0, 재전송 0, 내용 불일치 0이면 합격입니다.</li>
<li><strong>분리 시험:</strong> 케이블을 빼면 “T1 링크 끊김”과 전송 실패가 표시되고, 다시 꽂으면 회복되어야 합니다.</li>
<li><strong>역할 바꾸기:</strong> 전원을 끄고 J5 설정을 서로 바꿔 3–6번을 반복합니다.</li></ol>

<h2>안 될 때</h2>
{faults2}

<h2>참고</h2>
<h3>통신 규격</h3>
{proto}
<h3>통신 속도 올리기</h3>
<p>CubeMX의 USART1 Baud Rate와 PC 프로그램의 속도를 함께 921600으로 바꾸면 됩니다. J18의 R26, R27(1 kΩ) 때문에 긴 케이블에서는 파형이 둔해질 수 있으니 오류가 나면 100 Ω으로 낮추세요. 115200에서 시험을 통과한 뒤에 바꾸세요.</p>
<h3>확인한 것과 확인하지 못한 것</h3>
<ul><li><strong>확인:</strong> 펌웨어 소스를 STM32H7 HAL V1.11.7과 GCC 13.2로 경고 없이 빌드했습니다. CubeMX가 만드는 MSP, 인터럽트 파일은 시험용으로 대신 작성했습니다.</li>
<li><strong>확인:</strong> 같은 중계 코드를 PC에서 두 개 실행해 4, 256, 1024바이트 양방향 전송, 동시 전송, 잡음 뒤 복구, 케이블 분리, 프레임 10% 유실을 시험했습니다. UART, 이더넷, PHY는 흉내 낸 것입니다. LED 점멸과 스위치 채터링 제거도 같은 방식으로 시험했습니다.</li>
<li><strong>확인:</strong> C# 프로그램을 경고 없이 빌드하고, Mono로 실행해 위 시뮬레이터와 양방향 전송, 프레임 5% 유실, 긴 글, 시험 중지, 연결 끊기와 재연결을 시험했습니다.</li>
<li><strong>미확인:</strong> 실제 보드 동작, CubeMX에서 .ioc 열기, Windows에서 PC 프로그램 실행, 연결 중 USB 케이블을 뽑았을 때의 동작.</li>
<li><strong>PHY 초기화:</strong> 펌웨어는 LAN8770을 스트랩 기본값으로만 씁니다. 긴 케이블에서 링크가 불안정하면 AN3576이 안내하는 Microchip MEPA API의 초기화 값을 추가하세요.</li></ul>
</main></body></html>'''
(here/'index.html').write_text(html)
