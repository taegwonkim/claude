"""Adds the 'MCP3465RT 검토' sheet to the generated BOM (run after make_bom_mcp3465rt.py)."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
F = '정밀출력보드_BOM_MCP3465RT.xlsx'
wb = openpyxl.load_workbook(F)
if 'MCP3465RT 검토' in wb.sheetnames: del wb['MCP3465RT 검토']
ws = wb.create_sheet('MCP3465RT 검토', 1)
H = Font(bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1240E0'); B = Font(bold=True)
rows = [
 ('T', 'MCP3465RT 채널별 ADC 검토 (ADS1258 1개 → MCP3465RT 8개)'),
 ('', '이 시트는 검토안입니다. BOM 시트의 시트 3-2 행은 방식 1(차동, 기본)으로 작성했습니다. MCP3465R 데이터시트를 읽지 못해 핀 번호·입력 임피던스·절대 최대값은 확인 필요입니다.'),
 ('', ''),
 ('H', '항목', 'ADS1258 (현재 설계)', 'MCP3465RT ×8 방식 1: 차동', 'MCP3465RT ×8 방식 2: 단일종단 V+I'),
 ('', '측정하는 것', 'S+ − S− (8채널 MUX 순차)', 'CH0−CH1 = (S+ − S−)/2 · 채널마다 연속', 'CH0−AGND = S+/2, CH1−AGND = I_MON (교대)'),
 ('', '분해능 (부하 전압 기준 1 LSB)', '약 0.25 µV급 (24비트)', '183 µV (16비트, ±3.0 V, ×2)', '183 µV (양의 절반만 사용)'),
 ('', 'S− (F− 리드 전압강하) 영향', '제거됨', '제거됨', '그대로 오차: I × R_F− (0.2 A × 50 mΩ = 10 mV)'),
 ('', '전류 측정', 'MCU 내부 ADC (I_MON)', 'MCU 내부 ADC (I_MON) 그대로', 'MCP3465RT CH1: 1 LSB = 9.2 µA, FS 300 mA'),
 ('', '1 mV 확인 가능 여부', '가능', '가능 (교정 후 ±0.2–0.5 mV 예상)', '어려움 (F− 강하 보정 잔차 약 0.8 mV/20 °C)'),
 ('', 'RB_BIAS 1.2 V 회로', '필요 (2.048 V)', '필요 (U_BIAS·R_BS1/2·C_BIAS)', '불필요 (분압기 하단을 AGND로)'),
 ('', '채널당 추가 부품', '—', 'MCP3465RT, OPA2333, R 2, C 6', 'MCP3465RT, OPA2333, R 2, C 7 (C_AD2 추가)'),
 ('', '판정', '기준', '권장 (전압 정확도 유지)', '전류를 MCP로 읽어야 할 때만'),
 ('', ''),
 ('H', '가격 (검색 결과, 참고)', '값', '비고', ''),
 ('', 'MCP3465RT 1개', '£1.78 (1개) / £1.34 (100개)', 'DigiKey UK 검색 결과', ''),
 ('', 'MCP3465RT 1개 (다른 판매처)', '약 $1.96', '검색 결과', ''),
 ('', 'MCP3465RT 8개', '약 $11–16', 'ADC 칩만. 버퍼 8개·REF5030·LDO·디코더가 더해져 ADS1258 대비 절감 폭은 작음', ''),
 ('', 'ADS1258·OPA388·REF5040 등', '단가 미확인', 'BOM 시트 단가 칸에 입력하면 합계 비교 가능', ''),
 ('', ''),
 ('H', 'ADS1258 설계에서 빠지거나 바뀌는 부품', '처리', '', ''),
 ('', 'U1301 ADS1258IRTCR', '삭제 → U_ADC1–8 MCP3465RT', '', ''),
 ('', 'MUXOUT 버퍼 OPA388 ×2, 49.9 Ω·10 nF', '삭제 → 채널마다 OPA2333 + 100 Ω·10 nF', '', ''),
 ('', '32.768 kHz 수정·4.7 pF ×2·PLLCAP 22 nF', '삭제 (MCP3465R 내부 클록)', '', ''),
 ('', 'REF5040 (4.096 V)', 'REF5030 (3.0 V)로 변경', '', ''),
 ('', 'RB_BIAS 2.048 V', '1.2 V로 변경 (방식 1) / 삭제 (방식 2)', '', ''),
 ('', '—', '추가: TLV76733 (+3V3_ADC), SN74LVC138A (CS 8개)', '', ''),
 ('', ''),
 ('H', '확인 필요 (데이터시트)', '', '', ''),
 ('', 'MCP3465R 핀 번호 (UQFN-12)', 'KiCad 미작성 이유', '', ''),
 ('', 'MUX 레지스터의 VIN+/VIN− 선택값 (CH0, CH1, AGND)', '방식 1·2 모두', '', ''),
 ('', '입력 범위·절대 최대값 (AGND−0.1 V ~ AVDD+0.1 V 추정)', '', '', ''),
 ('', 'REFIN+ 외부 기준 사용 시 설정 비트, 기준 입력 범위', '', '', ''),
 ('', 'SCAN 모드 채널 전환 지연', '방식 2', '', ''),
 ('', 'INA181A1 오프셋·게인 오차', '방식 2 전류 정확도를 지배', '', ''),
]
r = 1
for row in rows:
    kind, vals = row[0], row[1:]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(r, c, v); cell.alignment = Alignment(wrap_text=True, vertical='top')
        if kind == 'H': cell.font = H; cell.fill = HF
        if kind == 'T': cell.font = Font(bold=True, size=14)
    r += 1
for col, w in zip('ABCD', (38, 34, 40, 42)): ws.column_dimensions[col].width = w
wb.save(F); print('sheets', wb.sheetnames, 'rows', r - 1)
