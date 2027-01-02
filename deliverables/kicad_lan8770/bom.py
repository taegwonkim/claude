"""회로도 부품 목록에서 BOM(xlsx, csv)을 만든다. gen_lan8770_board.py가 부른다."""
import csv, os, re
R6='0603, 1 %, 0.1 W'; C1='0603, 50 V, X7R'
# (분류, 값): (사양, 품번 예시). 품번 예시가 '-'면 사양에 맞는 아무 제품이나 쓴다.
S={
'STM32H743VIT6':('MCU, LQFP-100, Flash 2 MB','STMicroelectronics STM32H743VIT6'),
'FT232RL':('USB-UART 변환, SSOP-28','FTDI FT232RL'),
'TCAN337GDR':('CAN FD 트랜시버 3.3 V, 5 Mbps, SOIC-8','TI TCAN337GDR'),
'1812CAN-104':('CAN 공통 모드 초크 100 µH, 1812','Coilcraft 1812CAN-104NRC'),
'AZ1117CH-3.3':('3.3 V LDO, 1 A, SOT-223','Diodes AZ1117CH-3.3TRG1'),
'TPS2116DRL':('전원 자동 전환 IC, 1.6–5.5 V, 2.5 A, SOT-583','TI TPS2116DRLR'),
'AO3401A':('P채널 MOSFET, −30 V, SOT-23 (역극성 차단)','AOS AO3401A'),
'USB4125':('USB-C 전원 전용 소켓, 6핀, 상면 실장','GCT USB4125-GF-A'),
'33k':(R6,'-'),
'ST1480ABDR':('RS-485 반이중 트랜시버, 3.3 V, 12 Mbps, SOIC-8','STMicroelectronics ST1480ABDR'),
'SM712':('RS-485 ESD 보호, −7/+12 V, SOT-23','Semtech SM712.TCT'),
'RS-485':('나사 단자대 3핀, 5.0 mm','Phoenix MKDS 1,5/3 호환'),
'2.2k':(R6,'-'),'680R 1/4W':('1206, 1 %, 0.25 W','-'),
'USBLC6-2SC6':('USB ESD 보호, SOT-23-6','STMicroelectronics USBLC6-2SC6'),
'USBLC6-4SC6':('4채널 ESD 보호 (SWD), 3 pF, SOT-23-6','STMicroelectronics USBLC6-4SC6'),
'PESD2CANFD24V-T':('CAN FD ESD 보호, 6 pF, SOT-23','Nexperia PESD2CANFD24V-T'),
'SMAJ5.0A':('단방향 TVS 5 V, SMA','Littelfuse SMAJ5.0A'),
'PWR':('전원 LED, 녹색, 0603, Vf 약 2 V','-'),
'GREEN MCU':('LED 녹색 (MCU 동작), 0603, Vf 약 2 V','-'),
'YELLOW ETH':('LED 황색 (Ethernet), 0603, Vf 약 2 V','-'),
'RED SPARE':('LED 적색 (여분), 0603, Vf 약 2 V','-'),
'RESET':('소형 택트 스위치, SMD, 상면 누름','Omron B3U-1000P'),
'USER':('소형 택트 스위치, SMD, 상면 누름','Omron B3U-1000P'),
'25MHz CL=10pF':('크리스털 25 MHz, 3.2×2.5 mm 4패드, CL 10 pF, ESR 50 Ω 이하','ECS ECS-250-10-33B-CWN-TR (대체: Abracon ABM8-25.000MHZ-10-D1G-T)'),
'50MHz 3.3V CMOS 50ppm':('발진기 50 MHz, 3.3 V CMOS, ±50 ppm 이내, 3.2×2.5 mm','Abracon ASE-50.000MHZ-LC-T (대체: ECS-3225MV-500-BN-TR)'),
'1.1A 1206':('폴리퓨즈, 유지 전류 1.1 A, 6 V 이상, 1206','Littelfuse 1206L 시리즈'),
'600R@100MHz':('페라이트 비드 600 Ω @ 100 MHz, 0603, 0.5 A 이상','Murata BLM18 시리즈'),
'USB4105':('USB-C 2.0 소켓, 16핀, 상면 실장','GCT USB4105-GF-A'),
'CAN':('나사 단자대 3핀, 5.0 mm','Phoenix MKDS 1,5/3 호환'),
'5V IN':('나사 단자대 2핀, 5.0 mm','Phoenix MKDS 1,5/2 호환'),
'SWD':('핀헤더 2×5, 1.27 mm, SMD','Samtec FTSH-105 호환'),
'UART':('핀헤더 1×4, 2.54 mm','-'),
'TERM':('핀헤더 1×2, 2.54 mm + 점퍼 캡','-'),
'BOOT0 = 1':('핀헤더 1×2, 2.54 mm + 점퍼 캡','-'),
'EVB J1-1':('암소켓 1×12, 1.27 mm (EVB 핀 굵기, 길이에 맞출 것)','-'),'EVB J1-3':('암소켓 1×12, 1.27 mm (EVB 핀 굵기, 길이에 맞출 것)','-'),
'EVB J1-2':('암소켓 1×3, 1.27 mm (정렬용)','-'),'EVB J1-4':('암소켓 1×3, 1.27 mm (정렬용)','-'),
'22R':(R6,'-'),'33R':(R6,'-'),'100R':(R6,'-'),'0R':('0603','-'),'100k':(R6,'-'),'1k':(R6,'-'),'10k':(R6,'-'),'5.1k':(R6,'-'),
'120R 1/4W':('1206, 1 %, 0.25 W','-'),'60R4 1/4W':('1206, 1 %, 0.25 W (2개 같은 값)','-'),'4.7n':(C1,'-'),'33p C0G':('0603, 50 V, C0G','-'),
'100n':(C1,'-'),'10u':('0805, 10 V 이상, X5R/X7R','-'),'4.7u':('0805, 16 V 이상, X5R/X7R','-'),'1u':('0603, 16 V, X7R','-'),
'12p C0G':('0603, 50 V, C0G ±5 % (크리스털에 맞춰 조정)','-'),'2.2u low ESR':('0603, 10 V, X7R, 저 ESR (VCAP용)','-'),
'22u':('1206, 16 V 이상, X5R','-'),'22u tantalum':('탄탈 3528-21, 10 V 이상','AVX TAJ B 시리즈'),
}
NAME={'60R4 1/4W':'60.4 Ω','4.7n':'4.7 nF','33p C0G':'33 pF','22R':'22 Ω','33R':'33 Ω','33k':'33 kΩ','USB4125':'USB-C 전원 소켓','100R':'100 Ω','0R':'0 Ω','100k':'100 kΩ','1k':'1 kΩ','10k':'10 kΩ','5.1k':'5.1 kΩ','120R 1/4W':'120 Ω','100n':'100 nF','10u':'10 µF','4.7u':'4.7 µF','1u':'1 µF','12p C0G':'12 pF','2.2u low ESR':'2.2 µF','22u':'22 µF','22u tantalum':'22 µF 탄탈','600R@100MHz':'600 Ω @ 100 MHz','USER':'택트 스위치','RESET':'택트 스위치','PWR':'LED 녹색','GREEN MCU':'LED 녹색','YELLOW ETH':'LED 황색','RED SPARE':'LED 적색',
'25MHz CL=10pF':'25 MHz','50MHz 3.3V CMOS 50ppm':'50 MHz','1.1A 1206':'PPTC 1.1 A','CAN':'단자대 3핀','5V IN':'단자대 2핀','SWD':'핀헤더 2×5','UART':'핀헤더 1×4','TERM':'핀헤더 1×2','RS-485':'단자대 3핀','2.2k':'2.2 kΩ','680R 1/4W':'680 Ω','BOOT0 = 1':'핀헤더 1×2','EVB J1-1':'암소켓 1×12','EVB J1-3':'암소켓 1×12','EVB J1-2':'암소켓 1×3','EVB J1-4':'암소켓 1×3','USB4105':'USB-C 소켓'}
key=lambda r:(re.match(r'[A-Z]+',r)[0],int(re.search(r'\d+',r)[0]))
ORDER=['U','Q','Y','X','J','SW','LED','D','F','FB','L','JP','R','C']
def rows(parts):
    g={}
    for ref,val,fp,dnp,_ in parts: g.setdefault((dnp,NAME.get(val,val),fp,S[val]),[]).append(ref)
    out=[(sorted(r,key=key),n,sp,fp.split(':')[1],mp,dnp) for (dnp,n,fp,(sp,mp)),r in g.items()]
    return sorted(out,key=lambda x:(x[5],ORDER.index(key(x[0][0])[0]),key(x[0][0])[1]))
