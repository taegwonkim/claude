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
 ('', '이 시트는 검토안입니다. BOM 시트의 시트 3-2 행이 이 안으로 작성되어 있습니다. MCP3564R 데이터시트를 읽지 못해 핀 번호·잡음·SCAN 지연·내부 기준 끄기 설정은 확인 필요입니다.'),
 ('', ''),
 ('H', '항목', 'MCP3465RT ×8 (채널마다)', 'MCP3564R ×2 (4채널씩)', 'ADS1258 ×1 (현재 설계)'),
 ('', 'ADC 비트 수', '16비트', '24비트', '24비트'),
 ('', '채널당 입력', 'CH0/CH1 차동 1쌍', '차동 1쌍 (칩당 4쌍)', '차동 1쌍 (16입력 = 8쌍)'),
 ('', '부하 전압 1 LSB (±3.0 V, ×2)', '183 µV', '0.72 µV (잡음이 지배)', '약 0.5 µV'),
 ('', '여러 번 읽어 평균', '효과 없음', '효과 있음', '효과 있음'),
 ('', 'DAC 자체 보정 (DAC 1 LSB 76 µV)', '불가', '가능', '가능'),
 ('', '변환 방식', '채널마다 연속 (동시)', '칩마다 4쌍을 SCAN으로 순차', '8쌍 순차'),
 ('', '채널당 갱신 속도', '변환 속도 그대로', '약 1/4 (SCAN 지연 포함)', '약 1/8'),
 ('', 'CS 선', '8개 (74LVC138 디코더)', '2개 (MCU GPIO 직접)', '1개'),
 ('', '버퍼', '채널마다 OPA2333', '채널마다 OPA2333 (MUXOUT 없음)', 'MUXOUT 뒤 OPA388 2개'),
 ('', '클록', '내부', '내부', '32.768 kHz 수정 + PLL'),
 ('', '패키지', 'UQFN-12 2×2', 'TSSOP-20 (UQFN-20 3×3도 있음)', 'VQFN-48'),
 ('', '전류 측정용 남는 입력', '없음 (방식 2를 쓰면 가능)', '없음 (8입력 모두 사용)', '없음'),
 ('', 'ADC 칩 값 (검색)', '8 × $1.34–1.96 ≈ $11–16', '2 × 약 $4.1 ≈ $8–10', '단가 미확인'),
 ('', '판정', '정확도 부족, 칩 수 많음', '권장: 더 싸고 정확', '기준 설계'),
 ('', ''),
 ('H', '가격 (검색 결과, 참고)', '값', '비고', ''),
 ('', 'MCP3564R-E/ST (TSSOP-20)', '$4.12', 'Octopart', ''),
 ('', 'MCP3564RT-E/NC (UQFN-20)', '£4.06', 'DigiKey UK', ''),
 ('', ''),
 ('H', 'MCP3465RT안에서 바뀌는 부품', '처리', '', ''),
 ('', 'U_ADC1–8 MCP3465RT ×8', '삭제 → U_ADCA/U_ADCB MCP3564R-E/ST ×2', '', ''),
 ('', 'U_CSD SN74LVC138A, C_CSD', '삭제 (CS 2개는 MCU GPIO)', '', ''),
 ('', 'C_AV/C_DV/C_RF ×24, C_AVB ×8', 'ADC 2개분으로 줄임 (0.1 µF ×6, 1 µF ×2)', '', ''),
 ('', '—', '추가: R_IRQA/B 10 kΩ (IRQ 풀업)', '', ''),
 ('', 'U_BUF1–8, R_AP/R_AN, C_AD, RN_RB, REF5030, RB_BIAS, LDO', '유지', '', ''),
 ('', ''),
 ('H', '확인 필요 (MCP3564R 데이터시트)', '', '', ''),
 ('', '핀 번호 (TSSOP-20)', 'KiCad 미작성 이유', '', ''),
 ('', '내부 기준 끄기와 REFIN+/OUT에 외부 기준 넣는 설정', '', '', ''),
 ('', 'MUX 차동 쌍 선택값, SCAN 채널 선택·지연(DELAY) 설정', '', '', ''),
 ('', '이득 ×1, OSR별 잡음과 데이터율', '평균 횟수·갱신 속도 결정', '', ''),
 ('', 'IRQ 출력 형식 (오픈드레인/푸시풀), MCLK 핀 처리', '', '', ''),
 ('', '입력 범위·절대 최대값, 권장 입력 RC', '', '', ''),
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
