from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

# (sheet, ref, part, value/spec, per_channel, common, note, check)
S = lambda n: f"시트 {n}"
items = [
 (S('1'), 'U5', 'TI DAC8830', '16비트 버퍼 없는 DAC', 1, 0, 'VDD +5V_A, VREF 4.096V', ''),
 (S('1'), 'U3', 'TI OPA189', '제로 드리프트 opamp', 1, 0, 'U7과 묶어 OPA2189로 통합 가능', ''),
 (S('1'), 'Rf', '박막 저항 (매칭 네트워크 권장)', '2.5kΩ 0.1% 25ppm', 1, 0, '이득 1.25', ''),
 (S('1'), 'Rg', '박막 저항 (매칭 네트워크 권장)', '10kΩ 0.1% 25ppm', 1, 0, '', ''),
 (S('1'), 'Cc', 'MLCC C0G', '1–10nF (시작 1nF)', 1, 0, '정밀 루프 보상, 4선식 케이블 연결 상태에서 조정', 'Y'),
 (S('1'), 'C_HF', 'MLCC C0G', '1nF (시작값)', 1, 0, '노드 P → U3 −IN 고주파 피드백 (4선식)', 'Y'),
 (S('1'), 'C_F', 'MLCC C0G', '1nF', 1, 0, 'DAC 출력 RC', ''),
 (S('1'), 'D5', 'BAS116', '저누설 다이오드', 1, 0, '전류 제한 주입', ''),
 (S('1'), 'R_CL', '저항', '1kΩ', 1, 0, '', ''),
 (S('1'), 'C_DAC', 'MLCC X7R', '0.1µF', 1, 0, 'DAC VDD 바이패스', ''),
 (S('1'), 'C_VREF', 'MLCC X7R', '0.1µF', 1, 0, 'DAC VREF 핀 옆', ''),

 (S('1-1'), 'U4', 'TI REF5040', '4.096V 기준전압', 0, 2, '4채널당 1개, TEMP 미연결', ''),
 (S('1-1'), 'C_IN (REF)', 'MLCC X7R', '1µF', 0, 2, 'VIN 바이패스', ''),
 (S('1-1'), 'C_IN2 (REF)', 'MLCC X7R', '0.1µF', 0, 2, 'VIN 바이패스', ''),
 (S('1-1'), 'C6', 'MLCC', '1µF', 0, 2, 'NR 핀', ''),
 (S('1-1'), 'C5', 'MLCC X7R 10V 이상', '10µF (0603 가능, 0805 권장)', 0, 2, 'REF 출력, 1Ω과 직렬', ''),
 (S('1-1'), 'R_ESR', '저항 0603', '1Ω (탄탈 사용 시 0Ω)', 0, 2, 'TI 권장 ESR', ''),
 (S('1-1'), 'U_RB', 'TI OPA189', '기준 버퍼 (단위이득)', 0, 2, 'REF당 1개', ''),
 (S('1-1'), 'C (U_RB)', 'MLCC X7R', '0.1µF', 0, 4, 'V+, V−', ''),
 (S('1-1'), 'R_ISO', '저항 0603', '10Ω 1%', 0, 2, '용량성 부하 분리', ''),
 (S('1-1'), 'RF (U_RB)', '저항 0603', '1kΩ 1%', 0, 2, '스타 분배점에서 켈빈', ''),
 (S('1-1'), 'CF (U_RB)', 'MLCC C0G', '1nF', 0, 2, '이중 루프', 'Y'),

 (S('2'), 'U6', 'TI INA181A1', '전류 센스 앰프, 이득 20', 1, 0, '', ''),
 (S('2'), 'C_INA', 'MLCC X7R', '0.1µF', 1, 0, 'INA181 바이패스', ''),
 (S('2'), 'U7', 'TI OPA189', '전류 제한 오차 앰프', 1, 0, '', ''),
 (S('2'), 'R1', '박막 저항', '6.04kΩ 0.1%', 1, 0, 'V_LIM ≈ 2.51V', ''),
 (S('2'), 'R2', '박막 저항', '9.53kΩ 0.1%', 1, 0, '전류 제한 ≈ 251mA', ''),
 (S('2'), 'R3', '저항', '10kΩ', 1, 0, '적분기', ''),
 (S('2'), 'C_I', 'MLCC', '10nF', 1, 0, '적분기', ''),
 (S('2'), 'R_IM', '저항', '1kΩ', 1, 0, 'I_MON → ADC 보호', ''),
 (S('2'), 'D_IM', 'BAT54S', '듀얼 쇼트키', 1, 0, 'VDDA·AGND 클램프 (MCU ADC 입력)', ''),
 (S('2'), 'C_IM', 'MLCC C0G 0603', '10nF', 1, 0, 'I_MON_CH1 ADC 핀 옆, R_IM 1kΩ와 15.9kHz 저역 통과', ''),

 (S('3'), 'U1', 'TI BUF634A', '±250mA 버퍼', 1, 0, '열 패드 패키지 권장', 'Y'),
 (S('3'), 'R_BW', '저항', '데이터시트 표 (35MHz 모드)', 1, 0, '값 미정', 'Y'),
 (S('3'), 'R_IN', '저항', '100Ω', 1, 0, '', ''),
 (S('3'), 'R_CS', '전류 센스 저항', '0.5Ω 1% 0.5W 저온도계수', 1, 0, '', ''),
 (S('3'), 'C1–C2', 'MLCC X7R', '0.1µF', 2, 0, 'V+, V− 핀 옆', ''),
 (S('3'), 'C3–C4', 'MLCC X7R', '10µF', 2, 0, 'V+, V−', ''),
 (S('3'), 'D1', 'BAT54', '쇼트키', 1, 0, '음전압 클램프', ''),
 (S('3'), 'R_PD', '저항', '10kΩ', 1, 0, '', ''),
 (S('3'), 'D2', 'SMAJ5.0A', 'TVS 400W', 1, 0, '커넥터 옆', ''),
 (S('3'), 'F1', 'Bourns MF-NSMF050-2', 'PTC 홀드 0.5A, 트립 1A, 13.2V, 1206', 1, 0, '대안 Littelfuse 1206L050/15YR', ''),
 (S('3'), 'C_OUT', 'MLCC X7R', '100nF (옵션)', 1, 0, '안정성 확인 후 실장', ''),
 (S('3'), 'J1', '출력 커넥터 (잠금형)', '4핀: F+, S+, S−, F−', 1, 0, '8채널 = 32핀, 커넥터 품번 미정', 'Y'),

 (S('3-1'), 'U_S', 'TI INA188', '계측 증폭기 G=1 (RG 미연결)', 1, 0, '4선식 Sense, 공통모드 범위 확인', 'Y'),
 (S('3-1'), 'C (U_S)', 'MLCC X7R', '0.1µF', 2, 0, 'V+, V−', ''),
 (S('3-1'), 'R_S1/R_S2', '후막 저항 1206', '1kΩ 1% 0.25W', 2, 0, '입력 보호·RFI', ''),
 (S('3-1'), 'C_diff', 'MLCC C0G', '1nF', 1, 0, '차동 RFI 필터', ''),
 (S('3-1'), 'C_cm', 'MLCC C0G 1%', '100pF', 2, 0, '같은 로트, 대칭 배치', ''),
 (S('3-1'), 'D_C1/D_C2', 'BAV199', '저누설 듀얼 다이오드', 2, 0, '레일 클램프', 'Y'),
 (S('3-1'), 'D_E1/D_E2', '저누설 ESD (예: TI TPD1E10B06)', 'ESD 보호', 2, 0, 'J1 옆, 극성·누설 확인', 'Y'),
 (S('3-1'), 'R_SL+/R_SL−', '저항 0603', '1kΩ 1%', 2, 0, 'Sense 선 끊김 대비', ''),
 (S('3-1'), 'R_MON1', '박막 저항 0603', '15kΩ 0.1% 25ppm', 1, 0, '노드 P → V_P_MON (÷2.5), 배선 진단', ''),
 (S('3-1'), 'R_MON2', '박막 저항 0603', '10kΩ 0.1% 25ppm', 1, 0, 'V_P_MON 하단', ''),
 (S('3-1'), 'C_MON', 'MLCC C0G 0603', '10nF', 1, 0, 'V_P_MON → STM32 ADC', ''),
 (S('3-1'), 'RN_RB', '4소자 정합 박막 네트워크 (예: Vishay ORNTA1003AT1)', '100kΩ ×4, 비 0.05%, 트래킹 5ppm/°C', 1, 0, 'R507–R510: S+/S−를 RB_BIAS(1.2V) 주위로 ÷2 → 채널 버퍼 → MCP3564R', 'Y'),
 (S('3-1'), 'C_RB', 'MLCC C0G 0603 50V', '10nF', 1, 0, '리드백 차동 필터, ADC 핀 옆', ''),

 (S('3-2'), 'U_ADCA/U_ADCB', 'Microchip MCP3564R-E/ST', '24비트 ΔΣ ADC, 8입력(차동 4쌍), MUX·SCAN, 내부 기준, TSSOP-20', 0, 2, 'U_ADCA = 채널 1–4, U_ADCB = 채널 5–8 (차동 쌍 CH0/1, CH2/3, CH4/5, CH6/7 = SCAN 0x0F00). 핀: 1 AVDD, 2 AGND, 3 REFIN−, 4 REFIN+/OUT, 5–12 CH0–7, 13 CS, 14 SCK, 15 SDI, 16 SDO, 17 IRQ, 18 MCLK, 19 DGND, 20 DVDD (DS20006391C)', ''),
 (S('3-2'), 'U_BUF1–8', 'TI OPA2333AIDGKR (또는 동급 제로 드리프트 듀얼)', '제로 드리프트 RRIO 듀얼, VSSOP-8, +3V3_ADC 전원', 1, 0, 'RB_P/RB_N 팔로어 (채널마다 1개): ADC 입력은 이득 ×1에서 차동 260kΩ(스위치드 커패시터)라 100kΩ 네트워크에 직접 연결 불가', ''),
 (S('3-2'), 'R_AP/R_AN', '저항 0402 1%', '100Ω', 2, 0, 'ADC 입력 직렬 (데이터시트 권장값 확인)', 'Y'),
 (S('3-2'), 'C_AD', 'MLCC C0G 0402', '10nF', 1, 0, '채널마다 ADC 입력 쌍 사이 (MUX 앞, 버퍼가 계속 충전)', ''),
 (S('3-2'), 'C_OP', 'MLCC X7R 0402', '0.1µF', 1, 0, '버퍼 V+ 핀 옆', ''),
 (S('3-2'), 'C_AV/C_DV/C_RF', 'MLCC X7R 0402', '0.1µF', 0, 6, 'ADC 2개 AVDD(1)·DVDD(20)·REFIN+(4) 핀 옆', ''),
 (S('3-2'), 'C_DVB/C_RFB', 'MLCC X5R 0603 10V', '10µF', 0, 4, 'DVDD·REFIN+ 벌크 (데이터시트 권장 10µF + 0.1µF)', ''),
 (S('3-2'), 'C_AVB', 'MLCC X7R 0402', '1µF', 0, 2, 'ADC AVDD 벌크', ''),
 (S('3-2'), 'R_MCLK', '저항 0402 1%', '10kΩ', 0, 2, 'MCLK(18번) 풀다운: 기본 CLK_SEL = 00이라 설정 전에는 입력. IRQ는 IRQ_MODE = 01(푸시풀)로 풀업 불필요', ''),
 (S('3-2'), 'U_RREF', 'TI REF5030AIDR', '3.0V 3ppm/°C', 0, 1, 'ADC 2개 공용 외부 기준 (VREF_SEL = 0, REFIN+ 내부 버퍼 없음 → REF5030 출력이 직접 구동, 총 출력 용량 약 30µF: REF5030 허용 범위 확인) · 내부 2.4V 기준(15 typ / 40 max ppm/°C) 대신', ''),
 (S('3-2'), 'C_RI/C_RN', 'MLCC X7R 0603', '1µF', 0, 2, 'U_RREF VIN, NR', ''),
 (S('3-2'), 'C_RR1', 'MLCC X7R 0805', '10µF', 0, 1, 'REF_ADC 분배점', ''),
 (S('3-2'), 'C_RR2', 'MLCC X7R 0402', '0.1µF', 0, 1, 'U_RREF 출력', ''),
 (S('3-2'), 'R_BS1', '박막 저항 0603', '15kΩ 0.1%', 0, 1, 'REF_ADC × 0.4 → RB_BIAS 1.2V (상단)', ''),
 (S('3-2'), 'R_BS2', '박막 저항 0603', '10kΩ 0.1%', 0, 1, 'RB_BIAS 분압 하단', ''),
 (S('3-2'), 'U_BIAS', 'TI OPA388IDR', '제로 드리프트 RRIO 연산증폭기, SOIC-8', 0, 1, 'RB_BIAS 1.2V 버퍼 (+3V3_ADC)', ''),
 (S('3-2'), 'C_BIAS', 'MLCC X7R 0603', '1µF', 0, 1, 'RB_BIAS', ''),
 (S('3-2'), 'U_LDOA', 'TI TLV76733DGNR', '3.3V LDO', 0, 1, '+5V_A → +3V3_ADC (ADC AVDD·DVDD, 버퍼, 바이어스)', ''),
 (S('3-2'), 'C_LI/C_LO', 'MLCC X7R 0603', '1µF', 0, 2, 'U_LDOA 입력·출력', ''),
 (S('3-2'), 'C_LB', 'MLCC X7R 0805', '10µF', 0, 1, '+3V3_ADC 벌크', ''),
 
 (S('4'), 'U8', 'TI TLV76701DGNR', '1A LDO, HVSSOP-8', 1, 0, '+9V 채널별', 'Y'),
 (S('4'), 'R1', '저항', '205kΩ 1%', 1, 0, '9.000V', ''),
 (S('4'), 'R2', '저항', '20.0kΩ 1%', 1, 0, '', ''),
 (S('4'), 'CFF', 'MLCC C0G', '100pF', 1, 0, '', ''),
 (S('4'), 'C_IN', 'MLCC X7R', '10µF 25V', 1, 0, '', ''),
 (S('4'), 'C_IN2', 'MLCC X7R', '0.1µF', 1, 0, '', ''),
 (S('4'), 'C_OUT', 'MLCC X7R', '10µF 16V', 1, 0, '', ''),
 (S('4'), 'C_OUT2', 'MLCC X7R', '0.1µF', 1, 0, '', ''),
 (S('4'), 'FB_IN', '페라이트 비드', '600Ω@100MHz, 500mA 이상', 1, 0, '선택', ''),
 (S('4'), 'FB_OUT', '페라이트 비드', '600Ω@100MHz, 500mA 이상', 1, 0, '', ''),
 (S('4'), 'C_LOC', 'MLCC X7R', '10µF', 1, 0, 'BUF634A V+ 옆', ''),
 (S('4'), 'C_LOC2', 'MLCC X7R', '0.1µF', 1, 0, '', ''),

 (S('5-5'), 'U16', 'TI TPS62933F', '3.8–30V 3A 동기 벅, FCCM, SOT-583', 0, 1, '+12V_ISO → 4.0V', 'Y'),
 (S('5-5'), 'L1 (U16)', '차폐형 파워 인덕터', '6.8µH, Isat ≥ 3A', 0, 1, '', ''),
 (S('5-5'), 'R_FBT', '저항 0603', '40.2kΩ 1%', 0, 1, 'V_OUT ≈ 4.02V (VREF 0.8V 확인)', 'Y'),
 (S('5-5'), 'R_FBB', '저항 0603', '10.0kΩ 1%', 0, 1, '', ''),
 (S('5-5'), 'R_RT', '저항 0603', '데이터시트 표 (약 1.2MHz)', 0, 1, '스위칭 주파수 설정', 'Y'),
 (S('5-5'), 'R_EN', '저항 0603', '100kΩ', 0, 1, 'EN 풀업', 'Y'),
 (S('5-5'), 'C_SS', 'MLCC X7R', '10nF', 0, 1, '소프트 스타트 (값 확인)', 'Y'),
 (S('5-5'), 'C_BST', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-5'), 'C_IN1', 'MLCC X7R 1206', '10µF 25V', 0, 2, 'U16 VIN', ''),
 (S('5-5'), 'C_IN2', 'MLCC X7R', '0.1µF 25V', 0, 1, 'U16 VIN 바로 옆', ''),
 (S('5-5'), 'C_O1', 'MLCC X7R 1206', '22µF 10V', 0, 2, '벅 출력', ''),
 (S('5-5'), 'FB_IN', '페라이트 비드', '저DCR, 정격 ≥ 1A', 0, 1, '+12V_ISO 쪽 분리', ''),
 (S('5-5'), 'FB_POST', '페라이트 비드', '600Ω@100MHz, 정격 ≥ 1A', 0, 1, '벅 리플 후단 필터', ''),
 (S('5-5'), 'C_POST', 'MLCC X7R', '22µF 10V', 0, 1, 'U11 입력', ''),
 (S('5-5'), 'U11', 'TI TLV76733DGNR', '3.3V 고정 1A LDO', 0, 1, '+3.3V_D (STM32H7, U14 VCC2), 손실 0.35W', ''),
 (S('5-5'), 'C (U11 출력)', 'MLCC X7R', '10µF', 0, 1, '', ''),
 (S('5-5'), 'C (U11 출력) 0.1', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-5'), 'FB_D', '페라이트 비드', '600Ω@100MHz', 0, 1, '+3.3V_DA 분기', ''),
 (S('5-5'), 'C (+3.3V_DA)', 'MLCC X7R', '10µF', 0, 1, '+3V3_DA 벌크', ''),
 (S('5-5'), 'FB_A', '페라이트 비드', '600Ω@100MHz', 0, 1, 'STM32H7 VDDA', ''),
 (S('5-5'), 'C (VDDA)', 'MLCC X7R', '1µF + 0.1µF', 0, 2, 'VDDA', ''),
 (S('5-5'), 'U_VREF', 'TI REF3030AIDBZR (SOT-23-3)', '3.0V 기준 ±0.2% 50ppm/°C', 0, 1, 'STM32H7 VREF+ (내장 ADC 감시용), +3V3_D에서 동작 (드롭아웃 최대 50mV)', 'Y'),

 (S('5'), 'FB1 (+5V_A)', '페라이트 비드', '600Ω@100MHz', 0, 1, '', ''),
 (S('5'), 'C (+5V_A)', 'MLCC X7R', '10µF', 0, 1, '', ''),
 (S('5'), 'C (+5V_A) 0.1', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5'), 'R_F3', '저항 0603', '10Ω 1% 0.1W', 1, 0, '채널별 +5V_A RC (DAC·INA181·INA188 아님)', ''),
 (S('5'), 'C (R_F3)', 'MLCC X7R', '10µF', 1, 0, '채널별 +5V_A RC', ''),
 (S('5'), 'R_F2', '저항 0603', '10Ω 1% 0.1W', 1, 0, '채널별 −3.3V_A', ''),
 (S('5'), 'C (R_F2)', 'MLCC X7R', '10µF', 1, 0, '', ''),
 (S('5-6'), 'U14', 'TI ISO7742F', '4채널 디지털 아이솔레이터 (정2/역2), 기본 출력 Low', 0, 1, '호스트 ↔ STM32H7, nFAULT 페일세이프', 'Y'),
 (S('5-6'), 'C (U14)', 'MLCC X7R', '0.1µF', 0, 2, 'VCC1·VCC2', ''),
 (S('5-6'), 'C (U14) 1µ', 'MLCC X7R', '1µF', 0, 2, 'VCC1·VCC2', ''),
 (S('5-6'), 'J_HOST', 'JST SM12B-GHS-TB', 'GH 1.25mm 12핀 직각 SMD, 잠금형', 0, 1, 'CMD±·RSP±·GND·TRIG±·FLT±·RST±·GND', ''),
 (S('5-6'), 'J_HOST 하우징', 'JST GHR-12V-S', 'GH 12핀 케이블 하우징', 0, 1, '케이블 쪽 (케이블 1개당)', ''),
 (S('5-6'), 'J_HOST 단자', 'JST SSHL-002T-P0.2', 'GH 크림프 단자 AWG 26–30', 0, 12, '케이블 쪽, 여유분 별도', ''),
 (S('5-6'), 'R_M', '저항 0603', '22Ω 1%', 0, 5, 'MCU 쪽 직렬', ''),
 (S('5-6'), 'U18', 'TI THVD1451', 'RS-485/422 전이중 트랜시버 3.3V', 0, 1, 'CMD 수신 / RSP 송신', ''),
 (S('5-6'), 'U19', 'TI THVD1451', 'RS-485/422 전이중 트랜시버 3.3V', 0, 1, 'TRIG 수신 / FLT 송신', ''),
 (S('5-6'), 'U20', 'TI THVD1450', 'RS-485 반이중 트랜시버 3.3V', 0, 1, 'RST 수신 전용 (DE=0, /RE=0, D=GND)', ''),
 (S('5-6'), 'C (U18–U20)', 'MLCC X7R', '0.1µF', 0, 3, 'VCC 바이패스', ''),
 (S('5-6'), 'C (U18–U20) 1µ', 'MLCC X7R', '1µF', 0, 1, '+3.3V_P 로컬', ''),
 (S('5-6'), 'D_TVS', 'Semtech SM712 (SOT-23)', '−7V/+12V 비대칭 TVS, 2선', 0, 5, '차동 쌍마다 1개, 커넥터 옆 PGND', ''),
 (S('5-6'), 'R_T', '저항 0805', '120Ω 1% 0.25W', 0, 3, 'CMD·TRIG·RST 수신 종단 (DNP 가능)', ''),
 (S('5-6'), 'U17', 'TI ISO7710', '단채널 디지털 아이솔레이터, 기본 출력 High', 0, 1, 'nRST 하드웨어 리셋 (핀 배치 확인)', 'Y'),
 (S('5-6'), 'C (U17)', 'MLCC X7R', '0.1µF', 0, 2, 'VCC1·VCC2', ''),
 (S('5-6'), 'D_RST', 'BAT54 (SOD-323)', '쇼트키 다이오드', 0, 1, 'NRST에 Low만 전달', ''),
 (S('5-6'), 'R_FLT', '저항 0603', '10kΩ', 0, 1, 'nFAULT 풀다운 (MCU 리셋 중 Low)', ''),
 (S('5-6'), 'C_NRST', 'MLCC X7R', '0.1µF', 0, 1, 'STM32H7 NRST (로컬, ST 권장)', ''),
 (S('5'), 'U15', 'TI TPS7A4901', '+3.3V_P (1차측 VCC1)', 0, 1, '', 'Y'),
 (S('5'), 'R_P', '저항 2512', '47Ω 1% 1W', 0, 1, 'U15 입력 직렬, 열 분산 (70mA에서 0.23W)', ''),
 (S('5'), 'R1 (U15)', '저항', '17.8kΩ 1%', 0, 1, 'VFB 확인 후 재계산', 'Y'),
 (S('5'), 'R2 (U15)', '저항', '10.0kΩ 1%', 0, 1, '', ''),
 (S('5'), 'C (U15)', 'MLCC X7R', '10µF', 0, 2, '입력·출력', ''),
 (S('5'), 'C (U15) 0.1', 'MLCC X7R', '0.1µF', 0, 2, '입력·출력', ''),
 (S('5'), 'C_Y', 'Y1/Y2 커패시터', '1nF (옵션)', 0, 1, '절연 요구 확인 후', 'Y'),
 (S('5'), 'MCU', '2차측 MCU', '미정', 0, 1, '품번 미정', 'Y'),

 (S('5-1'), 'F_IN', 'Littelfuse 0454004.MR', '4A 슬로우 블로, 2410', 0, 1, '', ''),
 (S('5-1'), 'Q1', 'AOS AOD4185', 'P-MOSFET −40V 15mΩ TO-252', 0, 1, 'AOS 정품, 대안 AO4407A', ''),
 (S('5-1'), 'D_Z', 'MMSZ5242B (또는 BZX84C12)', '12V 제너', 0, 1, '필수', ''),
 (S('5-1'), 'R_G', '저항', '47kΩ', 0, 1, '', ''),
 (S('5-1'), 'C_GS', 'MLCC X7R 25V', '100nF (선택)', 0, 1, '소프트 스타트', ''),
 (S('5-1'), 'D_IN', 'SMBJ15A', 'TVS 600W', 0, 1, 'Q1 뒤', ''),

 (S('5-2'), 'L_CM_IN', 'TDK ACM7060-301-2PL-TL01', '5A, 10mΩ, 300Ω@100MHz', 0, 1, '대안 Laird CM7060R501R-10', ''),
 (S('5-2'), 'C_B', '알루미늄 전해', '100µF 25V', 0, 1, '필수 (링잉 감쇠)', ''),
 (S('5-2'), 'L1', '차폐형 파워 인덕터', '10µH, Isat 4A 이상', 0, 1, '', ''),
 (S('5-2'), 'C1', 'MLCC X7R', '10µF 50V', 0, 2, '', ''),
 (S('5-2'), 'C2', 'MLCC X7R', '4.7µF 50V', 0, 1, '', ''),
 (S('5-2'), 'C2b', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-2'), 'U12', 'TRACO TEN 40-1212', '12V 3.3A 절연, 1.5kVDC', 0, 1, '후속 모델(TEN 40E/40N) 검토', 'Y'),
 (S('5-2'), 'C3', 'MLCC X7R', '10µF 25V', 0, 2, '', ''),
 (S('5-2'), 'C3b', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-2'), 'L2', '차폐형 파워 인덕터', '2.2µH, Isat 4A 이상', 0, 1, '', ''),
 (S('5-2'), 'C4', 'MLCC X7R', '22µF 25V', 0, 2, '', ''),
 (S('5-2'), 'L_CM_OUT', 'TDK ACM7060-301-2PL-TL01', '5A, 10mΩ, 300Ω@100MHz', 0, 1, '', ''),
 (S('5-2'), 'C5', '알루미늄 전해', '100µF 25V', 0, 1, '', ''),

 (S('5-3'), 'U9', 'TI TPS7A4901', '+9V_A 저잡음 LDO', 0, 1, 'EN = IN', ''),
 (S('5-3'), 'U10', 'TI TPS7A4901', '+5V_A 저잡음 LDO', 0, 1, 'EN = IN', ''),
 (S('5-3'), 'FB_IN', '페라이트 비드', '600Ω@100MHz, 200mA 이상', 0, 2, '', ''),
 (S('5-3'), 'C_IN', 'MLCC X7R', '10µF 25V', 0, 2, '', ''),
 (S('5-3'), 'C_IN2', 'MLCC X7R', '0.1µF', 0, 2, '', ''),
 (S('5-3'), 'C_NR', 'MLCC C0G', '10nF', 0, 2, '', ''),
 (S('5-3'), 'C_FF', 'MLCC C0G', '10nF', 0, 2, '', ''),
 (S('5-3'), 'R1 (U9)', '박막 저항', '65.3kΩ 0.1%', 0, 1, '≈ 8.99V, VFB 확인', 'Y'),
 (S('5-3'), 'R1 (U10)', '박막 저항', '31.6kΩ 0.1%', 0, 1, '≈ 4.97V, VFB 확인', 'Y'),
 (S('5-3'), 'R2', '박막 저항', '10.0kΩ 0.1%', 0, 2, '', ''),
 (S('5-3'), 'C_OUT', 'MLCC X7R', '10µF', 0, 2, '', ''),
 (S('5-3'), 'C_OUT2', 'MLCC X7R', '0.1µF', 0, 2, '', ''),
 (S('5-3'), 'R_F1', '저항 0603', '10Ω 1% 0.1W', 1, 0, '채널별 +9V_A 후단 RC', ''),
 (S('5-3'), 'C_F1', 'MLCC X7R', '22µF', 1, 0, '', ''),
 (S('5-3'), 'C_F2', 'MLCC X7R', '0.1µF', 1, 0, '', ''),

 (S('5-4'), 'FB1', '페라이트 비드', '600Ω@100MHz, 300mA 이상', 0, 1, '', ''),
 (S('5-4'), 'C1', 'MLCC X7R', '4.7µF 25V', 0, 1, '', ''),
 (S('5-4'), 'C2', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-4'), 'U13', 'Murata NMA1205SC', '±5V 1W 비안정화', 0, 1, '입력 +12V_ISO', 'Y'),
 (S('5-4'), 'C3', 'MLCC X7R', '1µF', 0, 1, '+5V(미사용) 출력', ''),
 (S('5-4'), 'R_DUMMY', '저항 0805', '470Ω', 0, 1, '+5V(미사용) 출력에 연결', ''),
 (S('5-4'), 'C4', 'MLCC X7R', '1µF', 0, 1, '−VOUT 핀 옆', ''),
 (S('5-4'), 'FB2', '페라이트 비드', '600Ω@100MHz, 200mA 이상', 0, 1, '', ''),
 (S('5-4'), 'C5', 'MLCC X7R', '10µF', 0, 1, '최대 용량성 부하 확인', 'Y'),
 (S('5-4'), 'C6', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('5-4'), 'U2', 'TI TPS7A3001', '−5V → −3.3V', 0, 1, '', ''),
 (S('5-4'), 'R_EN', '저항', '0Ω', 0, 1, 'EN = IN 점퍼', ''),
 (S('5-4'), 'C_NR', 'MLCC C0G', '10nF', 0, 1, 'NR 핀 확인', 'Y'),
 (S('5-4'), 'C_FF', 'MLCC C0G', '10nF', 0, 1, '', ''),
 (S('5-4'), 'R1', '박막 저항', '18.2kΩ 0.1%', 0, 1, '≈ −3.32V, VFB 확인', 'Y'),
 (S('5-4'), 'R2', '박막 저항', '10.0kΩ 0.1%', 0, 1, '', ''),
 (S('5-4'), 'C7', 'MLCC X7R', '10µF', 0, 1, '', ''),
 (S('5-4'), 'C7b', 'MLCC X7R', '0.1µF', 0, 1, '', ''),

 (S('5-7'), 'JH1', 'JST SM12B-GHS-TB', 'GH 1.25mm 12핀 직각 SMD', 0, 1, 'JST GH, 케이블 1:1', ''),
 (S('5-7'), 'UH1', 'TI THVD1451', 'RS-485/422 전이중 트랜시버', 0, 1, 'CMD 송신 / RSP 수신', ''),
 (S('5-7'), 'UH2', 'TI THVD1451', 'RS-485/422 전이중 트랜시버', 0, 1, 'TRIG 송신 / FLT 수신 (A·B 교차)', ''),
 (S('5-7'), 'UH3', 'TI THVD1450', 'RS-485 반이중 트랜시버', 0, 1, 'RST 송신 전용 (DE=1, /RE=1)', ''),
 (S('5-7'), 'C (UH1–UH3)', 'MLCC X7R', '0.1µF', 0, 3, 'VCC 바이패스', ''),
 (S('5-7'), 'C (UH) 10µ', 'MLCC X7R', '10µF', 0, 1, '+3.3V_H', ''),
 (S('5-7'), 'DH_TVS', 'Semtech SM712 (SOT-23)', '−7V/+12V 비대칭 TVS, 2선', 0, 5, '커넥터 옆', ''),
 (S('5-7'), 'RH_T', '저항 0805', '120Ω 1% 0.25W', 0, 2, 'RSP·FLT 수신 종단', ''),
 (S('5-7'), 'RH_TRG', '저항 0603', '10kΩ', 0, 1, 'TRIG 풀다운', ''),
 (S('5-7'), 'RH_RST', '저항 0603', '10kΩ', 0, 1, 'nRST 풀업', ''),

 (S('6'), 'F1', 'Littelfuse 0454005.MR', '5A 슬로우 블로, 2410', 0, 1, '', ''),
 (S('6'), 'D1', 'SMBJ6.0A', 'TVS 600W', 0, 1, '', ''),
 (S('6'), 'L_CM', 'TDK ACM7060-301-2PL-TL01', '또는 0Ω 점퍼 ×2', 0, 1, '초기에는 점퍼', ''),
 (S('6'), 'C0', '알루미늄 전해', '100µF 16V', 0, 1, '링잉 감쇠', ''),
 (S('6'), 'C1', 'MLCC X7R', '1µF 25V', 0, 1, '', ''),
 (S('6'), 'C1b', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('6'), 'U1', 'TI TPS25947', 'eFuse 5.5A, OVC 5.7V', 0, 1, '패키지·핀 확인', 'Y'),
 (S('6'), 'R_ILIM', '저항', '데이터시트 공식 (≈ 3.5–4A)', 0, 1, '값 미정', 'Y'),
 (S('6'), 'C2', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('6'), 'L1', '차폐형 파워 인덕터', '2.2µH, Isat 5A 이상, DCR 10mΩ 이하', 0, 1, '', ''),
 (S('6'), 'C3', 'MLCC X7R', '22µF 10V', 0, 2, '', ''),
 (S('6'), 'C4', '알루미늄 전해', '220µF 10V', 0, 1, '', ''),

 (S('7'), 'FB1', '페라이트 비드', '600Ω@100MHz, 1A 이상', 0, 1, '선택', ''),
 (S('7'), 'C1', 'MLCC X7R', '10µF 16V', 0, 1, '', ''),
 (S('7'), 'C2', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('7'), 'U1', 'TI TLV76733DGNR', '3.3V 고정 1A', 0, 1, 'EN = IN', ''),
 (S('7'), 'C3', 'MLCC X7R', '10µF 10V', 0, 1, '', ''),
 (S('7'), 'C4', 'MLCC X7R', '0.1µF', 0, 1, '', ''),
 (S('7'), 'FB2', '페라이트 비드', '600Ω@100MHz, 200mA 이상', 0, 1, '+3V3A 분리', ''),
 (S('7'), 'C_VDD', 'MLCC X7R', '100nF (VDD 핀마다)', 0, None, 'VDD 핀 수를 공용 수량에 입력', 'Y'),
 (S('7'), 'C_BULK', 'MLCC X7R', '4.7µF', 0, 1, '', ''),
 (S('7'), 'C_VDDA/VREF', 'MLCC X7R', '1µF', 0, 2, 'VDDA, VREF+', ''),
 (S('7'), 'C_VDDA/VREF 0.1', 'MLCC X7R', '100nF', 0, 2, 'VDDA, VREF+', ''),
 (S('7'), 'C_VBAT', 'MLCC X7R', '100nF', 0, 1, '', ''),
 (S('7'), 'C_USB', 'MLCC X7R', '1µF', 0, 1, 'VDD33USB', ''),
 (S('7'), 'C_USB 0.1', 'MLCC X7R', '100nF', 0, 1, 'VDD33USB', ''),
 (S('7'), 'C_VCAP', 'MLCC 저 ESR', '데이터시트 지정값', 0, None, '모델별 수량 입력', 'Y'),
 (S('7'), 'C_NRST', 'MLCC X7R', '100nF', 0, 1, '', ''),
 (S('7'), 'R_BOOT0', '저항', '10kΩ', 0, 1, '풀다운', ''),
 (S('7'), 'U2', 'ST STM32H7', '품번 미정', 0, 1, '', 'Y'),
]

HOST = '시트 5-7'
host_items = [it for it in items if it[0] == HOST]
items = [it for it in items if it[0] != HOST]

wb = Workbook()
ws = wb.active
ws.title = 'BOM'
F = 'Arial'
base = Font(name=F, size=10)
bold = Font(name=F, size=10, bold=True)
hdr_font = Font(name=F, size=10, bold=True, color='FFFFFF')
blue = Font(name=F, size=10, color='0000FF')
yellow = PatternFill('solid', fgColor='FFFF00')
hdr_fill = PatternFill('solid', fgColor='1F5FBF')
grp_fill = PatternFill('solid', fgColor='E8EEF6')
tot_fill = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='C8D0DA')
border = Border(left=thin, right=thin, top=thin, bottom=thin)

ws['A1'] = '8채널 정밀 출력 보드 BOM — MCP3564R 2개 (차동 4쌍 ×2) 검토안'
ws['A1'].font = Font(name=F, size=14, bold=True)
ws['A2'] = '채널 수'; ws['B2'] = 8
ws['A3'] = '생산 보드 수'; ws['B3'] = 1
ws['A4'] = '통화'; ws['B4'] = 'USD'
for c in ('A2', 'A3', 'A4'):
    ws[c].font = bold
for c in ('B2', 'B3', 'B4'):
    ws[c].font = blue; ws[c].fill = yellow; ws[c].border = border
ws['D2'] = '범례: 노란 칸(파란 글씨)은 입력 칸입니다. 채널 수, 생산 보드 수, 단가, 그리고 수량이 비어 있는 행(VDD 핀 수, VCAP 개수)을 입력하세요.'
ws['D3'] = '입력 예: 단가 칸에 0.85 를 넣으면 금액 = 주문 수량 × 0.85 로 계산됩니다. 확인 = Y 는 데이터시트로 값을 확정해야 하는 행입니다.'
ws['D4'] = '출처: 설계 대화에서 확정한 부품 (시트 번호는 회로도·BOM 페이지의 시트 1–7). 기호는 시트 안에서만 고유하므로 PCB 설계 시 재지정.'
for c in ('D2', 'D3', 'D4'):
    ws[c].font = Font(name=F, size=9, italic=True, color='5B6878')

headers = ['No', '시트', '기호', '부품 / 품번', '값 · 사양', '채널당 수량', '공용 수량', '보드당 수량', '주문 수량', '단가', '금액', '비고', '확인']
HR = 6
for i, h in enumerate(headers, 1):
    c = ws.cell(row=HR, column=i, value=h)
    c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

r = HR + 1
first = r
prev = None
for n, (sh, ref, part, val, pc, cm, note, chk) in enumerate(items, 1):
    ws.cell(row=r, column=1, value=n)
    ws.cell(row=r, column=2, value=sh)
    ws.cell(row=r, column=3, value=ref)
    ws.cell(row=r, column=4, value=part)
    ws.cell(row=r, column=5, value=val)
    ws.cell(row=r, column=6, value=pc)
    cc = ws.cell(row=r, column=7, value=cm)
    ws.cell(row=r, column=8, value=f'=F{r}*$B$2+G{r}')
    ws.cell(row=r, column=9, value=f'=H{r}*$B$3')
    pr = ws.cell(row=r, column=10)
    ws.cell(row=r, column=11, value=f'=I{r}*J{r}')
    ws.cell(row=r, column=12, value=note)
    ws.cell(row=r, column=13, value=chk)
    for col in range(1, 14):
        c = ws.cell(row=r, column=col)
        c.font = base; c.border = border
        c.alignment = Alignment(vertical='center', wrap_text=col in (4, 5, 12))
    for col in (6, 7):
        ws.cell(row=r, column=col).font = blue
    pr.fill = yellow; pr.font = blue
    if cm is None:
        cc.fill = yellow
    for col in (1, 6, 7, 8, 9, 13):
        ws.cell(row=r, column=col).alignment = Alignment(horizontal='center', vertical='center')
    for col in (6, 7, 8, 9):
        ws.cell(row=r, column=col).number_format = '0'
    pr.number_format = '#,##0.000'
    ws.cell(row=r, column=11).number_format = '#,##0.00;(#,##0.00);-'
    if sh != prev:
        ws.cell(row=r, column=2).font = bold
    prev = sh
    r += 1
last = r - 1

ws.cell(row=r, column=1, value='합계')
ws.cell(row=r, column=8, value=f'=SUM(H{first}:H{last})')
ws.cell(row=r, column=9, value=f'=SUM(I{first}:I{last})')
ws.cell(row=r, column=11, value=f'=SUM(K{first}:K{last})')
for col in range(1, 14):
    c = ws.cell(row=r, column=col)
    c.font = bold; c.fill = tot_fill; c.border = border
for col in (8, 9):
    ws.cell(row=r, column=col).number_format = '0'
    ws.cell(row=r, column=col).alignment = Alignment(horizontal='center')
ws.cell(row=r, column=11).number_format = '#,##0.00;(#,##0.00);-'
total_row = r

widths = [5, 9, 16, 30, 30, 10, 10, 10, 10, 10, 12, 32, 6]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.row_dimensions[HR].height = 30
ws.freeze_panes = f'A{HR+1}'
ws.auto_filter.ref = f'A{HR}:M{last}'
ws['B2'].comment = Comment('채널 수. 채널당 수량 × 채널 수 + 공용 수량 = 보드당 수량', 'BOM')
ws['B3'].comment = Comment('생산할 보드 수. 주문 수량 = 보드당 수량 × 생산 보드 수', 'BOM')

# Host board sheet
hs = wb.create_sheet('호스트 보드 BOM')
hs['A1'] = '호스트 보드 BOM (RS-485 상대 회로, 시트 5-7)'
hs['A1'].font = Font(name=F, size=14, bold=True)
hs['A2'] = '생산 보드 수'; hs['B2'] = 1
hs['A3'] = '통화'; hs['B3'] = 'USD'
for c in ('A2', 'A3'):
    hs[c].font = bold
for c in ('B2', 'B3'):
    hs[c].font = blue; hs[c].fill = yellow; hs[c].border = border
hs['D2'] = '정밀 출력 보드(BOM 시트)와 별개인 호스트 쪽 PCB 부품입니다. 노란 칸(파란 글씨)은 입력 칸입니다.'
hs['D3'] = '보통 정밀 출력 보드 1장당 호스트 보드 1장입니다. 케이블 쪽 하우징·단자는 BOM 시트의 J_HOST 항목을 보세요.'
for c in ('D2', 'D3'):
    hs[c].font = Font(name=F, size=9, italic=True, color='5B6878')
h_headers = ['No', '시트', '기호', '부품 / 품번', '값 · 사양', '보드당 수량', '주문 수량', '단가', '금액', '비고', '확인']
for i, h in enumerate(h_headers, 1):
    c = hs.cell(row=HR, column=i, value=h)
    c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
r = HR + 1
hfirst = r
for n, (sh, ref, part, val, pc, cm, note, chk) in enumerate(host_items, 1):
    vals = [n, sh, ref, part, val, cm, f'=F{r}*$B$2', None, f'=G{r}*H{r}', note, chk]
    for col, v in enumerate(vals, 1):
        c = hs.cell(row=r, column=col, value=v)
        c.font = base; c.border = border
        c.alignment = Alignment(vertical='center', wrap_text=col in (4, 5, 10))
    hs.cell(row=r, column=6).font = blue
    pr = hs.cell(row=r, column=8); pr.fill = yellow; pr.font = blue; pr.number_format = '#,##0.000'
    for col in (1, 6, 7, 11):
        hs.cell(row=r, column=col).alignment = Alignment(horizontal='center', vertical='center')
    for col in (6, 7):
        hs.cell(row=r, column=col).number_format = '0'
    hs.cell(row=r, column=9).number_format = '#,##0.00;(#,##0.00);-'
    r += 1
hlast = r - 1
hs.cell(row=r, column=1, value='합계')
hs.cell(row=r, column=6, value=f'=SUM(F{hfirst}:F{hlast})')
hs.cell(row=r, column=7, value=f'=SUM(G{hfirst}:G{hlast})')
hs.cell(row=r, column=9, value=f'=SUM(I{hfirst}:I{hlast})')
for col in range(1, 12):
    c = hs.cell(row=r, column=col); c.font = bold; c.fill = tot_fill; c.border = border
for col in (6, 7):
    hs.cell(row=r, column=col).number_format = '0'
    hs.cell(row=r, column=col).alignment = Alignment(horizontal='center')
hs.cell(row=r, column=9).number_format = '#,##0.00;(#,##0.00);-'
htotal = r
for i, w in enumerate([5, 9, 14, 30, 30, 10, 10, 10, 12, 36, 6], 1):
    hs.column_dimensions[get_column_letter(i)].width = w
hs.row_dimensions[HR].height = 30
hs.freeze_panes = f'A{HR+1}'
hs.auto_filter.ref = f'A{HR}:K{hlast}'
hs['B2'].comment = Comment('생산할 호스트 보드 수. 주문 수량 = 보드당 수량 × 이 값', 'BOM')

# Summary sheet
sm = wb.create_sheet('시트별 요약')
sm['A1'] = '시트별 요약'; sm['A1'].font = Font(name=F, size=14, bold=True)
names = {
 '시트 1': 'DAC와 정밀 루프', '시트 1-1': '기준전압과 버퍼', '시트 2': '정밀 전류 제한', '시트 3': '출력 버퍼와 보호', '시트 3-1': '4선식 Sense 입력부', '시트 3-2': '정밀 리드백 ADC', '시트 4': '+9V 채널별 LDO',
 '시트 5': '전원 분배', '시트 5-1': '+12V 입력 보호', '시트 5-2': '절연 모듈과 필터', '시트 5-3': '+9V_A/+5V_A 저잡음 LDO',
 '시트 5-4': '음전원', '시트 5-5': '2차측 3.3V 전원', '시트 5-6': '호스트 절연 인터페이스', '시트 6': '+5V 3A 입력 보호', '시트 7': 'STM32H7 3.3V 전원'}
sh_hdr = ['시트', '내용', '품목 수', '보드당 수량', '주문 수량', '금액', '확인 필요 행']
for i, h in enumerate(sh_hdr, 1):
    c = sm.cell(row=3, column=i, value=h)
    c.font = hdr_font; c.fill = hdr_fill; c.border = border
    c.alignment = Alignment(horizontal='center')
rr = 4
for key, desc in names.items():
    sm.cell(row=rr, column=1, value=key)
    sm.cell(row=rr, column=2, value=desc)
    sm.cell(row=rr, column=3, value=f'=COUNTIFS(BOM!$B${first}:$B${last},A{rr})')
    sm.cell(row=rr, column=4, value=f'=SUMIFS(BOM!$H${first}:$H${last},BOM!$B${first}:$B${last},A{rr})')
    sm.cell(row=rr, column=5, value=f'=SUMIFS(BOM!$I${first}:$I${last},BOM!$B${first}:$B${last},A{rr})')
    sm.cell(row=rr, column=6, value=f'=SUMIFS(BOM!$K${first}:$K${last},BOM!$B${first}:$B${last},A{rr})')
    sm.cell(row=rr, column=7, value=f'=COUNTIFS(BOM!$B${first}:$B${last},A{rr},BOM!$M${first}:$M${last},"Y")')
    for col in range(1, 8):
        c = sm.cell(row=rr, column=col); c.font = base; c.border = border
    for col in (3, 4, 5, 7):
        sm.cell(row=rr, column=col).number_format = '0'
        sm.cell(row=rr, column=col).alignment = Alignment(horizontal='center')
    for col in (3, 4, 5, 6, 7):
        sm.cell(row=rr, column=col).font = Font(name=F, size=10, color='008000')
    sm.cell(row=rr, column=6).number_format = '#,##0.00;(#,##0.00);-'
    rr += 1
sm.cell(row=rr, column=1, value='합계')
for col, L in ((3, 'C'), (4, 'D'), (5, 'E'), (6, 'F'), (7, 'G')):
    sm.cell(row=rr, column=col, value=f'=SUM({L}4:{L}{rr-1})')
for col in range(1, 8):
    c = sm.cell(row=rr, column=col); c.font = bold; c.fill = tot_fill; c.border = border
for col in (3, 4, 5, 7):
    sm.cell(row=rr, column=col).number_format = '0'
    sm.cell(row=rr, column=col).alignment = Alignment(horizontal='center')
sm.cell(row=rr, column=6).number_format = '#,##0.00;(#,##0.00);-'
hr_ = rr + 2
sm.cell(row=hr_, column=1, value='별도 보드')
sm.cell(row=hr_, column=2, value='호스트 쪽 RS-485 (시트 5-7)')
sm.cell(row=hr_, column=3, value=f"=COUNTA('호스트 보드 BOM'!C{hfirst}:C{hlast})")
sm.cell(row=hr_, column=4, value=f"='호스트 보드 BOM'!F{htotal}")
sm.cell(row=hr_, column=5, value=f"='호스트 보드 BOM'!G{htotal}")
sm.cell(row=hr_, column=6, value=f"='호스트 보드 BOM'!I{htotal}")
sm.cell(row=hr_, column=7, value=f"=COUNTIFS('호스트 보드 BOM'!K{hfirst}:K{hlast},\"Y\")")
for col in range(1, 8):
    c = sm.cell(row=hr_, column=col); c.font = base; c.border = border
for col in (3, 4, 5, 6, 7):
    sm.cell(row=hr_, column=col).font = Font(name=F, size=10, color='008000')
for col in (3, 4, 5, 7):
    sm.cell(row=hr_, column=col).number_format = '0'
    sm.cell(row=hr_, column=col).alignment = Alignment(horizontal='center')
sm.cell(row=hr_, column=6).number_format = '#,##0.00;(#,##0.00);-'
rr = hr_
sm.cell(row=rr + 2, column=1, value='초록 글씨는 BOM 시트를 참조하는 수식입니다. 금액은 BOM 시트에 단가를 입력하면 채워집니다.').font = Font(name=F, size=9, italic=True, color='5B6878')
for i, w in enumerate([10, 26, 9, 12, 11, 12, 13], 1):
    sm.column_dimensions[get_column_letter(i)].width = w

wb.save('m3564/정밀출력보드_BOM_MCP3564R.xlsx')
print('rows', last - first + 1, 'total_row', total_row, 'host', hlast - hfirst + 1)

import html as _h
rows = []
prev = None
for (sh, ref, part, val, pc, cm, note, chk) in items:
    if sh != prev:
        rows.append(f'          <tr class="grp"><td colspan="6">{sh} · {names.get(sh, "")}</td></tr>')
        prev = sh
    qty = '입력' if cm is None else str(pc * 8 + cm)
    flag = ' (확인)' if chk == 'Y' else ''
    rows.append(f'          <tr><td>{sh.replace("시트 ", "")}</td><td class="ref">{_h.escape(ref)}</td><td>{_h.escape(part)}</td><td>{_h.escape(val)}</td><td class="num">{qty}</td><td>{_h.escape(note)}{flag}</td></tr>')
open('m3564/pkg/bom_rows.html', 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
hrows = []
for (sh, ref, part, val, pc, cm, note, chk) in host_items:
    flag = ' (확인)' if chk == 'Y' else ''
    hrows.append(f'          <tr><td>5-7</td><td class="ref">{_h.escape(ref)}</td><td>{_h.escape(part)}</td><td>{_h.escape(val)}</td><td class="num">{cm}</td><td>{_h.escape(note)}{flag}</td></tr>')
open('m3564/pkg/bom_host_rows.html', 'w', encoding='utf-8').write('\n'.join(hrows) + '\n')
print('host rows', len(hrows))
print('html rows', len(rows))