def write_bom(parts,out):
    H=['번호','기호','수량 (1대)','수량 (2대)','값','사양','풋프린트 (KiCad)','품번 예시','실장']
    T=[[i+1,', '.join(r),len(r),2*len(r),n,sp,fp,mp,'미실장' if d else '실장'] for i,(r,n,sp,fp,mp,d) in enumerate(rows(parts))]
    assert sum(t[2] for t in T)==len(parts)
    with open(f'{out}/LAN8770_H743_Board_BOM.csv','w',newline='',encoding='utf-8-sig') as f: csv.writer(f).writerows([H]+T)
    from openpyxl import Workbook
    from openpyxl.styles import Font,Alignment,PatternFill,Border,Side
    wb=Workbook(); w=wb.active; w.title='BOM'; w.append(H)
    for t in T: w.append(t)
    n=len(T)+1; line=Border(bottom=Side(style='thin',color='C5CCD6'))
    for row in w.iter_rows():
        for c in row:
            c.font=Font(name='맑은 고딕',size=10,bold=c.row==1); c.alignment=Alignment(vertical='center',wrap_text=True,horizontal='center' if c.column in (1,3,4,9) else 'left'); c.border=line
            if c.row==1: c.fill=PatternFill('solid',fgColor='E6EEF6')
            elif w.cell(c.row,9).value=='미실장': c.font=Font(name='맑은 고딕',size=10,color='7A828E')
    for k,x in zip('ABCDEFGHI',(7,34,10,10,18,44,40,34,9)): w.column_dimensions[k].width=x
    m=n+2; w[f'B{m}']='실장 부품 수'; w[f'C{m}']=sum(t[2] for t in T if t[8]=='실장'); w[f'D{m}']=2*w[f'C{m}'].value; w[f'C{m}'].alignment=w[f'D{m}'].alignment=Alignment(horizontal='center')
    for i,t in enumerate(('별도 준비 (2대 시험): EVB-LAN8770-RMII 2개, 100 Ω 꼬임쌍선 1쌍, USB-C 케이블 2개, 5 V 1 A 이상 전원 2개 (J16용 어댑터 또는 J20용 USB-C 충전기), ST-LINK','미실장: Y1을 쓰는 기본 구성 기준. R7은 Y1을 뺐을 때만 실장합니다.','품번 예시는 재고와 데이터시트를 확인한 뒤 확정하세요.')): w[f'B{m+2+i}']=t
    for r in w.iter_rows(min_row=m):
        for c in r: c.font=Font(name='맑은 고딕',size=10,bold=c.row==m)
    w.freeze_panes='A2'; w.auto_filter.ref=f'A1:I{n}'; w.page_setup.orientation='landscape'; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr.fitToPage=True; w.print_title_rows='1:1'
    wb.save(f'{out}/LAN8770_H743_Board_BOM.xlsx'); print(f'BOM {len(T)}줄, 부품 {len(parts)}개')
