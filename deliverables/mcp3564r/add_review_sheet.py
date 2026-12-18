"""Adds the 'MCP3564R 검토' sheet to the generated BOM (run after make_bom_mcp3564r.py)."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
F = '정밀출력보드_BOM_MCP3564R.xlsx'
wb = openpyxl.load_workbook(F)
if 'MCP3564R 검토' in wb.sheetnames: del wb['MCP3564R 검토']
ws = wb.create_sheet('MCP3564R 검토', 1)
H = Font(bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1240E0')
rows = [
 ('T', 'MCP3564R 2개 검토 (입력 8개 = 차동 4쌍, 채널마다 입력 2개를 전압 측정에만 사용)'),
 ('', '이 시트는 검토안입니다. BOM 시트의 시트 3-2 행이 이 안으로 작성되어 있습니다. 값은 Microchip MCP3561/2/4R 데이터시트 DS20006391C 기준입니다.'),
 ('', ''),
 ('H', '항목', 'MCP3465RT ×8 (채널마다)', 'MCP3564R ×2 (4채널씩)', 'ADS1258 ×1 (현재 설계)'),
 ('', 'ADC 비트 수', '16비트', '24비트', '24비트'),
 ('', '채널당 입력', 'CH0/CH1 차동 1쌍', '차동 1쌍 (칩당 4쌍)', '차동 1쌍 (16입력 = 8쌍)'),
 ('', '부하 전압 잡음 (×2)', '1 LSB 183 µV가 지배', 'OSR 4096: 6.0 µVrms, 16회 평균 1.5 µVrms', '약 6 µVrms (1.8 kSPS)'),
 ('', '여러 번 읽어 평균', '효과 없음', '효과 있음', '효과 있음'),
 ('', 'DAC 자체 보정 (DAC 1 LSB 76 µV)', '불가', '가능', '가능'),
 ('', '변환 방식', '채널마다 연속 (동시)', '칩마다 4쌍 SCAN 순차', '8쌍 순차'),
 ('', '채널당 갱신 속도', '변환 속도 그대로', '약 30 Hz (OSR 4096, AZ_MUX, 내부 클록 ±30 %)', '설정에 따름'),
 ('', 'CS 선', '8개 (74LVC138 디코더)', '2개 (MCU GPIO 직접)', '1개'),
 ('', '버퍼', '채널마다 OPA2333', '채널마다 OPA2333 (MUXOUT 없음, 입력 260 kΩ)', 'MUXOUT 뒤 OPA388 2개'),
 ('', '클록', '내부', '내부 RC (CLK_SEL = 10, ±30 %)', '32.768 kHz 수정 + PLL'),
 ('', '패키지', 'UQFN-12 2×2', 'TSSOP-20', 'VQFN-48'),
 ('', '전류 측정용 남는 입력', '없음', '없음 (8입력 모두 사용)', '없음'),
 ('', 'ADC 칩 값 (검색)', '8 × $1.34–1.96 ≈ $11–16', '2 × 약 $4.1 ≈ $8–10', '단가 미확인'),
 ('', '판정', '정확도 부족, 칩 수 많음', '권장: 더 싸고 정확', '기준 설계'),
 ('', ''),
 ('H', 'MCP3564R 오차 (데이터시트, 이득 ×1, 부하 전압 기준 ×2)', '값', '처리', ''),
 ('', '오프셋 (AZ_MUX = 1)', '±(0.05 + 0.8) µV → ±1.7 µV, 드리프트 4 typ / 16 max nV/°C', '무시', ''),
 ('', '이득 오차', '±3 %', '채널마다 2점 교정', ''),
 ('', '이득 드리프트', '0.5 typ / 2 max ppm/°C → 20 °C에 5 V 기준 0.05–0.2 mV', '남음', ''),
 ('', 'INL', '±7 ppm FSR (FSR 6 V) → ±42 µV → 부하 ±84 µV', '남음 (다점 교정으로 줄일 수 있음)', ''),
 ('', '잡음 (OSR 4096)', '2.98 µVrms (VREF 3.3 V 표) → 부하 6.0 µVrms', '평균', ''),
 ('', 'REF5030 드리프트', '3 ppm/°C × 20 °C → 0.3 mV', '남음 (가장 큼)', ''),
 ('', ''),
 ('H', '레지스터 설정 (두 칩 같음)', '값', '내용', ''),
 ('', 'CONFIG1 (0x2)', '0x1C', 'PRE = 1, OSR = 4096', ''),
 ('', 'CONFIG2 (0x3)', '0x8F', 'BOOST ×1, GAIN ×1, AZ_MUX = 1', ''),
 ('', 'CONFIG3 (0x4)', '0xF0', 'CONV_MODE = 11 (연속 SCAN), DATA_FORMAT = 11 (CH_ID 포함 32비트)', ''),
 ('', 'IRQ (0x5)', '0x06', 'IRQ_MODE = 01 (IRQ, 비활성 High 푸시풀), EN_FASTCMD = 1, EN_STP = 0', ''),
 ('', 'SCAN (0x7)', '0x600F00', 'DLY = 011 (32 DMCLK), 차동 A–D (CH0−1, CH2−3, CH4−5, CH6−7)', ''),
 ('', 'TIMER (0x8)', '0x000000', 'SCAN 주기 사이 지연 없음', ''),
 ('', 'CONFIG0 (0x1, 마지막)', '0x63', 'VREF_SEL = 0 (외부), CLK_SEL = 10 (내부 RC), ADC_MODE = 11 (변환 시작)', ''),
 ('', ''),
 ('H', '가격 (검색 결과, 참고)', '값', '비고', ''),
 ('', 'MCP3564R-E/ST (TSSOP-20)', '$4.12', 'Octopart', ''),
 ('', 'MCP3564RT-E/NC (UQFN-20)', '£4.06', 'DigiKey UK', ''),
 ('', ''),
 ('H', 'MCP3465RT안에서 바뀌는 부품', '처리', '', ''),
 ('', 'U_ADC1–8 MCP3465RT ×8', '삭제 → U_ADCA/U_ADCB MCP3564R-E/ST ×2', '', ''),
 ('', 'U_CSD SN74LVC138A, C_CSD', '삭제 (CS 2개는 MCU GPIO)', '', ''),
 ('', 'C_AV/C_DV/C_RF ×24, C_AVB ×8', 'ADC 2개분으로 줄임 (0.1 µF ×6, 1 µF ×2, 10 µF ×4)', '', ''),
 ('', '—', '추가: R_MCLKA/B 10 kΩ (MCLK 풀다운)', '', ''),
 ('', 'U_BUF1–8, R_AP/R_AN, C_AD, RN_RB, REF5030, RB_BIAS, LDO', '유지', '', ''),
 ('', ''),
 ('H', '남은 확인', '', '', ''),
 ('', 'REF5030 등급(A/B)별 온도계수와 허용 출력 용량 (REFIN+ 두 개에 10 µF씩 추가)', '', '', ''),
 ('', '내부 RC 클록 ±30 %: 50/60 Hz 제거가 필요하면 4.9152 MHz 외부 클록(CLK_SEL = 00)으로', '', '', ''),
 ('', '가격·납기', '', '', ''),
]
r = 1
for row in rows:
    kind, vals = row[0], row[1:]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(r, c, v); cell.alignment = Alignment(wrap_text=True, vertical='top')
        if kind == 'H': cell.font = H; cell.fill = HF
        if kind == 'T': cell.font = Font(bold=True, size=14)
    r += 1
for col, w in zip('ABCD', (40, 32, 36, 30)): ws.column_dimensions[col].width = w
wb.save(F); print('sheets', wb.sheetnames, 'rows', r - 1)
