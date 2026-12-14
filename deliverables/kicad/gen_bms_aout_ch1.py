import uuid, re, os, sys, json
from kiutils.symbol import SymbolLib
OUT=sys.argv[1]; PROJ='BMS_AOUT_CH1'
os.makedirs(OUT,exist_ok=True)
U=lambda: str(uuid.uuid4())
LIB='/usr/share/kicad/symbols/'
_cache={}
def libsym(lib,name):
    if lib not in _cache:
        L=SymbolLib.from_file(LIB+lib+'.kicad_sym'); _cache[lib]={s.entryName:s for s in L.symbols}
    d=_cache[lib]; s=d[name]
    while s.extends: s=d[s.extends]
    return s.to_sexpr(), s.entryName
def rename(sexpr,old,new):
    sexpr=sexpr.replace(f'(symbol "{old}"',f'(symbol "BMS:{new}"',1)
    sexpr=re.sub(rf'\(symbol "{re.escape(old)}_(\d+)_(\d+)"',lambda m:f'(symbol "{new}_{m.group(1)}_{m.group(2)}"',sexpr)
    sexpr=re.sub(r'\(property "Value" "[^"]*"',f'(property "Value" "{new}"',sexpr,count=1)
    return sexpr
SYMS={}  # name -> (sexpr, pins{num:(x,y,ang)})
def add_lib(new,lib,name):
    sx,ent=libsym(lib,name); SYMS[new]=rename(sx,ent,new)
for new,lib,name in [('R','Device','R'),('C','Device','C'),('D','Device','D'),('D_Schottky','Device','D_Schottky'),('D_Zener','Device','D_Zener'),
    ('D_TVS','Device','D_TVS'),('Polyfuse','Device','Polyfuse'),('NetTie_2','Device','NetTie_2'),('Conn_01x04','Connector_Generic','Conn_01x04'),
    ('OPA189','Amplifier_Operational','OPA188xxD'),('INA188','Amplifier_Instrumentation','INA128'),('INA181A1','Amplifier_Current','INA181'),
    ('REF5040','Reference_Voltage','REF5040ID'),('BAT54S','Diode','BAT54S'),('BAV199','Diode','BAT54S'),('FerriteBead','Device','FerriteBead')]:
    add_lib(new,lib,name)
def pin(t,x,y,a,name,num,L=2.54,hide=False):
    return f'(pin {t} line (at {x} {y} {a}) (length {L}){" hide" if hide else ""} (name "{name}" (effects (font (size 1.27 1.27)))) (number "{num}" (effects (font (size 1.27 1.27)))))'
def custom(name,ref,w,h,pins,desc):
    body=f'(rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background)))'
    return (f'(symbol "BMS:{name}" (in_bom yes) (on_board yes)\n'
      f' (property "Reference" "{ref}" (at 0 {h+2.54} 0) (effects (font (size 1.27 1.27))))\n'
      f' (property "Value" "{name}" (at 0 {-h-2.54} 0) (effects (font (size 1.27 1.27))))\n'
      f' (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      f' (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      f' (property "ki_description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      f' (symbol "{name}_0_1" {body})\n (symbol "{name}_1_1" '+' '.join(pins)+'))')
# DAC8830 SOIC-8: 1 VOUT 2 AGND 3 VREF 4 CS 5 SCLK 6 SDI 7 DGND 8 VDD
SYMS['DAC8830']=custom('DAC8830','U',7.62,7.62,[
  pin('input',-10.16,5.08,0,'VREF',3),pin('input',-10.16,0,0,'~{CS}',4),pin('input',-10.16,-2.54,0,'SCLK',5),pin('input',-10.16,-5.08,0,'SDI',6),
  pin('output',10.16,0,180,'VOUT',1),pin('power_in',0,10.16,270,'VDD',8),pin('power_in',-2.54,-10.16,90,'AGND',2),pin('power_in',2.54,-10.16,90,'DGND',7)],
  '16-bit unbuffered DAC, SOIC-8 (pinout to verify against TI datasheet)')
# BUF634A SOIC-8 (D): 1 BW 2 NC 3 VIN 4 V- 5 NC 6 VO 7 V+ 8 NC
SYMS['BUF634A']=custom('BUF634A','U',7.62,7.62,[
  pin('input',-10.16,0,0,'VIN',3),pin('output',10.16,0,180,'VO',6),pin('power_in',0,10.16,270,'V+',7),pin('power_in',0,-10.16,90,'V-',4),
  pin('passive',-10.16,-5.08,0,'BW',1),pin('no_connect',-7.62,5.08,0,'NC',2,hide=True),pin('no_connect',7.62,5.08,180,'NC',5,hide=True),pin('no_connect',7.62,-5.08,180,'NC',8,hide=True)],
  '250mA buffer, SOIC-8 D; BW to V- = wide BW, open = low-IQ')
# TLV76701 DGN (HVSSOP-8), adjustable: 1 OUT 2 FB 3 NC 4 GND 5 EN 6 GND 7 NC 8 IN, PAD GND
SYMS['TLV76701']=custom('TLV76701','U',10.16,7.62,[
  pin('power_in',-12.7,2.54,0,'IN',8),pin('input',-12.7,-2.54,0,'EN',5),pin('power_out',12.7,2.54,180,'OUT',1),pin('input',12.7,-2.54,180,'FB',2),
  pin('power_in',-5.08,-10.16,90,'GND',4),pin('passive',0,-10.16,90,'GND',6),pin('passive',5.08,-10.16,90,'PAD',9),
  pin('no_connect',-10.16,0,0,'NC',3,hide=True),pin('no_connect',10.16,0,180,'NC',7,hide=True)],
  '1A 16V adjustable LDO, HVSSOP-8 DGN (pinout to verify against TI SLVSE84)')
# TPS7A4901 DGN (MSOP-8 PowerPAD): 1 OUT 2 FB 3 NC 4 GND 5 EN 6 NR/SS 7 DNC 8 IN, PAD GND
SYMS['TPS7A4901']=custom('TPS7A4901','U',10.16,7.62,[
  pin('power_in',-12.7,2.54,0,'IN',8),pin('input',-12.7,-2.54,0,'EN',5),pin('power_out',12.7,2.54,180,'OUT',1),pin('input',12.7,-2.54,180,'FB',2),
  pin('passive',-5.08,-10.16,90,'NR/SS',6),pin('power_in',0,-10.16,90,'GND',4),pin('passive',5.08,-10.16,90,'PAD',9),
  pin('no_connect',-10.16,0,0,'NC',3,hide=True),pin('no_connect',10.16,0,180,'DNC',7,hide=True)],
  '150mA 36V low-noise adjustable LDO, MSOP-8 DGN (pinout to verify against TI SBVS121)')
PWR_TPL=('(symbol "BMS:{n}" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)\n (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))\n'
 ' (property "Value" "{n}" (at 0 3.556 0) (effects (font (size 1.27 1.27))))\n (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
 ' (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n (symbol "{n}_0_1" (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none))))\n'
 ' (symbol "{n}_1_1" (pin power_in line (at 0 0 90) (length 0) hide (name "{n}" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))))')
POWER=['+9V_A_CH1','+5V_A_CH1','-3V3_A_CH1','+9V_CH1','-3V3','+3V3_D','AGND','GND_PWR','+9V_A','+5V_A','+5V_A_LDO','+12V_ISO','+12V_PRI','+3V3_P','PGND']
def pwrname(n): return 'PWR_'+n.replace('+','P').replace('-','N')
for n in POWER: SYMS[pwrname(n)]=PWR_TPL.replace('{n}',n).replace(f'(symbol "BMS:{n}"',f'(symbol "BMS:{pwrname(n)}"').replace(f'(symbol "{n}_0_1"',f'(symbol "{pwrname(n)}_0_1"').replace(f'(symbol "{n}_1_1"',f'(symbol "{pwrname(n)}_1_1"')
# fix: power pin name must be net name; value carries net name
def pins_of(sx):
    d={}
    for m in re.finditer(r'\(pin (\w+) \w+ \(at ([-\d.]+) ([-\d.]+) (\d+)\)',sx):
        pass
    for m in re.finditer(r'\(pin (\w+) \w+\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\).*?\(number "([^"]+)"',sx,re.S):
        d[m.group(5)]=(float(m.group(2)),float(m.group(3)),int(m.group(4)),m.group(1))
    return d
PINS={k:pins_of(v) for k,v in SYMS.items()}

# ---------------- circuit ----------------
C=[]  # (sheet, ref, sym, value, design_name, {pin:net}, dnp, note)
def add(sh,ref,sym,val,dn,pins,dnp=False,note=''): C.append((sh,ref,sym,val,dn,pins,dnp,note))
REF='ref'; S1='dac_loop'; S2='ilim'; S3='output'; S31='sense'
# sheet 1-1
add(REF,'U101','REF5040','REF5040ID','U4',{'1':'NC','2':'+9V_A_CH1','3':'NC','4':'AGND','5':'REF_NR','6':'VREF_RAW','7':'NC','8':'NC'},note='TEMP not connected')
add(REF,'C101','C','1u','C_IN',{'1':'+9V_A_CH1','2':'AGND'}); add(REF,'C102','C','100n','C_IN2',{'1':'+9V_A_CH1','2':'AGND'})
add(REF,'C103','C','1u','C6 (NR)',{'1':'REF_NR','2':'AGND'})
add(REF,'R101','R','1R','R_ESR',{'1':'VREF_RAW','2':'REF_ESR'},note='0R if C5 is tantalum')
add(REF,'C104','C','10u','C5',{'1':'REF_ESR','2':'AGND'})
add(REF,'U102','OPA189','OPA189ID','U_RB',{'1':'NC','2':'RB_FB','3':'VREF_RAW','4':'-3V3_A_CH1','5':'NC','6':'RB_OUT','7':'+9V_A_CH1','8':'NC'})
add(REF,'R102','R','10R','R_ISO',{'1':'RB_OUT','2':'VREF_BUF_A'})
add(REF,'R103','R','1k','RF',{'1':'VREF_BUF_A','2':'RB_FB'},note='Kelvin at VREF star point')
add(REF,'C105','C','1n C0G','CF',{'1':'RB_OUT','2':'RB_FB'})
add(REF,'C106','C','100n','C(U_RB)+',{'1':'+9V_A_CH1','2':'AGND'}); add(REF,'C107','C','100n','C(U_RB)-',{'1':'-3V3_A_CH1','2':'AGND'})
# sheet 1
add(S1,'U201','DAC8830','DAC8830ID','U5',{'1':'DAC_OUT','2':'AGND','3':'VREF_BUF_A','4':'DAC_CS_CH1','5':'SPI_SCLK','6':'SPI_SDI','7':'AGND','8':'+5V_A_CH1'})
add(S1,'C201','C','100n','C_DAC',{'1':'+5V_A_CH1','2':'AGND'}); add(S1,'C202','C','100n','C_VREF',{'1':'VREF_BUF_A','2':'AGND'})
add(S1,'C203','C','1n C0G','C_F',{'1':'DAC_OUT','2':'AGND'})
add(S1,'U202','OPA189','OPA189ID','U3',{'1':'NC','2':'LOOP_FB','3':'DAC_OUT','4':'-3V3_A_CH1','5':'NC','6':'DRV_CH1','7':'+9V_A_CH1','8':'NC'})
add(S1,'C204','C','100n','C(U3)+',{'1':'+9V_A_CH1','2':'AGND'}); add(S1,'C205','C','100n','C(U3)-',{'1':'-3V3_A_CH1','2':'AGND'})
add(S1,'C206','C','1n C0G','Cc',{'1':'DRV_CH1','2':'LOOP_FB'},note='tune 1-10nF with cable')
add(S1,'R201','R','10k 0.1%','Rg',{'1':'LOOP_FB','2':'AGND'})
add(S1,'R202','R','2.5k 0.1%','Rf',{'1':'V_SENSE_CH1','2':'LOOP_FB'})
add(S1,'C207','C','1n C0G','C_HF',{'1':'NODE_P_CH1','2':'LOOP_FB'},note='tune')
add(S1,'D201','D','BAS116','D5',{'2':'DAC_OUT','1':'ILIM_CL'})
add(S1,'R203','R','1k','R_CL',{'1':'ILIM_CL','2':'ILIM_CH1'})
# sheet 2
add(S2,'U301','INA181A1','INA181A1IDBV','U6',{'3':'CS_HI_CH1','4':'NODE_P_CH1','6':'+5V_A_CH1','2':'AGND','5':'AGND','1':'I_MON'})
add(S2,'C301','C','100n','C_INA',{'1':'+5V_A_CH1','2':'AGND'})
add(S2,'U302','OPA189','OPA189ID','U7',{'1':'NC','2':'ILIM_INT','3':'V_LIM','4':'-3V3_A_CH1','5':'NC','6':'ILIM_CH1','7':'+9V_A_CH1','8':'NC'})
add(S2,'C302','C','100n','C(U7)+',{'1':'+9V_A_CH1','2':'AGND'}); add(S2,'C303','C','100n','C(U7)-',{'1':'-3V3_A_CH1','2':'AGND'})
add(S2,'R301','R','6.04k 0.1%','R1',{'1':'VREF_BUF_A','2':'V_LIM'}); add(S2,'R302','R','9.53k 0.1%','R2',{'1':'V_LIM','2':'AGND'})
add(S2,'R303','R','10k','R3',{'1':'I_MON','2':'ILIM_INT'}); add(S2,'C304','C','10n','C_I',{'1':'ILIM_INT','2':'ILIM_CH1'})
add(S2,'R304','R','1k','R_IM',{'1':'I_MON','2':'I_MON_CH1'})
add(S2,'D301','BAT54S','BAT54S','D_IM',{'1':'AGND','2':'+3V3_D','3':'I_MON_CH1'})
# sheet 3
add(S3,'U401','BUF634A','BUF634AID','U1',{'3':'BUF_IN','6':'CS_HI_CH1','7':'+9V_CH1','4':'-3V3','1':'BUF_BW','2':'NC','5':'NC','8':'NC'},note='DDA PowerPAD package recommended')
add(S3,'R401','R','0R','R_BW',{'1':'BUF_BW','2':'-3V3'},dnp=True,note='fitted = wide BW, DNP = low-IQ mode')
add(S3,'R402','R','100R','R_IN',{'1':'DRV_CH1','2':'BUF_IN'})
add(S3,'R403','R','0R5 1% 0.5W','R_CS',{'1':'CS_HI_CH1','2':'NODE_P_CH1'})
add(S3,'C401','C','100n','C1',{'1':'+9V_CH1','2':'GND_PWR'}); add(S3,'C402','C','10u','C2',{'1':'+9V_CH1','2':'GND_PWR'})
add(S3,'C403','C','100n','C3',{'1':'-3V3','2':'GND_PWR'}); add(S3,'C404','C','10u','C4',{'1':'-3V3','2':'GND_PWR'})
add(S3,'D401','D_Schottky','BAT54','D1',{'1':'NODE_P_CH1','2':'GND_PWR'})
add(S3,'R404','R','10k','R_PD',{'1':'NODE_P_CH1','2':'GND_PWR'})
add(S3,'D402','D_Zener','SMAJ5.0A','D2',{'1':'NODE_P_CH1','2':'GND_PWR'},note='unidirectional TVS')
add(S3,'F401','Polyfuse','MF-NSMF050-2','F1',{'1':'NODE_P_CH1','2':'FORCE_OUT_CH1'})
add(S3,'C405','C','100n','C_OUT',{'1':'FORCE_OUT_CH1','2':'GND_PWR'},dnp=True)
add(S3,'NT401','NetTie_2','NetTie','single-point GND tie',{'1':'GND_PWR','2':'AGND'})
# sheet 3-1
add(S31,'J501','Conn_01x04','F+ S+ S- F-','J1',{'1':'FORCE_OUT_CH1','2':'SNS_P','3':'SNS_N','4':'GND_PWR'})
add(S31,'D501','D_TVS','TPD1E10B06','D_E1',{'1':'SNS_P','2':'GND_PWR'}); add(S31,'D502','D_TVS','TPD1E10B06','D_E2',{'1':'SNS_N','2':'GND_PWR'})
add(S31,'R501','R','1k','R_SL+',{'1':'SNS_P','2':'FORCE_OUT_CH1'}); add(S31,'R502','R','1k','R_SL-',{'1':'SNS_N','2':'GND_PWR'})
add(S31,'R503','R','1k 1206','R_S1',{'1':'SNS_P','2':'SP_F'}); add(S31,'R504','R','1k 1206','R_S2',{'1':'SNS_N','2':'SN_F'})
add(S31,'C501','C','100p C0G 1%','C_cm1',{'1':'SP_F','2':'AGND'}); add(S31,'C502','C','100p C0G 1%','C_cm2',{'1':'SN_F','2':'AGND'})
add(S31,'C503','C','1n C0G','C_diff',{'1':'SP_F','2':'SN_F'})
add(S31,'D503','BAV199','BAV199','D_C1',{'1':'-3V3_A_CH1','2':'+9V_A_CH1','3':'SP_F'}); add(S31,'D504','BAV199','BAV199','D_C2',{'1':'-3V3_A_CH1','2':'+9V_A_CH1','3':'SN_F'})
add(S31,'U501','INA188','INA188ID','U_S',{'1':'NC','8':'NC','3':'SP_F','2':'SN_F','5':'AGND','6':'V_SENSE_CH1','7':'+9V_A_CH1','4':'-3V3_A_CH1'},note='G=1, RG open')
add(S31,'C504','C','100n','C(U_S)+',{'1':'+9V_A_CH1','2':'AGND'}); add(S31,'C505','C','100n','C(U_S)-',{'1':'-3V3_A_CH1','2':'AGND'})
add(S31,'R505','R','10k 0.1%','R_MON1',{'1':'NODE_P_CH1','2':'V_P_MON_CH1'},dnp=True); add(S31,'R506','R','20k 0.1%','R_MON2',{'1':'V_P_MON_CH1','2':'AGND'},dnp=True)

S4='ldo_ch'; S5='power'
# sheet 4: per-channel +9V LDO (channel 1)
add(S4,'FB601','FerriteBead','600R@100MHz','FB_IN',{'1':'+12V_ISO','2':'LDO_IN'},note='optional, 0R if not needed')
add(S4,'C601','C','10u 25V','C_IN1',{'1':'LDO_IN','2':'GND_PWR'}); add(S4,'C602','C','100n','C_IN2',{'1':'LDO_IN','2':'GND_PWR'})
add(S4,'U601','TLV76701','TLV76701DGNR','U8a',{'8':'LDO_IN','5':'LDO_IN','1':'LDO_OUT','2':'LDO_FB','4':'GND_PWR','6':'GND_PWR','9':'GND_PWR'},note='EN tied to IN (always on)')
add(S4,'R601','R','205k 1%','R1',{'1':'LDO_OUT','2':'LDO_FB'}); add(S4,'R602','R','20.0k 1%','R2',{'1':'LDO_FB','2':'GND_PWR'})
add(S4,'C603','C','100p C0G','CFF',{'1':'LDO_OUT','2':'LDO_FB'})
add(S4,'C604','C','10u 16V','C_OUT1',{'1':'LDO_OUT','2':'GND_PWR'}); add(S4,'C605','C','100n','C_OUT2',{'1':'LDO_OUT','2':'GND_PWR'})
add(S4,'FB602','FerriteBead','600R@100MHz','FB_OUT',{'1':'LDO_OUT','2':'+9V_CH1'})
add(S4,'C606','C','10u','C_LOC',{'1':'+9V_CH1','2':'GND_PWR'},note='next to BUF634A V+'); add(S4,'C607','C','100n','C_LOC2',{'1':'+9V_CH1','2':'GND_PWR'})
# sheet 5: power distribution (board-level parts + channel 1 filters)
add(S5,'FB701','FerriteBead','600R@100MHz','FB1 (+5V_A)',{'1':'+5V_A_LDO','2':'+5V_A'})
add(S5,'C701','C','10u','C (+5V_A)',{'1':'+5V_A','2':'AGND'}); add(S5,'C702','C','100n','C (+5V_A) 0.1',{'1':'+5V_A','2':'AGND'})
add(S5,'R701','R','10R 1%','R_F1 (5-3)',{'1':'+9V_A','2':'+9V_A_CH1'})
add(S5,'C703','C','22u','C_F1 (5-3)',{'1':'+9V_A_CH1','2':'AGND'}); add(S5,'C704','C','100n','C_F2 (5-3)',{'1':'+9V_A_CH1','2':'AGND'})
add(S5,'R702','R','10R 1%','R_F3',{'1':'+5V_A','2':'+5V_A_CH1'}); add(S5,'C705','C','10u','C (R_F3)',{'1':'+5V_A_CH1','2':'AGND'})
add(S5,'R703','R','10R 1%','R_F2',{'1':'-3V3','2':'-3V3_A_CH1'}); add(S5,'C706','C','10u','C (R_F2)',{'1':'-3V3_A_CH1','2':'AGND'})
add(S5,'R704','R','47R 1% 1W 2512','R_P',{'1':'+12V_PRI','2':'P3V3_IN'},note='approx. 0.23W at 70mA')
add(S5,'C707','C','10u 25V','C (U15) in',{'1':'P3V3_IN','2':'PGND'}); add(S5,'C708','C','100n','C (U15) in 0.1',{'1':'P3V3_IN','2':'PGND'})
add(S5,'U701','TPS7A4901','TPS7A4901DGNR','U15',{'8':'P3V3_IN','5':'P3V3_IN','1':'+3V3_P','2':'P3V3_FB','6':'NC','4':'PGND','9':'PGND'},note='EN = IN; NR/SS open (no cap in BOM)')
add(S5,'R705','R','17.8k 1%','R1 (U15)',{'1':'+3V3_P','2':'P3V3_FB'}); add(S5,'R706','R','10.0k 1%','R2 (U15)',{'1':'P3V3_FB','2':'PGND'})
add(S5,'C709','C','10u','C (U15) out',{'1':'+3V3_P','2':'PGND'}); add(S5,'C710','C','100n','C (U15) out 0.1',{'1':'+3V3_P','2':'PGND'})
add(S5,'C711','C','1n Y1','C_Y',{'1':'PGND','2':'GND_PWR'},dnp=True,note='option, Y-class across isolation barrier')

SHEETS=[(REF,'1-1 Reference and buffer','REF5040 -> OPA189 unity buffer -> VREF_BUF_A (DAC VREF x4, V_LIM dividers x4)'),
        (S1,'1 DAC and precision loop','V_P = V_DAC x (1 + Rf/Rg) = 1.25 x V_DAC; Rf top = V_SENSE (4-wire)'),
        (S2,'2 Precision current limit','I_LIM = V_LIM / (R_CS x 20) = approx. 251 mA; I_MON = 10 V/A'),
        (S3,'3 Output buffer and protection','BUF634A current buffer, R_CS 0.5 ohm, protection D401/R404/D402/F401, GND_PWR-AGND single-point tie NT401'),
        (S31,'3-1 4-wire sense input','J501 F+ S+ S- F-, INA188 G=1 -> V_SENSE'),
        (S4,'4 Channel +9V LDO','TLV76701: VOUT = 0.8 x (1 + 205k/20.0k) = 9.0 V -> FB_OUT -> +9V_CH1 (BUF634A V+); one per channel'),
        (S5,'5 Power distribution','+5V_A star (FB1), channel RC filters R_F1/R_F2/R_F3, primary +3V3_P (R_P + U15), C_Y; U9/U10/U12/U13/U2/U11/U16 detailed on sheets 5-1 to 5-5')]
# net classification
from collections import defaultdict
net_sheets=defaultdict(set)
for sh,ref,sym,val,dn,pins,dnp,note in C:
    for n in pins.values():
        if n!='NC': net_sheets[n].add(sh)
EXTERNAL={'DAC_CS_CH1','SPI_SCLK','SPI_SDI','I_MON_CH1','V_P_MON_CH1'}
def kind(n):
    if n in POWER: return 'power'
    if len(net_sheets[n])>1 or n in EXTERNAL: return 'global'
    return 'local'

ROOT_UUID=U(); SHEET_UUID={s[0]:U() for s in SHEETS}
def fmt(v): return f'{v:.2f}'.rstrip('0').rstrip('.')
def place_sheet(sh):
    comps=[c for c in C if c[0]==sh]
    items=[]; used=set()
    x0,y0=30.48,40.64; x,y=x0,y0; rowh=0; maxw=380
    for (s,ref,sym,val,dn,pins,dnp,note) in comps:
        P=PINS[sym]
        xs=[p[0] for p in P.values()]; ys=[p[1] for p in P.values()]
        w=(max(xs)-min(xs))+50.8; h=(max(ys)-min(ys))+30.48
        if x+w>maxw: x=x0; y+=rowh; rowh=0
        cx=round((x-min(xs)+25.4)/2.54)*2.54; cy=round((y+max(ys)+15.24)/2.54)*2.54
        x+=w; rowh=max(rowh,h)
        # symbol instance
        pr=[]
        if any(v_[2]==180 for v_ in P.values()):
            rx=cx+2.54; top=cy-max(ys)-(3.81 if any(v_[2]==270 for v_ in P.values()) else 1.27)
            ry=[top-7.62,top-5.08,top-2.54]
        else:
            rx=cx+max(max(xs),1.27)+3.81; ry=[cy-2.54,cy,cy+2.54]
        pr.append(f'(property "Reference" "{ref}" (at {fmt(rx)} {fmt(ry[0])} 0) (effects (font (size 1.27 1.27)) (justify left)))')
        pr.append(f'(property "Value" "{val}" (at {fmt(rx)} {fmt(ry[1])} 0) (effects (font (size 1.27 1.27)) (justify left)))')
        pr.append(f'(property "Footprint" "" (at {fmt(cx)} {fmt(cy)} 0) (effects (font (size 1.27 1.27)) hide))')
        pr.append(f'(property "Datasheet" "" (at {fmt(cx)} {fmt(cy)} 0) (effects (font (size 1.27 1.27)) hide))')
        pr.append(f'(property "Design_Name" "{dn}" (at {fmt(rx)} {fmt(ry[2])} 0) (effects (font (size 1.0 1.0) italic) (justify left)))')
        if note: pr.append(f'(property "Note" "{note}" (at {fmt(cx)} {fmt(cy-min(ys)+8.89)} 0) (effects (font (size 1.0 1.0)) hide))')
        pinstr=' '.join(f'(pin "{k}" (uuid {U()}))' for k in P)
        items.append(f'(symbol (lib_id "BMS:{sym}") (at {fmt(cx)} {fmt(cy)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {U()})\n  '+'\n  '.join(pr)+f'\n  {pinstr}\n  (instances (project "{PROJ}" (path "/{ROOT_UUID}/{SHEET_UUID[sh]}" (reference "{ref}") (unit 1)))))')
        side_rank={}
        for a_ in (0,90,180,270):
            ps=sorted([n_ for n_,v_ in P.items() if v_[2]==a_], key=lambda n_:(P[n_][0],-P[n_][1]))
            for i_,n_ in enumerate(ps): side_rank[n_]=i_
        for num,(px,py,ang,ptype) in P.items():
            ax,ay=cx+px,cy-py
            net=pins.get(num)
            if net is None:
                if ptype=='no_connect': continue
                raise SystemExit(f'unassigned pin {ref}.{num}')
            if net=='NC':
                if ptype!='no_connect': items.append(f'(no_connect (at {fmt(ax)} {fmt(ay)}) (uuid {U()}))')
                continue
            dx,dy={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[ang]
            L=5.08+(3.81*(side_rank[num]%2) if ang in (90,270) else 0)
            ex,ey=ax+dx*L,ay+dy*L
            items.append(f'(wire (pts (xy {fmt(ax)} {fmt(ay)}) (xy {fmt(ex)} {fmt(ey)})) (stroke (width 0) (type default)) (uuid {U()}))')
            k=kind(net)
            if k=='power':
                rot={(0,-1):0,(0,1):180,(-1,0):90,(1,0):270}[(dx,dy)]
                items.append(f'(symbol (lib_id "BMS:{pwrname(net)}") (at {fmt(ex)} {fmt(ey)} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})\n  (property "Reference" "#PWR?" (at {fmt(ex)} {fmt(ey)} 0) (effects (font (size 1.27 1.27)) hide))\n  (property "Value" "{net}" (at {fmt(ex+dx*(len(net)*0.55+3.5))} {fmt(ey+dy*3.81)} {90 if dx else 0}) (effects (font (size 1.0 1.0))))\n  (property "Footprint" "" (at {fmt(ex)} {fmt(ey)} 0) (effects (font (size 1.27 1.27)) hide))\n  (property "Datasheet" "" (at {fmt(ex)} {fmt(ey)} 0) (effects (font (size 1.27 1.27)) hide))\n  (pin "1" (uuid {U()}))\n  (instances (project "{PROJ}" (path "/{ROOT_UUID}/{SHEET_UUID[sh]}" (reference "#PWR0{len(used)+1:03d}") (unit 1)))))')
                used.add(len(used))
            else:
                a={(-1,0):180,(1,0):0,(0,1):270,(0,-1):90}[(dx,dy)]
                just='right' if a in (180,270) else 'left'
                if k=='global':
                    items.append(f'(global_label "{net}" (shape bidirectional) (at {fmt(ex)} {fmt(ey)} {a}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U()}))')
                else:
                    items.append(f'(label "{net}" (at {fmt(ex)} {fmt(ey)} {a}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))')
    return items
def libsyms(names):
    return '(lib_symbols\n'+'\n'.join(SYMS[n] for n in sorted(names))+'\n)'
def header(paper='A3'): return f'(kicad_sch (version 20230121) (generator eeschema)\n'
for idx,(sh,title,desc) in enumerate(SHEETS):
    items=place_sheet(sh)
    used={c[2] for c in C if c[0]==sh}|{pwrname(n) for c in C if c[0]==sh for n in c[5].values() if n in POWER}
    txt=[f'(text "{title}: {desc}" (at 20.32 22.86 0) (effects (font (size 2 2) bold) (justify left bottom)) (uuid {U()}))',
         f'(text "Italic text under each part (Design_Name) is the designator used in the HTML schematics and BOM. Connections are made with net labels and power symbols." (at 20.32 30.48 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {U()}))']
    content=(header()+f'(uuid {SHEET_UUID[sh]})\n(paper "A3")\n(title_block (title "{PROJ} - sheet {title}") (company "") (rev "0.1"))\n'
             +libsyms(used)+'\n'+'\n'.join(txt+items)+'\n)\n')
    open(f'{OUT}/{sh}.kicad_sch','w',encoding='utf-8').write(content)
# root
blocks=[]
for i,(sh,title,desc) in enumerate(SHEETS):
    x=30.48+(i%3)*76.2; y=50.8+(i//3)*40.64
    blocks.append(f'(sheet (at {fmt(x)} {fmt(y)}) (size 60.96 25.4) (fields_autoplaced) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {SHEET_UUID[sh]})\n'
      f'  (property "Sheetname" "{title}" (at {fmt(x)} {fmt(y-0.71)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
      f'  (property "Sheetfile" "{sh}.kicad_sch" (at {fmt(x)} {fmt(y+26.0)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
      f'  (instances (project "{PROJ}" (path "/{ROOT_UUID}" (page "{i+2}")))))')
root=(header()+f'(uuid {ROOT_UUID})\n(paper "A4")\n(title_block (title "{PROJ} — 8-channel precision output board, channel 1 precision output") (rev "0.1") (comment 1 "Sheets 1-1, 1, 2, 3, 3-1, 4, 5; inter-sheet nets via global labels and power symbols"))\n(lib_symbols)\n'
      +f'(text "BMS_AOUT channel 1 precision output (HTML sheets 1-1, 1, 2, 3, 3-1, 4, 5)\\nBoard rails +12V_ISO, +12V_PRI, +9V_A, +5V_A_LDO, -3V3, +3V3_D come from sheets 5-1 to 5-5 (not in this project)\\nMCU nets: DAC_CS_CH1, SPI_SCLK, SPI_SDI, I_MON_CH1, V_P_MON_CH1 (option)" (at 30.48 30.48 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))\n'
      +'\n'.join(blocks)+f'\n(sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{PROJ}.kicad_sch','w',encoding='utf-8').write(root)
# project-local symbol library + table + project file
lib='(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+'\n'.join(SYMS[n].replace('(symbol "BMS:','(symbol "',1) for n in sorted(SYMS))+'\n)\n'
open(f'{OUT}/BMS.kicad_sym','w',encoding='utf-8').write(lib)
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table\n  (lib (name "BMS")(type "KiCad")(uri "${KIPRJMOD}/BMS.kicad_sym")(options "")(descr "BMS_AOUT project symbols"))\n)\n')
json.dump({"meta":{"filename":f"{PROJ}.kicad_pro","version":1},"schematic":{"drawing":{"default_line_thickness":6.0}},"sheets":[[ROOT_UUID,""]]+[[SHEET_UUID[s[0]],s[1]] for s in SHEETS]},open(f'{OUT}/{PROJ}.kicad_pro','w'),indent=2,ensure_ascii=False)
json.dump({'comps':[[c[0],c[1],c[2],c[3],c[4],c[5],c[6]] for c in C],'kinds':{n:kind(n) for n in net_sheets}},open(f'{OUT}/../expected.json','w'),ensure_ascii=False)
print('components',len(C),'nets',len(net_sheets))
