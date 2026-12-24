import uuid, re, os, sys, json
from kiutils.symbol import SymbolLib
OUT=sys.argv[1]; PROJ='BMS_AOUT_CH1'
# Readback = two Microchip MCP3564R-E/ST (24-bit, 8 inputs = 4 differential pairs); replaced the single ADS1258.
# Sheet 3-1 gets the per-channel OPA2333 buffer; sheet 3-2 holds U_ADCA/U_ADCB, REF5030, RB_BIAS 1.2 V and the +3V3_ADC LDO.
# MCP3564R TSSOP-20 pin numbers from Microchip DS20006391C, Table 3-1.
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
    ('REF5040','Reference_Voltage','REF5040ID'),('BAT54S','Diode','BAT54S'),('BAV199','Diode','BAT54S'),('FerriteBead','Device','FerriteBead'),('Q_PMOS_GDS','Device','Q_PMOS_GDS'),('Fuse','Device','Fuse'),('C_Polarized','Device','C_Polarized'),('L','Device','L'),('L_CM','Device','L_Coupled'),('Crystal','Device','Crystal')]:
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
# LMH6321 SO PowerPAD-8 (DDA): 1 EF 2 CL 3 VIN 4 V- 5 GND 6 VOUT 7 V+ 8 NC, exposed pad = V- (TI SNOSAL8D)
SYMS['LMH6321']=custom('LMH6321','U',7.62,7.62,[
  pin('input',-10.16,0,0,'VIN',3),pin('output',10.16,0,180,'VOUT',6),pin('power_in',0,10.16,270,'V+',7),pin('power_in',0,-10.16,90,'V-',4),
  pin('input',-10.16,-5.08,0,'CL',2),pin('open_collector',10.16,-5.08,180,'EF',1),pin('power_in',2.54,-10.16,90,'GND',5),pin('no_connect',7.62,5.08,180,'NC',8,hide=True)],
  '300mA buffer, SO PowerPAD-8 DDA; ISC = 400 x VPROG/REXT; EF low on thermal shutdown; pad = V-')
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
# TPS7A3001 DGN (MSOP-8 PowerPAD), negative LDO: 1 OUT 2 FB 3 NC 4 GND 5 EN 6 NR/SS 7 DNC 8 IN, PAD
SYMS['TPS7A3001']=custom('TPS7A3001','U',10.16,7.62,[
  pin('power_in',-12.7,2.54,0,'IN',8),pin('input',-12.7,-2.54,0,'EN',5),pin('power_out',12.7,2.54,180,'OUT',1),pin('input',12.7,-2.54,180,'FB',2),
  pin('passive',-5.08,-10.16,90,'NR/SS',6),pin('power_in',0,-10.16,90,'GND',4),pin('passive',5.08,-10.16,90,'PAD',9),
  pin('no_connect',-10.16,0,0,'NC',3,hide=True),pin('no_connect',10.16,0,180,'DNC',7,hide=True)],
  '-200mA -36V low-noise negative LDO, MSOP-8 DGN (pinout to verify against TI SBVS125)')
# TLV76733 DGN fixed 3.3V: 1 OUT 2 SNS 3 NC 4 GND 5 EN 6 GND 7 NC 8 IN, PAD
SYMS['TLV76733']=custom('TLV76733','U',10.16,7.62,[
  pin('power_in',-12.7,2.54,0,'IN',8),pin('input',-12.7,-2.54,0,'EN',5),pin('power_out',12.7,2.54,180,'OUT',1),pin('input',12.7,-2.54,180,'SNS',2),
  pin('power_in',-5.08,-10.16,90,'GND',4),pin('passive',0,-10.16,90,'GND',6),pin('passive',5.08,-10.16,90,'PAD',9),
  pin('no_connect',-10.16,0,0,'NC',3,hide=True),pin('no_connect',10.16,0,180,'NC',7,hide=True)],
  '1A fixed 3.3V LDO, HVSSOP-8 DGN (pinout to verify against TI SLVSE84)')
# TPS7A8101 DRB (VSON-8, SBVS179B): 1 OUT 2 OUT 3 FB 4 GND 5 EN 6 NR 7 IN 8 IN, pad GND
SYMS['DAC60508']=custom('DAC60508','U',10.16,12.7,[
  pin('passive',-12.7,7.62,0,'REF',1),pin('power_in',-12.7,5.08,0,'VDD',7),pin('power_in',-12.7,2.54,0,'VIO',16),
  pin('input',-12.7,-2.54,0,'~{CS}',12),pin('input',-12.7,-5.08,0,'SCLK',13),pin('input',-12.7,-7.62,0,'SDI',14),pin('tri_state',-12.7,-10.16,0,'SDO/ALARM',15),
  pin('output',12.7,10.16,180,'OUT0',2),pin('output',12.7,7.62,180,'OUT1',3),pin('output',12.7,5.08,180,'OUT2',4),pin('output',12.7,2.54,180,'OUT3',5),
  pin('output',12.7,0,180,'OUT4',8),pin('output',12.7,-2.54,180,'OUT5',9),pin('output',12.7,-5.08,180,'OUT6',10),pin('output',12.7,-7.62,180,'OUT7',11),
  pin('power_in',0,-15.24,90,'GND',6),pin('passive',5.08,-15.24,90,'PAD',17)],
  'Octal 12-bit SPI voltage-output DAC, internal 2.5V reference, WQFN-16 RTE 3x3 with thermal pad; pinout per TI SLASEL1D Pin Functions')
SYMS['TMP1075']=custom('TMP1075','U',10.16,10.16,[
  pin('bidirectional',-12.7,5.08,0,'SDA',1),pin('input',-12.7,2.54,0,'SCL',2),pin('open_collector',-12.7,-2.54,0,'ALERT',3),
  pin('input',12.7,5.08,180,'A0',7),pin('input',12.7,2.54,180,'A1',6),pin('input',12.7,0,180,'A2',5),
  pin('power_in',0,12.7,270,'V+',8),pin('power_in',0,-12.7,90,'GND',4),pin('passive',5.08,-12.7,90,'PAD',9)],
  'I2C/SMBus temperature sensor, LM75 compatible, WSON-8 DSG 2x2 with thermal pad 9, +-1C (-40..75C), +-2C (-55..125C); pinout per TI SBOS854F Table 5-1')
SYMS['TPS7A8101']=custom('TPS7A8101','U',10.16,7.62,[
  pin('power_in',-12.7,5.08,0,'IN',8),pin('passive',-12.7,0,0,'IN',7),pin('input',-12.7,-5.08,0,'EN',5),
  pin('power_out',12.7,5.08,180,'OUT',1),pin('passive',12.7,0,180,'OUT',2),pin('input',12.7,-5.08,180,'FB',3),
  pin('passive',-5.08,-10.16,90,'NR',6),pin('power_in',0,-10.16,90,'GND',4),pin('passive',5.08,-10.16,90,'PAD',9)],
  '1A low-dropout adjustable LDO, VSON-8 DRB 3x3, VFB 0.8V (TI SBVS179B)')
# TPS62933F SOT-583 (DRL): 1 RT 2 EN 3 VIN 4 GND 5 SW 6 BST 7 SS 8 FB
SYMS['TPS62933F']=custom('TPS62933F','U',10.16,7.62,[
  pin('power_in',-12.7,5.08,0,'VIN',3),pin('input',-12.7,0,0,'EN',2),pin('passive',-12.7,-5.08,0,'RT',1),
  pin('passive',12.7,5.08,180,'BST',6),pin('power_out',12.7,0,180,'SW',5),pin('input',12.7,-5.08,180,'FB',8),
  pin('passive',-2.54,-10.16,90,'SS',7),pin('power_in',2.54,-10.16,90,'GND',4)],
  '3.8-30V 3A sync buck, FCCM, SOT-583 DRL (pinout to verify against TI SLUSEA4)')
# TPS63710 DRR (WSON-12) inverting buck: 1 VAUX 2 EN 3 PG 4 VREF 5 FB 6 CAP 7 VOUT 8 SW 9 GND 10 GND 11 CP 12 VIN, pad GND (TI SLVSD44A table 1)
SYMS['TPS63710']=custom('TPS63710','U',10.16,10.16,[
  pin('power_in',-12.7,7.62,0,'VIN',12),pin('input',-12.7,2.54,0,'EN',2),pin('open_collector',-12.7,-2.54,0,'PG',3),pin('passive',-12.7,-7.62,0,'VAUX',1),
  pin('passive',12.7,7.62,180,'CP',11),pin('output',12.7,2.54,180,'SW',8),pin('input',12.7,-2.54,180,'VOUT',7),
  pin('passive',-5.08,12.7,270,'VREF',4),pin('input',0,12.7,270,'FB',5),pin('passive',5.08,12.7,270,'CAP',6),
  pin('power_in',-5.08,-12.7,90,'GND',10),pin('passive',0,-12.7,90,'GND',9),pin('passive',5.08,-12.7,90,'PAD',13)],
  'Low-noise synchronous inverting buck, -1 to -5.5 V, 1 A, 1.5 MHz, WSON-12 DRR (TI SLVSD44A)')
# Murata NMA1205SC SIP: 1 -VIN 2 +VIN 5 -VOUT 6 0V 7 +VOUT
SYMS['NMA1205SC']=custom('NMA1205SC','PS',10.16,7.62,[
  pin('power_in',-12.7,5.08,0,'+VIN',2),pin('power_in',-12.7,-5.08,0,'-VIN',1),
  pin('power_out',12.7,5.08,180,'+VOUT',7),pin('power_out',12.7,0,180,'0V',6),pin('power_out',12.7,-5.08,180,'-VOUT',5)],
  '1W isolated +-5V DC-DC, SIP (pinout to verify against Murata NMA datasheet)')
# TRACO TEN 40-1212: 1 +VIN 2 -VIN 3 ON/OFF 4 +VOUT 5 -VOUT 6 TRIM (from TEN 40E table)
SYMS['TEN40-1212']=custom('TEN40-1212','PS',10.16,7.62,[
  pin('power_in',-12.7,5.08,0,'+VIN',1),pin('power_in',-12.7,-5.08,0,'-VIN',2),pin('input',-12.7,0,0,'ON/OFF',3),
  pin('power_out',12.7,5.08,180,'+VOUT',4),pin('power_out',12.7,-5.08,180,'-VOUT',5),pin('input',12.7,0,180,'TRIM',6)],
  '40W 12V 3.3A isolated DC-DC 1.6kVDC (pinout per TRACO TEN 40E datasheet, Apr 2026)')
# REF3030 SOT-23-3 (DBZ): 1 IN 2 OUT 3 GND (TI SBVS032 table 5-1)
SYMS['REF3030']=custom('REF3030','U',7.62,5.08,[
  pin('power_in',-10.16,0,0,'IN',1),pin('power_out',10.16,0,180,'OUT',2),pin('power_in',0,-7.62,90,'GND',3)],
  'Series voltage reference, SOT-23-3 DBZ')
# ADS1258 VQFN-48 (RTC). Pin numbers from the TI ADS1258 datasheet SBAS297G pin assignment table.
# Pin 49 = exposed thermal pad, internally connected to AVSS; connect to AVSS (AGND).
ADS1258_PINNUM={'AIN3':'1','AIN2':'2','AIN1':'3','AIN0':'4','AVSS':'5','AVDD':'6','PLLCAP':'7','XTAL1':'8','XTAL2':'9',
                'PWDN':'10','RESET':'11','CLKSEL':'12','CLKIO':'13',**{f'GPIO{g}':str(14+g) for g in range(8)},
                'SCLK':'22','DIN':'23','DOUT':'24','DRDY':'25','START':'26','CS':'27','DVDD':'28','DGND':'29',
                'VREFN':'30','VREFP':'31','AINCOM':'32','AIN15':'33','AIN14':'34','AIN13':'35','AIN12':'36','AIN11':'37','AIN10':'38',
                'AIN9':'39','AIN8':'40','ADCINN':'41','ADCINP':'42','MUXOUTN':'43','MUXOUTP':'44','AIN7':'45','AIN6':'46','AIN5':'47','AIN4':'48','EP':'49'}
assert sorted(int(v) for v in ADS1258_PINNUM.values())==list(range(1,50))
def _an(n): return ADS1258_PINNUM.get(n,n)
_ad=[]
for i in range(16): _ad.append(pin('input',-20.32,round(27.94-i*2.54-(2.54 if i>=8 else 0),2),0,f'AIN{i}',_an(f'AIN{i}')))
_ad+= [pin('input',-20.32,-17.78,0,'AINCOM',_an('AINCOM')),pin('input',-20.32,-22.86,0,'VREFP',_an('VREFP')),pin('input',-20.32,-25.4,0,'VREFN',_an('VREFN')),
       pin('output',-20.32,-30.48,0,'MUXOUTP',_an('MUXOUTP')),pin('output',-20.32,-33.02,0,'MUXOUTN',_an('MUXOUTN')),
       pin('input',-20.32,-35.56,0,'ADCINP',_an('ADCINP')),pin('input',-20.32,-38.1,0,'ADCINN',_an('ADCINN'))]
_ad+= [pin('input',20.32,27.94,180,'SCLK',_an('SCLK')),pin('input',20.32,25.4,180,'DIN',_an('DIN')),pin('output',20.32,22.86,180,'DOUT',_an('DOUT')),
       pin('input',20.32,20.32,180,'~{CS}',_an('CS')),pin('input',20.32,15.24,180,'START',_an('START')),pin('output',20.32,12.7,180,'~{DRDY}',_an('DRDY')),
       pin('input',20.32,7.62,180,'~{PWDN}',_an('PWDN')),pin('input',20.32,5.08,180,'~{RESET}',_an('RESET')),
       pin('input',20.32,0,180,'CLKSEL',_an('CLKSEL')),pin('bidirectional',20.32,-2.54,180,'CLKIO',_an('CLKIO')),
       pin('input',20.32,-7.62,180,'XTAL1',_an('XTAL1')),pin('passive',20.32,-10.16,180,'XTAL2',_an('XTAL2')),pin('passive',20.32,-15.24,180,'PLLCAP',_an('PLLCAP'))]
for g in range(8): _ad.append(pin('bidirectional',20.32,round(-20.32-g*2.54,2),180,f'GPIO{g}',_an(f'GPIO{g}')))
_ad+= [pin('power_in',-7.62,40.64,270,'AVDD',_an('AVDD')),pin('power_in',7.62,40.64,270,'DVDD',_an('DVDD')),
       pin('power_in',-7.62,-43.18,90,'AVSS',_an('AVSS')),pin('power_in',7.62,-43.18,90,'DGND',_an('DGND')),pin('passive',0,-43.18,90,'EP',_an('EP'))]
SYMS['ADS1158']=custom('ADS1158','U',17.78,38.1,_ad,'16-bit sigma-delta ADC, ADS1258 pinout and register map (ID4 = 1), 16 single-ended / 8 differential inputs, MUXOUT/ADCIN for external buffer, VQFN-48 RTC, pin 49 = exposed pad (AVSS)')
SYMS['ADS1258']=custom('ADS1258','U',17.78,38.1,_ad,'24-bit sigma-delta ADC, 16 single-ended / 8 differential inputs, MUXOUT/ADCIN for external buffer, VQFN-48 RTC, pin 49 = exposed pad (AVSS)')

# MCP3564R TSSOP-20 (DS20006391C Table 3-1): 1 AVDD 2 AGND 3 REFIN- 4 REFIN+/OUT 5-12 CH0-CH7 13 CS 14 SCK 15 SDI 16 SDO 17 IRQ/MDAT 18 MCLK 19 DGND 20 DVDD
MCP3564R_PINNUM={'AVDD':'1','AGND':'2','REFIN-':'3','REFIN+':'4','CH0':'5','CH1':'6','CH2':'7','CH3':'8','CH4':'9','CH5':'10','CH6':'11','CH7':'12',
                 'CS':'13','SCK':'14','SDI':'15','SDO':'16','IRQ':'17','MCLK':'18','DGND':'19','DVDD':'20'}
assert sorted(int(v) for v in MCP3564R_PINNUM.values())==list(range(1,21))
_m=MCP3564R_PINNUM
_mp=[pin('input',-15.24,round(12.7-i*2.54,2),0,f'CH{i}',_m[f'CH{i}']) for i in range(8)]
_mp+=[pin('input',-15.24,-10.16,0,'REFIN+/OUT',_m['REFIN+']),pin('input',-15.24,-12.7,0,'REFIN-',_m['REFIN-']),
      pin('input',15.24,12.7,180,'SCK',_m['SCK']),pin('input',15.24,10.16,180,'SDI',_m['SDI']),pin('output',15.24,7.62,180,'SDO',_m['SDO']),
      pin('input',15.24,5.08,180,'~{CS}',_m['CS']),pin('output',15.24,0,180,'~{IRQ}/MDAT',_m['IRQ']),pin('bidirectional',15.24,-5.08,180,'MCLK',_m['MCLK']),
      pin('power_in',-5.08,17.78,270,'AVDD',_m['AVDD']),pin('power_in',5.08,17.78,270,'DVDD',_m['DVDD']),
      pin('power_in',-5.08,-17.78,90,'AGND',_m['AGND']),pin('power_in',5.08,-17.78,90,'DGND',_m['DGND'])]
SYMS['MCP3564R']=custom('MCP3564R','U',12.7,15.24,_mp,'24-bit delta-sigma ADC, 8 single-ended / 4 differential inputs, MUX + SCAN, internal 2.4 V reference (VREF_SEL), TSSOP-20 (Microchip DS20006391C)')
# OPA2333 VSSOP-8 dual: 1 OUTA 2 -INA 3 +INA 4 V- 5 +INB 6 -INB 7 OUTB 8 V+ (single symbol with both units)
SYMS['OPA2333']=custom('OPA2333','U',7.62,7.62,[pin('input',-10.16,5.08,0,'+INA','3'),pin('input',-10.16,2.54,0,'-INA','2'),pin('output',10.16,5.08,180,'OUTA','1'),
  pin('input',-10.16,-2.54,0,'+INB','5'),pin('input',-10.16,-5.08,0,'-INB','6'),pin('output',10.16,-2.54,180,'OUTB','7'),
  pin('power_in',0,10.16,270,'V+','8'),pin('power_in',0,-10.16,90,'V-','4')],'dual zero-drift RRIO op-amp, VSSOP-8 (DGK)')
del SYMS['ADS1158'], SYMS['ADS1258']  # not used in this build
PWR_TPL=('(symbol "BMS:{n}" (power) (pin_names (offset 0)) (in_bom yes) (on_board yes)\n (property "Reference" "#PWR" (at 0 -3.81 0) (effects (font (size 1.27 1.27)) hide))\n'
 ' (property "Value" "{n}" (at 0 3.556 0) (effects (font (size 1.27 1.27))))\n (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
 ' (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n (symbol "{n}_0_1" (polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none))) (polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none))))\n'
 ' (symbol "{n}_1_1" (pin power_in line (at 0 0 90) (length 0) hide (name "{n}" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))))')
POWER=['+9V_A_CH1','+5V_A_CH1','-3V3_A_CH1','-3V3_A','+10V5_CH1','-3V3','+3V3_D','AGND','GND_PWR','+9V_A','+5V_A','+5V_A_LDO','+12V_ISO','+12V_PRI','+3V3_P','PGND','+12V_IN','+3V3_DA','VDDA','+3V3_ADC']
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
add(REF,'U101','REF5040','REF5040IDR','U4',{'1':'NC','2':'+9V_A_CH1','3':'NC','4':'AGND','5':'REF_NR','6':'VREF_RAW','7':'NC','8':'NC'},note='high grade (+-0.05 %, 3 ppm/C max); DNC 1/8, TEMP 3, NC 7 left open')
add(REF,'C101','C','1u','C_IN',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(REF,'C102','C','100n','C_IN2',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(REF,'C103','C','1u','C6 (NR)',{'1':'REF_NR','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)')
add(REF,'R101','R','1R','R_ESR',{'1':'VREF_RAW','2':'REF_ESR'},note='Vishay CRCW06031R00FKEA (1% 0.1W 0603, AEC-Q200); keeps C5 ESR at 1-1.5 ohm (datasheet: <= 1.5 ohm for stability, 1-1.5 ohm for lowest noise); 0R only if C5 itself has 1-1.5 ohm ESR')
add(REF,'C104','C','10u','C5',{'1':'REF_ESR','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')
add(REF,'U102','OPA189','OPA189ID','U_RB',{'1':'NC','2':'RB_FB','3':'VREF_RAW','4':'-3V3_A_CH1','5':'NC','6':'RB_OUT','7':'+9V_A_CH1','8':'NC'},note='TI OPA189IDR (SOIC-8, reel)')
add(REF,'R102','R','10R','R_ISO',{'1':'RB_OUT','2':'VREF_BUF_A'},note='Vishay CRCW060310R0FKEA (1% 0.1W 0603, AEC-Q200)')
add(REF,'R103','R','1k','RF',{'1':'VREF_BUF_A','2':'RB_FB'},note='Vishay CRCW06031K00FKEA (1% 0.1W 0603, AEC-Q200); Kelvin at VREF star point')
add(REF,'C105','C','1n C0G','CF',{'1':'RB_OUT','2':'RB_FB'},note='Murata GCM1885C1H102JA16D (C0G 50V 0603, AEC-Q200)')
add(REF,'C106','C','100n','C(U_RB)+',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(REF,'C107','C','100n','C(U_RB)-',{'1':'-3V3_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
# sheet 1
add(S1,'U201','DAC8830','DAC8830IDR','U5',{'1':'DAC_OUT','2':'AGND','3':'VREF_BUF_A','4':'DAC_CS_CH1','5':'SPI_SCLK','6':'SPI_SDI','7':'AGND','8':'+5V_A_CH1'})
add(S1,'C201','C','100n','C_DAC',{'1':'+5V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S1,'C202','C','100n','C_VREF',{'1':'VREF_BUF_A','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S1,'C208','C','10u X7R 10V','C_VREF2',{'1':'VREF_BUF_A','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200); DAC8830 datasheet: 10 uF || 0.1 uF at VREF; U_RB buffer PM approx. 80 deg (AC model)')
add(S1,'C203','C','1n C0G','C_F',{'1':'DAC_OUT','2':'AGND'},note='Murata GCM1885C1H102JA16D (C0G 50V 0603, AEC-Q200)')
add(S1,'U202','OPA189','OPA189ID','U3',{'1':'NC','2':'LOOP_FB','3':'DAC_OUT','4':'-3V3_A_CH1','5':'NC','6':'DRV_CH1','7':'+9V_A_CH1','8':'NC'},note='TI OPA189IDR (SOIC-8, reel)')
add(S1,'C204','C','100n','C(U3)+',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S1,'C205','C','100n','C(U3)-',{'1':'-3V3_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S1,'C206','C','1n C0G','Cc',{'1':'DRV_CH1','2':'LOOP_FB'},note='Murata GCM1885C1H102JA16D (C0G 50V 0603, AEC-Q200); 1 nF checked by AC model; consider 10 nF only for >= 10 uF ceramic load')
add(S1,'R201','R','10k 0.1%','Rg',{'1':'LOOP_FB','2':'AGND'},note='Vishay TNPW060310K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)')
add(S1,'R202','R','2.5k 0.1%','Rf',{'1':'V_SENSE_CH1','2':'LOOP_FB'},note='Vishay TNPW06032K50BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)')
add(S1,'C207','C','1n C0G','C_HF',{'1':'NODE_P_CH1','2':'HF_RC'},note='Murata GCM1885C1H102JA16D (C0G 50V 0603, AEC-Q200)')
add(S1,'R204','R','1k','R_HF',{'1':'HF_RC','2':'LOOP_FB'},note='Vishay CRCW06031K00FKEA (1% 0.1W 0603, AEC-Q200); in series with C_HF: keeps node-P pole out of the HF loop; PM 60 deg worst case (AC model, OPA189 SBOS830I Zo)')
add(S1,'D201','D','BAS116','D5',{'2':'DAC_OUT','1':'ILIM_CL'},note='Nexperia BAS116-Q (SOT23, AEC-Q101), same part as D302')
add(S1,'R203','R','1k','R_CL',{'1':'ILIM_CL','2':'ILIM_CH1'},note='Vishay CRCW06031K00FKEA (1% 0.1W 0603, AEC-Q200)')
# sheet 2
add(S2,'U301','INA181A1','INA181A1IDBVR','U6',{'3':'CS_HI_CH1','4':'NODE_P_CH1','6':'+5V_A_CH1','2':'AGND','5':'AGND','1':'I_MON'})
add(S2,'C301','C','100n','C_INA',{'1':'+5V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S2,'U302','OPA189','OPA189ID','U7',{'1':'NC','2':'ILIM_INT','3':'V_LIM','4':'-3V3_A_CH1','5':'NC','6':'ILIM_CH1','7':'+9V_A_CH1','8':'NC'},note='TI OPA189IDR (SOIC-8, reel)')
add(S2,'C302','C','100n','C(U7)+',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S2,'C303','C','100n','C(U7)-',{'1':'-3V3_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S2,'R301','R','10.0k 0.1%','R1',{'1':'VREF_BUF_A','2':'V_LIM'},note='Vishay TNPW060310K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200); V_LIM fixed 4.096 x 4.42/14.42 = 1.2555 V; I_LIM = (2 x V_LIM - V_ADJ) / 10 ohm'); add(S2,'R302','R','4.42k 0.1%','R2',{'1':'V_LIM','2':'AGND'},note='Vishay TNPW06034K42BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)')
add(S2,'R303','R','10k 0.1%','R3',{'1':'I_MON','2':'ILIM_INT'},note='Vishay TNPW060310K0BEEA, 10k 0.1% 25ppm thin film; ratio pair with R308: same part, same reel'); add(S2,'R308','R','10k 0.1%','R_ADJ',{'1':'V_ADJ_CH1','2':'ILIM_INT'},note='Vishay TNPW060310K0BEEA (same reel as R303); V_ADJ 0 V -> 251 mA, 2.5 V -> 1.1 mA; I_LIM = (2.511 V - V_ADJ) x 100 mA/V; V_ADJ_CH1 from U303 OUT0; place at U302 pin 2, long trace on the V_ADJ side'); add(S2,'R305','R','2.2k','R_I',{'1':'ILIM_INT','2':'ILIM_RC'},note='Vishay CRCW06032K20FKEA, 2.2k 1% 0.1W 0603; PI zero 7.2 kHz with C_I: current-limit loop PM >= 92 deg from short to 20 ohm (AC model); keep R_I/R3 small for capacitive loads')
add(S2,'C304','C','10n C0G','C_I',{'1':'ILIM_RC','2':'ILIM_CH1'},note='Murata GCM1885C1H103JA16D, 10nF 5% 50V C0G 0603; integrator cap, C0G required (no DC-bias loss, low DA)')
add(S2,'R306','R','1.8k','R_CP1',{'1':'ILIM_CH1','2':'ILIM_CLP'},note='Vishay CRCW06031K80FKEA, 1.8k 1% 0.1W 0603; anti-windup clamp divider: ILIM held at (V_LIM + Vf) x 2.8k/1.0k = approx. 4.4-6.8 V (BAS116-Q VF), above DAC_OUT max 4.096 V, independent of V_ADJ')
add(S2,'R307','R','1k','R_CP2',{'1':'ILIM_CLP','2':'AGND'},note='Vishay CRCW06031K00FKEA, 1k 1% 0.1W 0603 (same part as R304); clamp divider bottom, ratio with R306 sets ILIM clamp')
add(S2,'D302','D','BAS116','D_CP',{'2':'ILIM_CLP','1':'ILIM_INT'},note='low-leakage clamp diode (Nexperia BAS116-Q: IR typ 3 pA, max 5 nA at 75 V), reverse biased while limiting')
add(S2,'U303','DAC60508','DAC60508ZRTER','U_LIM',{'1':'DACL_REF','7':'+5V_A','16':'+3V3_D','12':'DAC_CS_LIM','13':'SPI_SCLK','14':'SPI_SDI','15':'SPI_SDO','2':'V_ADJ_CH1','3':'V_ADJ_CH2','4':'V_ADJ_CH3','5':'V_ADJ_CH4','8':'V_ADJ_CH5','9':'V_ADJ_CH6','10':'V_ADJ_CH7','11':'V_ADJ_CH8','6':'AGND','17':'AGND'},note='one per board: current-limit DAC for 8 channels. Z version powers up at code 0 (V_ADJ 0 V = 251 mA). Firmware writes GAIN reg 0x01FF (REF-DIV /2, buffer x2) -> 0-2.5 V, 0.61 mV/LSB = 0.06 mA; SDO tri-state when CS high (shared SPI)')
add(S2,'C305','C','220n','C_DREF',{'1':'DACL_REF','2':'AGND'},note='Murata GCM188R71H224KA64D (X7R 50V 0603, AEC-Q200); REF pin, >= 150 nF (SLASEL1D 8.3.2)')
add(S2,'C306','C','100n','C_DVDD',{'1':'+5V_A','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S2,'C307','C','1u','C_DVDD2',{'1':'+5V_A','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200); VDD 1-10 uF + 0.1 uF (SLASEL1D 10)')
add(S2,'C308','C','100n','C_DVIO',{'1':'+3V3_D','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S2,'R304','R','1k','R_IM',{'1':'I_MON','2':'I_MON_CH1'},note='Vishay CRCW06031K00FKEA, 1k 1% 0.1W 0603; I_MON -> MCU ADC')
add(S2,'D301','BAT54S','BAT54S-A','D_IM',{'1':'AGND','2':'VDDA','3':'I_MON_CH1'},note='SMC BAT54S-A (AEC-Q101), clamp to VDDA/AGND; leakage up to approx. 28 uA at 85C adds up to +2.8 mA to MCU I_MON reading')
add(S2,'C309','C','10n C0G','C_IM',{'1':'I_MON_CH1','2':'AGND'},note='Murata GCM1885C1H103JA16D, 10nF 5% 50V C0G 0603, AEC-Q200; at MCU ADC pin: R304 1k + 10 nF = 15.9 kHz')
# sheet 3
add(S3,'U401','LMH6321','LMH6321MRX/NOPB','U1',{'3':'BUF_IN','6':'CS_HI_CH1','7':'+10V5_CH1','4':'-3V3','2':'BUF_CL','1':'BUF_EF_N','5':'GND_PWR','8':'NC'},note='SO PowerPAD-8 (DDA), pad = V- -> -3V3 pour with thermal vias; RthJA 37.8 C/W')
add(S3,'R401','R','14.7k 1%','R_CL',{'1':'+10V5_CH1','2':'BUF_CL'},note='Vishay CRCW060314K7FKEA (1% 0.1W 0603, AEC-Q200); ISC = 400 x 10.52 V / 14.7k = 286 mA nominal, 266-316 mA over temperature, above 259 mA worst loop limit')
add(S3,'R405','R','10k','R_EF',{'1':'+3V3_D','2':'BUF_EF_N'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200); one per board: EF of all 8 channels wired-OR -> MCU EXTI, low = thermal shutdown')
add(S3,'R402','R','2.2k','R_IN',{'1':'DRV_CH1','2':'BUF_FF'},note='Vishay CRCW06032K20FKEA (1% 0.1W 0603, AEC-Q200); limits input clamp current to < 2 mA when output is off (SNOSAL8D 6.5)')
add(S3,'C406','C','2.2n C0G','C_FF',{'1':'DRV_CH1','2':'BUF_FF'},note='Murata GCM1885C1H222JA16D (C0G 50V 0603, AEC-Q200); feed-forward across R_IN, >= 5 x RIN/R_IN x CIN = 2.0 nF (SNOSAL8D 6.6)')
add(S3,'R406','R','100R','R_VIN',{'1':'BUF_FF','2':'BUF_IN'},note='Vishay CRCW0603100RFKEA (1% 0.1W 0603, AEC-Q200); at LMH6321 VIN pin: damps source inductance (SNOSAL8D 6.4)')
add(S3,'R403','R','0R5 1% 0.5W','R_CS',{'1':'CS_HI_CH1','2':'NODE_P_CH1'},note='TT Welwyn LR1206-R50FW, 0.5 ohm 1% 0.5W +-100ppm/C, AEC-Q200; Kelvin sense at pad inner ends')
add(S3,'C401','C','100n','C1',{'1':'+10V5_CH1','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S3,'C402','C','10u','C2',{'1':'+10V5_CH1','2':'GND_PWR'},note='Murata GCM31CR71C106KA64L (X7R 16V 1206, AEC-Q200)')
add(S3,'C403','C','100n','C3',{'1':'-3V3','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S3,'C404','C','10u','C4',{'1':'-3V3','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')
add(S3,'D401','D_Schottky','RB160MM-40','D1',{'1':'NODE_P_CH1','2':'GND_PWR'},note='ROHM RB160MM-40TR, 40V 1A low-VF Schottky, SOD-123FL (PMDU), VF 0.51V max @1A, IR 30uA max @40V')
add(S3,'R404','R','10k 1%','R_PD',{'1':'NODE_P_CH1','2':'GND_PWR'},note='Vishay CRCW060310K0FKEA (alt. Yageo RC0603FR-0710KL), 10k 1% +-100ppm 0.1W 75V 0603')
add(S3,'D402','D_Zener','SMA6J6.0A','D2',{'1':'NODE_P_CH1','2':'GND_PWR'},note='ST SMA6J6.0A-TR only (Bourns SMA6J6.0A-Q has IR 800uA), unidirectional TVS 600W, VRM 6.0V, IRM max 20uA@25C')
add(S3,'F401','Polyfuse','MF-NSMF050-2','F1',{'1':'NODE_P_CH1','2':'FORCE_OUT_CH1'},note='Bourns MF-NSMF050-2, 1206 PTC, Ihold 0.5A Itrip 1A, 13.2V; operating -40..85C: place away from LMH6321 copper')
add(S3,'C405','C','100n','C_OUT',{'1':'FORCE_OUT_CH1','2':'GND_PWR'},dnp=True,note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S3,'U402','TMP1075','TMP1075DSGR','U_TS',{'1':'I2C_SDA','2':'I2C_SCL','3':'TEMP_ALERT_N','4':'GND_PWR','5':'GND_PWR','6':'GND_PWR','7':'GND_PWR','8':'+3V3_D','9':'GND_PWR'},note='one per board: WSON-8 DSG, thermal pad 9 soldered to GND_PWR copper pour that runs to the LMH6321 row (SBOS854F Figure 8-4); place in middle of LMH6321 row; address 0x48 (A2..A0 = GND); T_LOCAL for firmware V_LIM table')
add(S3,'C407','C','100n','C_TS',{'1':'+3V3_D','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200); at U_TS V+ pin')
add(S3,'R407','R','4.7k','R_SDA',{'1':'+3V3_D','2':'I2C_SDA'},note='Vishay CRCW06034K70FKEA (1% 0.1W 0603, AEC-Q200); one per board: I2C pull-up')
add(S3,'R408','R','4.7k','R_SCL',{'1':'+3V3_D','2':'I2C_SCL'},note='Vishay CRCW06034K70FKEA (1% 0.1W 0603, AEC-Q200); one per board: I2C pull-up')
add(S3,'R409','R','10k','R_ALT',{'1':'+3V3_D','2':'TEMP_ALERT_N'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200); one per board: ALERT open-drain, low = over temperature (TOS) -> MCU EXTI')
# sheet 3-1
add(S31,'J501','Conn_01x04','F+ S+ S- F-','J1',{'1':'FORCE_OUT_CH1','2':'SNS_P','3':'SNS_N','4':'GND_PWR'},note='Phoenix Contact MC 1,5/ 4-G-3,81 (1803293), 4-pin 3.81 mm right-angle header; cable plug MC 1,5/ 4-ST-3,81 (1803594)')
add(S31,'D501','D_TVS','TPD1E10B06','D_E1',{'1':'SNS_P','2':'GND_PWR'},note='TI TPD1E10B06DPYR (X1SON 0402), bidirectional ESD next to J1'); add(S31,'D502','D_TVS','TPD1E10B06','D_E2',{'1':'SNS_N','2':'GND_PWR'},note='TI TPD1E10B06DPYR (X1SON 0402), bidirectional ESD next to J1')
add(S31,'R501','R','1k 1206','R_SL+',{'1':'SNS_P','2':'FORCE_OUT_CH1'},note='Vishay CRCW12061K00FKEA, 1k 1% 0.25W 200V 1206 (sense-fault dissipation up to 174 mW)'); add(S31,'R502','R','1k 1206','R_SL-',{'1':'SNS_N','2':'GND_PWR'},note='Vishay CRCW12061K00FKEA, 1k 1% 0.25W 200V 1206 (sense-fault dissipation up to 174 mW)')
add(S31,'R503','R','1k 1206','R_S1',{'1':'SNS_P','2':'SP_F'},note='Vishay CRCW12061K00FKEA (1% 0.25W 1206, AEC-Q200)'); add(S31,'R504','R','1k 1206','R_S2',{'1':'SNS_N','2':'SN_F'},note='Vishay CRCW12061K00FKEA (1% 0.25W 1206, AEC-Q200)')
add(S31,'C501','C','100p C0G 1%','C_cm1',{'1':'SP_F','2':'AGND'},note='Murata GCM1885C1H101FA16D (C0G 1% 50V 0603; confirm PN before order)'); add(S31,'C502','C','100p C0G 1%','C_cm2',{'1':'SN_F','2':'AGND'},note='Murata GCM1885C1H101FA16D (C0G 1% 50V 0603; confirm PN before order)')
add(S31,'C503','C','1n C0G','C_diff',{'1':'SP_F','2':'SN_F'},note='Murata GCM1885C1H102JA16D (C0G 50V 0603, AEC-Q200)')
add(S31,'D503','BAV199','BAV199','D_C1',{'1':'-3V3_A_CH1','2':'+9V_A_CH1','3':'SP_F'},note='Nexperia BAV199-Q (SOT23, AEC-Q101) low-leakage rail clamp; pin 1 A1, 2 K2, 3 K1/A2'); add(S31,'D504','BAV199','BAV199','D_C2',{'1':'-3V3_A_CH1','2':'+9V_A_CH1','3':'SN_F'},note='Nexperia BAV199-Q (SOT23, AEC-Q101) low-leakage rail clamp; pin 1 A1, 2 K2, 3 K1/A2')
add(S31,'U501','INA188','INA188IDR','U_S',{'1':'NC','8':'NC','3':'SP_F','2':'SN_F','5':'AGND','6':'V_SENSE_CH1','7':'+9V_A_CH1','4':'-3V3_A_CH1'},note='G=1, RG open; REF to AGND with a short trace (REF input 40 kohm)')
add(S31,'C504','C','100n','C(U_S)+',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)'); add(S31,'C505','C','100n','C(U_S)-',{'1':'-3V3_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S31,'R505','R','15k 0.1%','R_MON1',{'1':'NODE_P_CH1','2':'V_P_MON_CH1'},note='Vishay TNPW060315K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)'); add(S31,'R506','R','10k 0.1%','R_MON2',{'1':'V_P_MON_CH1','2':'AGND'},note='Vishay TNPW060310K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)')
add(S31,'C506','C','10n C0G','C_MON',{'1':'V_P_MON_CH1','2':'AGND'},note='Murata GCM1885C1H103JA16D, 10nF 5% 50V C0G 0603; V_P_MON = V_P / 2.5 -> STM32 ADC')
add(S31,'R507','R','100k ORNTA (1/4)','RN_RB-A',{'1':'SNS_P','2':'RB_P_CH1'},note='R507-R510 = one Vishay ORNTA1003 4-resistor matched network (ratio 0.05 %, tracking 5 ppm/C, verify)')
add(S31,'R508','R','100k ORNTA (2/4)','RN_RB-B',{'1':'RB_P_CH1','2':'RB_BIAS'})
add(S31,'R509','R','100k ORNTA (3/4)','RN_RB-C',{'1':'SNS_N','2':'RB_N_CH1'})
add(S31,'R510','R','100k ORNTA (4/4)','RN_RB-D',{'1':'RB_N_CH1','2':'RB_BIAS'},note='divide by 2 around RB_BIAS (1.2 V): RB_P - RB_N = (S+ - S-) / 2; RB_P = 0.6-3.15 V inside 0-3.3 V')
add(S31,'C507','C','10n C0G','C_RB',{'1':'RB_P_CH1','2':'RB_N_CH1'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200); place next to U_BUF inputs')
add(S31,'U502','OPA2333','OPA2333AIDGKR','U_BUF1',{'3':'RB_P_CH1','2':'BUF_P_CH1','1':'BUF_P_CH1','5':'RB_N_CH1','6':'BUF_N_CH1','7':'BUF_N_CH1','8':'+3V3_ADC','4':'AGND'},note='followers: MCP3564R input is 260 kohm differential (switched cap, gain 1), must not load the 100k network; supply +3V3_ADC keeps outputs inside AGND-0.1..AVDD+0.1')
add(S31,'R511','R','100R','R_AP',{'1':'BUF_P_CH1','2':'ADC_P_CH1'},note='Vishay CRCW0402100RFKED (1% 0402, AEC-Q200)'); add(S31,'R512','R','100R','R_AN',{'1':'BUF_N_CH1','2':'ADC_N_CH1'},note='Vishay CRCW0402100RFKED (1% 0402, AEC-Q200)')
add(S31,'C508','C','10n C0G','C_AD',{'1':'ADC_P_CH1','2':'ADC_N_CH1'},note='Murata GRM1555C1H103JA01D (C0G 50V 0402, commercial); at U_ADCA CH0/CH1, holds the pair while the MUX scans')
add(S31,'C509','C','100n','C_OP',{'1':'+3V3_ADC','2':'AGND'},note='Murata GCM155R71C104KA55D (X7R 16V 0402, AEC-Q200)')

S32='readback'
def _adc(ref,dn,chs,cs,irq,mclk,note):
    p={'AVDD':'+3V3_ADC','DVDD':'+3V3_ADC','AGND':'AGND','DGND':'AGND','REFIN+':'REF_ADC','REFIN-':'AGND',
       'SCK':'SPI_SCLK','SDI':'SPI_SDI','SDO':'SPI_SDO','CS':cs,'IRQ':irq,'MCLK':mclk}
    for k,c in enumerate(chs): p[f'CH{2*k}']=f'ADC_P_CH{c}'; p[f'CH{2*k+1}']=f'ADC_N_CH{c}'
    add(S32,ref,'MCP3564R','MCP3564R-E/ST',dn,{MCP3564R_PINNUM[k]:v for k,v in p.items()},note=note)
_n='SCAN = 0x0F00 (differential A-D = CH0-CH1, CH2-CH3, CH4-CH5, CH6-CH7); VREF_SEL = 0 (external REF_ADC); CLK_SEL = 10 (internal RC, MCLK pin high-Z); IRQ_MODE = 01 (IRQ push-pull); AZ_MUX = 1; SPI device address 01'
_adc('U1301','U_ADCA',(1,2,3,4),'ADC_CSA','ADC_IRQA','ADC_MCLKA','channels 1-4; '+_n)
_adc('U1302','U_ADCB',(5,6,7,8),'ADC_CSB','ADC_IRQB','ADC_MCLKB','channels 5-8; same settings as U_ADCA')
for i,(u,x) in enumerate((('A','1301'),('B','1302'))):
    b=1301+i*10
    add(S32,f'C{b}','C','100n','C_AV'+u,{'1':'+3V3_ADC','2':'AGND'},note='at AVDD pin 1')
    add(S32,f'C{b+1}','C','1u','C_AVB'+u,{'1':'+3V3_ADC','2':'AGND'})
    add(S32,f'C{b+2}','C','100n','C_DV'+u,{'1':'+3V3_ADC','2':'AGND'},note='at DVDD pin 20; datasheet: 10 uF + 0.1 uF')
    add(S32,f'C{b+3}','C','10u','C_DVB'+u,{'1':'+3V3_ADC','2':'AGND'})
    add(S32,f'C{b+4}','C','100n','C_RF'+u,{'1':'REF_ADC','2':'AGND'},note='at REFIN+/OUT pin 4; datasheet: 0.1 uF + 10 uF')
    add(S32,f'C{b+5}','C','10u','C_RFB'+u,{'1':'REF_ADC','2':'AGND'})
    add(S32,f'R{1301+i}','R','10k','R_MCLK'+u,{'1':f'ADC_MCLK{u}','2':'AGND'},note='MCLK is an input until CLK_SEL is written (default 00 = external clock); keep it from floating')
add(S32,'U1303','REF5040','REF5030IDR','U_RREF',{'1':'NC','2':'+9V_A','3':'NC','4':'AGND','5':'RREF_NR','6':'REF_ADC','7':'NC','8':'NC'},note='REF5030 3.0 V, same pinout as REF5040; drives both REFIN+ directly (no internal ref buffer when VREF_SEL = 0); total output C approx. 30 uF, within REF5030 datasheet range 1-50 uF, ESR <= 1.5 ohm (checked)')
add(S32,'C1321','C','1u','C_RI',{'1':'+9V_A','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(S32,'C1322','C','1u','C_RN',{'1':'RREF_NR','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)')
add(S32,'R1305','R','1','R_RR1',{'1':'REF_ADC','2':'REF_ADC_ESR'},note='Vishay CRCW06031R00FKEA (1% 0.1W 0603, AEC-Q200); 1 ohm in series with C_RR1 only (not in the signal path): REF5030 datasheet recommends output-cap ESR 1-1.5 ohm for lowest noise; 0 ohm also stable (ESR <= 1.5 ohm)'); add(S32,'C1323','C','10u','C_RR1',{'1':'REF_ADC_ESR','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)'); add(S32,'C1324','C','100n','C_RR2',{'1':'REF_ADC','2':'AGND'},note='Murata GCM155R71C104KA55D (X7R 16V 0402, AEC-Q200)')
add(S32,'R1303','R','15k 0.1%','R_BS1',{'1':'REF_ADC','2':'RB_BDIV'},note='Vishay TNPW060315K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)'); add(S32,'R1304','R','10k 0.1%','R_BS2',{'1':'RB_BDIV','2':'AGND'},note='Vishay TNPW060310K0BEEA (thin film 0.1% 25ppm 0603, AEC-Q200)')
add(S32,'U1304','OPA189','OPA388IDR','U_BIAS',{'1':'NC','2':'RB_BUF','3':'RB_BDIV','4':'AGND','5':'NC','6':'RB_BUF','7':'+3V3_ADC','8':'NC'},note='RB_BIAS = REF_ADC x 0.4 = 1.2 V, common-mode only; feedback taken at OUT (RB_BUF), R1306 isolates C_BIAS (SBOS777D fig 6-26 covers <= 1 nF)')
add(S32,'R1306','R','100','R_ISO',{'1':'RB_BUF','2':'RB_BIAS'},note='Vishay CRCW0603100RFKEA (1% 0.1W 0603, AEC-Q200); isolates C_BIAS 1 uF from U1304 output, PM about 69 deg (analysis/opa388_cload.py)')
add(S32,'C1325','C','1u','C_BIAS',{'1':'RB_BIAS','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(S32,'C1326','C','100n','C(U_BIAS)',{'1':'+3V3_ADC','2':'AGND'},note='Murata GCM155R71C104KA55D (X7R 16V 0402, AEC-Q200)')
add(S32,'U1305','TLV76733','TLV76733DGNR','U_LDOA',{'8':'+5V_A','5':'+5V_A','1':'+3V3_ADC','2':'+3V3_ADC','4':'AGND','6':'AGND','9':'AGND'},note='+3V3_ADC for both ADCs (AVDD, DVDD), 8 buffers and U_BIAS; EN = IN, SNS to OUT')
add(S32,'C1327','C','1u','C_LI',{'1':'+5V_A','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(S32,'C1328','C','1u','C_LO',{'1':'+3V3_ADC','2':'AGND'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(S32,'C1329','C','10u','C_LB',{'1':'+3V3_ADC','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')

S4='ldo_ch'; S5='power'
# sheet 4: per-channel +9V LDO (channel 1)
add(S4,'FB601','FerriteBead','600R@100MHz','FB_IN',{'1':'+12V_ISO','2':'LDO_IN'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603); optional, 0R if not needed')
add(S4,'C601','C','10u 25V','C_IN1',{'1':'LDO_IN','2':'GND_PWR'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)'); add(S4,'C602','C','100n','C_IN2',{'1':'LDO_IN','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S4,'U601','TLV76701','TLV76701DGNR','U8a',{'8':'LDO_IN','5':'LDO_IN','1':'LDO_OUT','2':'LDO_FB','4':'GND_PWR','6':'GND_PWR','9':'GND_PWR'},note='EN tied to IN (always on); pinout per SLVSE84D table 5-1; divider 40 uA, CFF x R1 = 24 us')
add(S4,'R601','R','243k 1%','R1',{'1':'LDO_OUT','2':'LDO_FB'},note='Vishay CRCW0603243KFKEA (1% 0.1W 0603, AEC-Q200)'); add(S4,'R602','R','20.0k 1%','R2',{'1':'LDO_FB','2':'GND_PWR'},note='Vishay CRCW060320K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S4,'C603','C','100p C0G','CFF',{'1':'LDO_OUT','2':'LDO_FB'},note='Murata GCM1885C1H101JA16D (C0G 50V 0603)')
add(S4,'C604','C','10u 16V','C_OUT1',{'1':'LDO_OUT','2':'GND_PWR'},note='Murata GCM31CR71C106KA64L (X7R 16V 1206, AEC-Q200)'); add(S4,'C605','C','100n','C_OUT2',{'1':'LDO_OUT','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S4,'FB602','FerriteBead','600R@100MHz','FB_OUT',{'1':'LDO_OUT','2':'+10V5_CH1'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S4,'C606','C','10u','C_LOC',{'1':'+10V5_CH1','2':'GND_PWR'},note='Murata GCM31CR71C106KA64L (X7R 16V 1206, AEC-Q200); next to LMH6321 V+'); add(S4,'C607','C','100n','C_LOC2',{'1':'+10V5_CH1','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
# sheet 5: power distribution (board-level parts + channel 1 filters)
add(S5,'FB701','FerriteBead','600R@100MHz','FB1 (+5V_A)',{'1':'+5V_A_LDO','2':'+5V_A'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S5,'C701','C','10u','C (+5V_A)',{'1':'+5V_A','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)'); add(S5,'C702','C','100n','C (+5V_A) 0.1',{'1':'+5V_A','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S5,'R701','R','10R 1%','R_F1 (5-3)',{'1':'+9V_A','2':'+9V_A_CH1'},note='Vishay CRCW060310R0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S5,'C703','C','22u','C_F1 (5-3)',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM32ER71C226KE19L (X7R 16V 1210, AEC-Q200)'); add(S5,'C704','C','100n','C_F2 (5-3)',{'1':'+9V_A_CH1','2':'AGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S5,'R702','R','10R 1%','R_F3',{'1':'+5V_A','2':'+5V_A_CH1'},note='Vishay CRCW060310R0FKEA (1% 0.1W 0603, AEC-Q200)'); add(S5,'C705','C','10u','C (R_F3)',{'1':'+5V_A_CH1','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')
add(S5,'R703','R','10R 1%','R_F2',{'1':'-3V3_A','2':'-3V3_A_CH1'},note='Vishay CRCW060310R0FKEA (1% 0.1W 0603, AEC-Q200)'); add(S5,'C706','C','10u','C (R_F2)',{'1':'-3V3_A_CH1','2':'AGND'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')
add(S5,'R704','R','62R 1% 1W 2512','R_P',{'1':'+12V_PRI','2':'P3V3_IN'},note='Vishay CRCW251262R0FKEG (1% 1W 2512, AEC-Q200); approx. 0.31W at 70mA; U15 TJ approx. 118 C at 15 V in, TA 85 C')
add(S5,'C707','C','10u 25V','C (U15) in',{'1':'P3V3_IN','2':'PGND'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)'); add(S5,'C708','C','100n','C (U15) in 0.1',{'1':'P3V3_IN','2':'PGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S5,'U701','TPS7A4901','TPS7A4901DGNR','U15',{'8':'P3V3_IN','5':'P3V3_IN','1':'+3V3_P','2':'P3V3_FB','6':'NC','4':'PGND','9':'PGND'},note='EN = IN; NR/SS open (CNR 0 nF allowed); VOUT = 1.185 x (1 + 17.8k/10.0k) = 3.29 V; pin 7 DNC left open')
add(S5,'R705','R','17.8k 1%','R1 (U15)',{'1':'+3V3_P','2':'P3V3_FB'},note='Vishay CRCW060317K8FKEA (1% 0.1W 0603, AEC-Q200)'); add(S5,'R706','R','10.0k 1%','R2 (U15)',{'1':'P3V3_FB','2':'PGND'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S5,'C709','C','10u 25V','C (U15) out',{'1':'+3V3_P','2':'PGND'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)'); add(S5,'C710','C','100n','C (U15) out 0.1',{'1':'+3V3_P','2':'PGND'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')


S51='pwr_in'; S52='iso'; S53='ldo_a'; S54='neg'; S55='p3v3'
# 5-1 +12V input protection
add(S51,'F801','Fuse','0451008.MRL 8A fast','F_IN',{'1':'+12V_IN','2':'Q1_D'},note='Littelfuse 0451008.MRL, 8A very fast-acting NANO2 2410; TRACO TEN 40E 12Vin recommended input fuse 8A fast acting; input up to ~3.7A at 9V/30W')
add(S51,'Q801','Q_PMOS_GDS','AOD4185','Q1',{'1':'Q1_G','2':'Q1_D','3':'+12V_PRI'},note='AOS AOD4185 (TO-252); drain = input side, source = load side (reverse protection)')
add(S51,'D801','D_Zener','MMSZ5242B 12V','D_Z',{'1':'+12V_PRI','2':'Q1_G'},note='onsemi SZMMSZ5242BT1G (SOD-123, AEC-Q101, 12V 5% 500mW); cathode at source, clamps VGS to about -12 V')
add(S51,'R801','R','47k','R_G',{'1':'Q1_G','2':'PGND'},note='Vishay CRCW060347K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S51,'C801','C','100n 25V','C_GS',{'1':'+12V_PRI','2':'Q1_G'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200); optional soft start')
add(S51,'D802','D_TVS','SMBJ15A','D_IN',{'1':'+12V_PRI','2':'PGND'},note='Littelfuse SMBJ15A (DO-214AA, 600W, VRWM 15V, VBR 16.7-18.5V, VC 24.4V at 24.6A); after Q1; limits continuous input to 15 V')
# 5-2 isolated module and filters
add(S52,'L901','L_CM','ACM90V-701-2PL','L_CM_IN',{'1':'+12V_PRI','2':'P12_CM','3':'PGND','4':'PGND_M'},note='TDK ACM90V-701-2PL-TL00 (700ohm at 100MHz, 5A, DCR 10mohm max, -40 to 125C, AEC-Q200); second source Laird CM7060R501R-10')
add(S52,'C901','C_Polarized','100u 25V Al','C_B',{'1':'P12_CM','2':'PGND_M'},note='Panasonic EEE-FK1E101P, 100uF 25V Al electrolytic (FK, 6.3x7.7 mm), damping')
add(S52,'L902','L','10u Isat>5.2A','L1',{'1':'P12_CM','2':'P12_MOD'},note='Wurth 74439346100 (WE-XHMI 6060, 10uH, Isat 7.6A, Irms 5A, DCR 26.5mohm max, AEC-Q200); second source Wurth 74439358100; Coilcraft XGL6060-103MEC not listed at DigiKey; Bourns SRN6045-100M (Isat 3A) is NOT acceptable')
add(S52,'C902','C','10u 50V','C1a',{'1':'P12_MOD','2':'PGND_M'},note='Murata GRM32ER71H106KA12L (X7R 50V 1210, commercial)'); add(S52,'C903','C','10u 50V','C1b',{'1':'P12_MOD','2':'PGND_M'},note='Murata GRM32ER71H106KA12L (X7R 50V 1210, commercial)')
add(S52,'C904','C','4.7u 50V','C2',{'1':'P12_MOD','2':'PGND_M'},note='Murata GRM31CR71H475KA12L (X7R 50V 1206, commercial)'); add(S52,'C905','C','100n','C2b',{'1':'P12_MOD','2':'PGND_M'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S52,'PS901','TEN40-1212','TEN 40-1212E','U12',{'1':'P12_MOD','2':'PGND_M','3':'NC','4':'ISO_P','5':'ISO_N','6':'NC'},note='TRACO TEN 40-1212E (9-18V in, 12V 3333mA, 91%, UVLO max 8.8V, surge 25V/1s, 1600VDC functional insulation); ON/OFF open = on, TRIM open')
add(S52,'C906','C','1n X1/Y2','C_Y',{'1':'PGND_M','2':'ISO_N'},dnp=True,note='Murata GA352QR7GF102KW01L, 1nF 10% X7R 250VAC X1/Y2 safety-certified SMD 2211; DNP by default (module I/O capacitance 1000-1500 pF), fit only if CM EMI needs it; keep pad clearance, no copper under it')
add(S52,'C907','C','10u 25V','C3a',{'1':'ISO_P','2':'ISO_N'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)'); add(S52,'C908','C','10u 25V','C3b',{'1':'ISO_P','2':'ISO_N'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)')
add(S52,'C909','C','100n','C3c',{'1':'ISO_P','2':'ISO_N'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S52,'L903','L','2.2u Isat>4A','L2',{'1':'ISO_P','2':'ISO_F'},note='Bourns SRP5030CA-2R2M (2.2uH, Isat 10A, Irms 9.7A, DCR 14.5mohm max, AEC-Q200); Coilcraft XGL5050-222MEC not listed at DigiKey')
add(S52,'C910','C','22u 25V','C4a',{'1':'ISO_F','2':'ISO_N'},note='Murata GRM32ER71E226KE15L (X7R 25V 1210, commercial)'); add(S52,'C911','C','22u 25V','C4b',{'1':'ISO_F','2':'ISO_N'},note='Murata GRM32ER71E226KE15L (X7R 25V 1210, commercial)')
add(S52,'L904','L_CM','ACM90V-701-2PL','L_CM_OUT',{'1':'ISO_F','2':'+12V_ISO','3':'ISO_N','4':'GND_PWR'},note='TDK ACM90V-701-2PL-TL00 (700ohm at 100MHz, 5A, DCR 10mohm max, -40 to 125C, AEC-Q200); second source Laird CM7060R501R-10')
add(S52,'C912','C_Polarized','100u 25V Al','C5',{'1':'+12V_ISO','2':'GND_PWR'},note='Panasonic EEE-FK1E101P, 100uF 25V Al electrolytic (FK, 6.3x7.7 mm), damping')
# 5-3 +9V_A / +5V_A low-noise LDOs
for i,(u,val,r1,out,cnr) in enumerate([('U9','+9V_A','65.3k 1%','+9V_A','10n C0G'),('U10','+5V_A','31.6k 1%','+5V_A_LDO','1n C0G')]):
    b=1001+i*20; n=f'{u}'
    add(S53,f'FB{b}','FerriteBead','600R@100MHz',f'FB_IN ({u})',{'1':'+12V_ISO','2':f'{n}_IN'})
    add(S53,f'C{b}','C','10u 25V',f'C_IN ({u})',{'1':f'{n}_IN','2':'AGND'}); add(S53,f'C{b+1}','C','100n',f'C_IN2 ({u})',{'1':f'{n}_IN','2':'AGND'})
    add(S53,f'U{b}','TPS7A4901','TPS7A4901DGNR',u,{'8':f'{n}_IN','5':f'{n}_IN','1':out,'2':f'{n}_FB','6':f'{n}_NR','4':'AGND','9':'AGND'},note='EN = IN')
    add(S53,f'C{b+2}','C',cnr,f'C_NR ({u})',{'1':f'{n}_NR','2':'AGND'},note=('tSS = 1.4 ms/nF x C_NR = 1.4 ms: +5V_A (DAC VDD) up before REF5040/VREF_BUF_A' if u=='U10' else 'tSS = 14 ms'))
    add(S53,f'R{b}','R',r1,f'R1 ({u})',{'1':out,'2':f'{n}_FB'},note=('Vishay CRCW060365K3FKEA' if u=='U9' else 'Vishay CRCW060331K6FKEA')+' (1% 0.1W 0603, AEC-Q200); Kelvin from C_OUT pad'); add(S53,f'R{b+1}','R','10.0k 1%',f'R2 ({u})',{'1':f'{n}_FB','2':'AGND'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
    add(S53,f'C{b+3}','C','10n C0G',f'C_FF ({u})',{'1':out,'2':f'{n}_FB'})
    add(S53,f'C{b+4}','C','10u',f'C_OUT ({u})',{'1':out,'2':'AGND'}); add(S53,f'C{b+5}','C','100n',f'C_OUT2 ({u})',{'1':out,'2':'AGND'})
add(S53,'NT1001','NetTie_2','NetTie','single-point GND tie',{'1':'GND_PWR','2':'AGND'},note='only AGND-GND_PWR link on the board (x1, not per channel); place at U9/U10 C_IN ground next to C5 return of U12')
# 5-4 negative supply
add(S54,'FB1101','FerriteBead','600R@100MHz >=1A low DCR','FB1',{'1':'+12V_ISO','2':'INV_IN'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603); input current approx. 0.1 A; keep VIN slew below 0.1 V/us (SLVSD44A 6.3)')
add(S54,'C1101','C','22u 25V X7R 1206','C_IN1a',{'1':'INV_IN','2':'GND_PWR'},note='Murata GRM32ER71E226KE15L (X7R 25V 1210, commercial)'); add(S54,'C1102','C','22u 25V X7R 1206','C_IN1b',{'1':'INV_IN','2':'GND_PWR'},note='Murata GRM32ER71E226KE15L (X7R 25V 1210, commercial)')
add(S54,'C1111','C','22u 25V X7R 1206','C_IN1c',{'1':'INV_IN','2':'GND_PWR'},note='Murata GRM32ER71E226KE15L (X7R 25V 1210, commercial)'); add(S54,'C1112','C','2.2u 25V X7R 0603','C_IN2',{'1':'INV_IN','2':'GND_PWR'},note='Murata GRM188R61E225KA12D (X5R 25V 0603, commercial); 0603 right at VIN/GND pins')
add(S54,'U1102','TPS63710','TPS63710DRRR','U13',{'12':'INV_IN','2':'INV_IN','3':'NC','1':'INV_VAUX','4':'INV_VREF','5':'INV_FB','6':'INV_CAP','7':'INV_OUT','8':'INV_SW','11':'INV_CP','10':'GND_PWR','9':'GND_PWR','13':'GND_PWR'},note='replaces NMA1205SC; EN = VIN, PG open; |VOUT| 5 V < 0.7 x 12 V; D approx. 42 %')
add(S54,'C1113','C','10u 25V X7R 0805','C_CP1',{'1':'INV_CP','2':'INV_SW'},note='Murata GRM21BR61E106KA73L (X5R 25V 0805, commercial)'); add(S54,'C1114','C','10u 25V X7R 0805','C_CP2',{'1':'INV_CP','2':'INV_SW'},note='Murata GRM21BR61E106KA73L (X5R 25V 0805, commercial)')
add(S54,'C1115','C','10u 25V X7R 0805','C_CP3',{'1':'INV_CP','2':'INV_SW'},note='Murata GRM21BR61E106KA73L (X5R 25V 0805, commercial); CCP: >= 4 uF effective at 12 V for 1 A (0.8 uF for 0.2 A), max 20 uF')
add(S54,'L1101','L','4.7u SRP5030CA-4R7M','L_INV',{'1':'INV_SW','2':'INV_OUT'},note='Bourns SRP5030CA-4R7M (4.7uH, Isat 8.2A, Irms 5.9A, DCR 36.3mohm max, AEC-Q200); above TPS63710 LSD current limit max 3 A; ripple approx. 0.36 A pp; second source TDK SPM5030VT-4R7M-D')
add(S54,'C1103','C','22u 10V X7R 0805','C_O1a',{'1':'INV_OUT','2':'GND_PWR'},note='Murata GRM21BR61A226ME44L (X5R 10V 0805, commercial)'); add(S54,'C1104','C','22u 10V X7R 0805','C_O1b',{'1':'INV_OUT','2':'GND_PWR'},note='Murata GRM21BR61A226ME44L (X5R 10V 0805, commercial)')
add(S54,'C1116','C','22u 10V X7R 0805','C_O1c',{'1':'INV_OUT','2':'GND_PWR'},note='Murata GRM21BR61A226ME44L (X5R 10V 0805, commercial); 3 x 22 uF for -5 V (table 8); total effective incl. C5/C_IN(U2b) below 100 uF')
add(S54,'R1105','R','130k 1%','R1 (U13)',{'1':'INV_VREF','2':'INV_FB'},note='Vishay CRCW0603130KFKEA (1% 0.1W 0603, AEC-Q200)'); add(S54,'R1106','R','24.0k 1%','R2 (U13)',{'1':'INV_FB','2':'GND_PWR'},note='Vishay CRCW060324K0FKEA (1% 0.1W 0603, AEC-Q200); VOUT = -0.778 x (1 + 130k/24.0k) = -4.99 V; R1 + R2 = 154k (100-500k)')
add(S54,'C1117','C','220n X7R','C_CAP',{'1':'INV_CAP','2':'GND_PWR'},note='Murata GCM188R71H224KA64D (X7R 50V 0603, AEC-Q200); ramp = 220n x 0.9 x 5 V / 100 uA = 9.9 ms; noise filter 7 Hz')
add(S54,'C1118','C','220n 10V X7R','C_AUX',{'1':'INV_VAUX','2':'GND_PWR'},note='Murata GCM188R71H224KA64D (X7R 50V 0603, AEC-Q200); short loop to VAUX and GND pin 10')
add(S54,'FB1102','FerriteBead','600R@100MHz','FB2',{'1':'INV_OUT','2':'NEG_IN'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S54,'C1105','C','10u','C5',{'1':'NEG_IN','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)'); add(S54,'C1106','C','100n','C6',{'1':'NEG_IN','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S54,'R1102','R','0R','R_EN',{'1':'NEG_IN','2':'NEG_EN'},note='Vishay CRCW06030000Z0EA (0 ohm jumper 0603)')
add(S54,'U1101','TPS7A3001','TPS7A3001MDGNTEP','U2',{'8':'NEG_IN','5':'NEG_EN','1':'-3V3','2':'NEG_FB','6':'NEG_NR','4':'GND_PWR','9':'GND_PWR'},note='-3V3 = 8 x LMH6321 V- only (about 112 mA typ, 156 mA max); PowerPAD open or GND per SBVS174 -> GND_PWR')
add(S54,'C1107','C','10n C0G','C_NR',{'1':'NEG_NR','2':'GND_PWR'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200)')
add(S54,'R1103','R','18.2k 1%','R1',{'1':'-3V3','2':'NEG_FB'},note='Vishay CRCW060318K2FKEA (1% 0.1W 0603, AEC-Q200); VREF tolerance dominates'); add(S54,'R1104','R','10.0k 1%','R2',{'1':'NEG_FB','2':'GND_PWR'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S54,'C1108','C','10n C0G','C_FF',{'1':'-3V3','2':'NEG_FB'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200)')
add(S54,'C1109','C','10u','C7',{'1':'-3V3','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)'); add(S54,'C1110','C','100n','C7b',{'1':'-3V3','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S54,'C1125','C','10u','C_IN (U2b)',{'1':'NEG_IN','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200); next to U2b IN')
add(S54,'U1121','TPS7A3001','TPS7A3001MDGNTEP','U2b',{'8':'NEG_IN','5':'NEG_EN','1':'-3V3_A','2':'NEGA_FB','6':'NEGA_NR','4':'GND_PWR','9':'GND_PWR'},note='-3V3_A = analog V- (OPA189 / INA188, about 35 mA typ, 45 mA max), separate from LMH6321 current; PowerPAD to GND_PWR')
add(S54,'C1121','C','10n C0G','C_NR (U2b)',{'1':'NEGA_NR','2':'GND_PWR'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200)')
add(S54,'R1123','R','18.2k 1%','R1 (U2b)',{'1':'-3V3_A','2':'NEGA_FB'},note='Vishay CRCW060318K2FKEA (1% 0.1W 0603, AEC-Q200); VREF tolerance dominates'); add(S54,'R1124','R','10.0k 1%','R2 (U2b)',{'1':'NEGA_FB','2':'GND_PWR'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S54,'C1122','C','10n C0G','C_FF (U2b)',{'1':'-3V3_A','2':'NEGA_FB'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200)')
add(S54,'C1123','C','10u','C_OUT (U2b)',{'1':'-3V3_A','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)'); add(S54,'C1124','C','100n','C_OUT2 (U2b)',{'1':'-3V3_A','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
# 5-5 secondary 3.3V (buck + LDO)
add(S55,'FB1201','FerriteBead','low DCR >=1A','FB_IN',{'1':'+12V_ISO','2':'BUCK_IN'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S55,'C1201','C','10u 25V 1206','C_IN1a',{'1':'BUCK_IN','2':'GND_PWR'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)'); add(S55,'C1202','C','10u 25V 1206','C_IN1b',{'1':'BUCK_IN','2':'GND_PWR'},note='Murata GCM32ER71E106KA57L (X7R 25V 1210, AEC-Q200)')
add(S55,'C1203','C','100n 25V','C_IN2',{'1':'BUCK_IN','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S55,'R1201','R','249k 1%','R_EN1',{'1':'BUCK_IN','2':'BUCK_EN'},note='Vishay CRCW0603249KFKEA (1% 0.1W 0603, AEC-Q200)'); add(S55,'R1205','R','39.0k 1%','R_EN2',{'1':'BUCK_EN','2':'GND_PWR'},note='Vishay CRCW060339K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S55,'U1201','TPS62933F','TPS62933FDRLR','U16',{'3':'BUCK_IN','2':'BUCK_EN','1':'BUCK_RT','6':'BUCK_BST','5':'BUCK_SW','8':'BUCK_FB','7':'BUCK_SS','4':'GND_PWR'},note='TI TPS62933FDRLR (SOT-583)')
add(S55,'R1202','R','0R (1.2MHz)','R_RT',{'1':'BUCK_RT','2':'GND_PWR'},note='Vishay CRCW06030000Z0EA (0 ohm jumper 0603)'); add(S55,'C1204','C','10n','C_SS',{'1':'BUCK_SS','2':'GND_PWR'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200)')
add(S55,'C1205','C','100n','C_BST',{'1':'BUCK_BST','2':'BUCK_SW'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S55,'L1201','L','3.3u Isat>=5.8A','L1',{'1':'BUCK_SW','2':'+4V0_SW'},note='Bourns SRP5030CA-3R3M (3.3uH, Isat 9.5A, Irms 8.1A, DCR 23.1mohm max, AEC-Q200); above TPS62933F HS limit 5.8A; second source TDK SPM5030VT-3R3M-D; Coilcraft XGL5050-332MEC not listed at DigiKey')
add(S55,'C1206','C','22u 10V 1206','C_O1a',{'1':'+4V0_SW','2':'GND_PWR'},note='Murata GCM31CR71A226KE02L (X7R 10V 1206, AEC-Q200)'); add(S55,'C1207','C','22u 10V 1206','C_O1b',{'1':'+4V0_SW','2':'GND_PWR'},note='Murata GCM31CR71A226KE02L (X7R 10V 1206, AEC-Q200)')
add(S55,'R1203','R','39.2k 1%','R_FBT',{'1':'+4V0_SW','2':'BUCK_FB'},note='Vishay CRCW060339K2FKEA (1% 0.1W 0603, AEC-Q200)'); add(S55,'R1204','R','10.0k 1%','R_FBB',{'1':'BUCK_FB','2':'GND_PWR'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S55,'FB1202','FerriteBead','600R@100MHz >=1A','FB_POST',{'1':'+4V0_SW','2':'LDOD_IN'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S55,'C1208','C','22u 10V','C_POST',{'1':'LDOD_IN','2':'GND_PWR'},note='Murata GCM31CR71A226KE02L (X7R 10V 1206, AEC-Q200)')
add(S55,'U1202','TPS7A8101','TPS7A8101DRBR','U11',{'8':'LDOD_IN','7':'LDOD_IN','5':'LDOD_IN','1':'+3V3_D','2':'+3V3_D','3':'LDOD_FB','6':'LDOD_NR','4':'GND_PWR','9':'GND_PWR'},note='EN = IN; VOUT = 0.8 x (1 + 30.9k/10.0k) = 3.27 V')
add(S55,'R1206','R','30.9k 1%','R_LF1',{'1':'+3V3_D','2':'LDOD_FB'},note='Vishay CRCW060330K9FKEA (1% 0.1W 0603, AEC-Q200)'); add(S55,'R1207','R','10.0k 1%','R_LF2',{'1':'LDOD_FB','2':'GND_PWR'},note='Vishay CRCW060310K0FKEA (1% 0.1W 0603, AEC-Q200)')
add(S55,'C1214','C','10n','C_NR (U11)',{'1':'LDOD_NR','2':'GND_PWR'},note='Murata GCM1885C1H103JA16D (C0G 50V 0603, AEC-Q200); tSTR = 170000 x CNR = 1.7 ms')
add(S55,'C1209','C','10u 16V X7R 1206','C (U11 out)',{'1':'+3V3_D','2':'GND_PWR'},note='Murata GCM31CR71C106KA64L (X7R 16V 1206, AEC-Q200); effective >= 4.7uF at 3.3V'); add(S55,'C1210','C','100n','C (U11 out) 0.1',{'1':'+3V3_D','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S55,'FB1203','FerriteBead','600R@100MHz','FB_D',{'1':'+3V3_D','2':'+3V3_DA'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)'); add(S55,'C1211','C','10u','C (+3.3V_DA)',{'1':'+3V3_DA','2':'GND_PWR'},note='Murata GCM21BR71A106KE22L (X7R 10V 0805, AEC-Q200)')
add(S55,'FB1204','FerriteBead','600R@100MHz','FB_A',{'1':'+3V3_D','2':'VDDA'},note='Murata BLM18KG601SN1D (600 ohm at 100MHz, 1.3A, 0.15 ohm, 0603)')
add(S55,'C1212','C','1u','C (VDDA)',{'1':'VDDA','2':'GND_PWR'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200)'); add(S55,'C1213','C','100n','C (VDDA) 0.1',{'1':'VDDA','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200)')
add(S55,'C1215','C','1u X7R','C_VIN (U_VREF)',{'1':'+3V3_D','2':'GND_PWR'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200); at U1203 IN pin: SBVS032K 8.3 bypass > 0.47 uF, 8.4 low-ESR ceramic')
add(S55,'C1216','C','100n X7R','C_VREFP',{'1':'VREF_MCU','2':'GND_PWR'},note='Murata GCM188R71H104KA57D (X7R 50V 0603, AEC-Q200); at STM32H7 VREF+ pin')
add(S55,'C1217','C','1u X7R','C_VREFP2',{'1':'VREF_MCU','2':'GND_PWR'},note='Murata GCM188R71E105KA64D (X7R 25V 0603, AEC-Q200); at STM32H7 VREF+ pin (ST 1 uF + 100 nF); REF30 app circuits use 1-10 uF on OUT (SBVS032K fig. 7-4, 8-2)')
add(S55,'U1203','REF3030','REF3030AIDBZR','U_VREF',{'1':'+3V3_D','2':'VREF_MCU','3':'GND_PWR'},note='3.0 V reference for STM32H7 VREF+; dropout max 50 mV, runs from +3V3_D')

SHEETS=[(REF,'1-1 Reference and buffer','REF5040 -> OPA189 unity buffer -> VREF_BUF_A (DAC VREF x4, V_LIM dividers x4)'),
        (S1,'1 DAC and precision loop','V_P = V_DAC x (1 + Rf/Rg) = 1.25 x V_DAC; Rf top = V_SENSE (4-wire); HF feedback Cc (DRV) + C_HF in series with R_HF 1k (node P), PM about 60 deg'),
        (S2,'2 Precision current limit','I_LIM = (2 x V_LIM - V_ADJ) / (R_CS x 20) = 251 mA at V_ADJ 0 V (firmware sets V_ADJ_CH1); I_MON = 10 V/A; PI integrator R3 10k, R_I 2.2k + C_I 10n; anti-windup clamp D_CP + R_CP1/R_CP2 holds ILIM at approx. 4.4-6.8 V'),
        (S3,'3 Output buffer and protection','LMH6321 current buffer (V+ 10.5 V, R_CL 286 mA, EF wired-OR, R_IN 2.2k || C_FF 2.2n, R_VIN 100R at VIN pin), R_CS 0.5 ohm, protection D401/R404/D402/F401; GND_PWR-AGND tie is NT1001 on sheet 5-3 (one per board)'),
        (S31,'3-1 4-wire sense input','J501 F+ S+ S- F-, INA188 G=1 -> V_SENSE; readback /2 network RN_RB (R507-R510, RB_BIAS 1.2 V) + C_RB -> OPA2333 buffer U502 -> 100R/10nF -> ADC_P/ADC_N_CH1; V_P_MON = V_P / 2.5'),
        (S32,'3-2 Readback ADC (2 x MCP3564R)','U_ADCA = channels 1-4, U_ADCB = channels 5-8, one differential pair per channel: V_LOAD = 2 x VIN; REF5030 3.0 V shared, RB_BIAS 1.2 V, +3V3_ADC LDO; CS and IRQ per ADC to MCU GPIO'),
        (S4,'4 Channel +10.5V LDO','TLV76701: VOUT = 0.8 x (1 + 243k/20.0k) = 10.5 V -> FB_OUT -> +10V5_CH1 (LMH6321 V+, R_CL); one per channel'),
        (S5,'5 Power distribution','+5V_A star (FB1), channel RC filters R_F1/R_F2/R_F3, primary +3V3_P (R_P + U15), C_Y; U9/U10/U12/U13/U2/U11/U16 on sheets 5-1 to 5-5'),
        (S51,'5-1 +12V input protection','F_IN 8A fast, Q1 P-MOSFET reverse-polarity protection (VGS clamp D_Z, R_G), D_IN TVS after Q1 -> +12V_PRI'),
        (S52,'5-2 Isolated module and filters','L_CM_IN -> C_B -> L1 -> C1/C2 -> U12 TEN 40-1212E -> C3 -> L2 -> C4 -> L_CM_OUT -> C5 -> +12V_ISO; C_Y option'),
        (S53,'5-3 +9V_A and +5V_A low-noise LDOs','TPS7A4901 (SBVS121E): VOUT = 1.185 x (1 + R1/R2); U9 65.3k -> 8.92 V, U10 31.6k -> 4.93 V, +-2.5 %; tSS = 1.4 ms/nF x C_NR: U9 10 nF 14 ms, U10 1 nF 1.4 ms (DAC VDD before VREF); NT1001 = board single-point AGND-GND_PWR tie'),
        (S54,'5-4 Negative supply','U13 TPS63710 -5V (inverting buck) -> FB2 -> U2 -3V3 (LMH6321 x8), U2b -3V3_A (analog); -1.184 x (1 + 18.2k/10.0k) = -3.34 V'),
        (S55,'5-5 Secondary 3.3V (buck + LDO)','U16 TPS62933F FCCM: VOUT = 0.8 x (1 + 39.2k/10.0k) = 3.94 V -> FB_POST -> U11 TPS7A8101 (30.9k/10.0k) -> +3V3_D; FB_D -> +3V3_DA, FB_A -> VDDA')]
# net classification
from collections import defaultdict
net_sheets=defaultdict(set)
for sh,ref,sym,val,dn,pins,dnp,note in C:
    for n in pins.values():
        if n!='NC': net_sheets[n].add(sh)
EXTERNAL={'DAC_CS_LIM','V_ADJ_CH1','I2C_SDA','I2C_SCL','TEMP_ALERT_N','DAC_CS_CH1','SPI_SCLK','SPI_SDI','SPI_SDO','ADC_CSA','ADC_CSB','ADC_IRQA','ADC_IRQB','I_MON_CH1','V_P_MON_CH1','VREF_MCU','BUF_EF_N'}|{f'ADC_{p}_CH{c}' for p in 'PN' for c in range(2,9)}|{f'V_ADJ_CH{c}' for c in range(2,9)}
def kind(n):
    if n in POWER: return 'power'
    if len(net_sheets[n])>1 or n in EXTERNAL: return 'global'
    return 'local'

ROOT_UUID=U(); SHEET_UUID={s[0]:U() for s in SHEETS}
def fmt(v): return f'{v:.2f}'.rstrip('0').rstrip('.')
def place_sheet(sh):
    comps=[c for c in C if c[0]==sh]
    items=[]; used=set()
    x0,y0=30.48,40.64; x,y=x0,y0; rowh=0; maxw=(550 if sh in (S32,S54) else 380)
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
            rx=cx+2.54; top=cy-max(ys)-(15.24 if any(v_[2]==270 and pins.get(n_) in POWER for n_,v_ in P.items()) else 3.81 if any(v_[2]==270 for v_ in P.values()) else 1.27)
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
    if sh==S31:
        txt.append(f'(text "J501 (J1) cabling to the load:\\n- Use twisted pairs, not straight parallel wires. Twist F+ with F- and S+ with S- (2 pairs). Do not pair F+ with S+.\\n- Twisting cuts loop area: less magnetic noise pickup and lower force-loop inductance (approx. 0.4-0.5 uH/m vs 1.3 uH/m for wires 1 cm apart), better loop phase margin. Re-tune Cc (sheet 1, 1-10 nF) when the cable changes.\\n- One 2-pair cable per channel, 20-40 twists/m, different twist pitch per pair if possible. Never mix force and sense in one pair.\\n- F- return: each channel keeps its own F- wire twisted with its F+. Do not merge F- into one common wire along the cable.\\n- DUT with one common GND: run all 8 F- wires to the DUT GND terminal and join them there (ring lug or terminal block, merge only within 5 cm of the terminal). Land the 8 S- wires on a separate lug on the same GND bolt (Kelvin).\\n- Board end: one J1 F- pin per wire (never crimp several wires into one pin); tie all F- pins to the GND_PWR plane with several vias right at the connector; return path under/next to the F+ trace. No AGND link here (AGND-GND_PWR tie is NT1001 on sheet 5-3 only).\\n- An open F- wire is not detected by firmware (current returns via other channels F-): check F- continuity in cable inspection.\\n- Noisy environment: shielded twisted pair, shield grounded at the board end only.\\n- Kelvin: land S+/S- at the load terminals separately from the force wires." (at 20.32 236.22 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))')
    content=(header()+f'(uuid {SHEET_UUID[sh]})\n(paper "{"A2" if sh in (S32,S54) else "A3"}")\n(title_block (title "{PROJ} - sheet {title}") (company "") (rev "0.1"))\n'
             +libsyms(used)+'\n'+'\n'.join(txt+items)+'\n)\n')
    open(f'{OUT}/{sh}.kicad_sch','w',encoding='utf-8').write(content)
# root
blocks=[]
for i,(sh,title,desc) in enumerate(SHEETS):
    x=25.4+(i%4)*66.04; y=45.72+(i//4)*40.64
    blocks.append(f'(sheet (at {fmt(x)} {fmt(y)}) (size 55.88 25.4) (fields_autoplaced) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {SHEET_UUID[sh]})\n'
      f'  (property "Sheetname" "{title}" (at {fmt(x)} {fmt(y-0.71)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
      f'  (property "Sheetfile" "{sh}.kicad_sch" (at {fmt(x)} {fmt(y+26.0)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
      f'  (instances (project "{PROJ}" (path "/{ROOT_UUID}" (page "{i+2}")))))')
root=(header()+f'(uuid {ROOT_UUID})\n(paper "A4")\n(title_block (title "{PROJ} - channel 1 and board power") (rev "0.1") (comment 1 "Inter-sheet nets: global labels and power symbols"))\n(lib_symbols)\n'
      +f'(text "BMS_AOUT channel 1 precision output (HTML sheets 1-1, 1, 2, 3, 3-1, 3-2, 4, 5, 5-1 to 5-5)\\nPower input +12V_IN comes from the board input connector (not in this project)\\nMCU nets: DAC_CS_CH1, ADC_CSA, ADC_CSB, ADC_IRQA, ADC_IRQB, SPI_SCLK, SPI_SDI, SPI_SDO, I_MON_CH1, V_P_MON_CH1, BUF_EF_N, I2C_SDA, I2C_SCL, TEMP_ALERT_N\\nV_ADJ_CH1..8 from board current-limit DAC U303 (sheet 2), CS = DAC_CS_LIM\\nADC_P/ADC_N_CH2..CH8 come from channels 2-8 (same sense sheet with buffer)" (at 30.48 30.48 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid {U()}))\n'
      +'\n'.join(blocks)+f'\n(sheet_instances (path "/" (page "1")))\n)\n')
open(f'{OUT}/{PROJ}.kicad_sch','w',encoding='utf-8').write(root)
# project-local symbol library + table + project file
lib='(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n'+'\n'.join(SYMS[n].replace('(symbol "BMS:','(symbol "',1) for n in sorted(SYMS))+'\n)\n'
open(f'{OUT}/BMS.kicad_sym','w',encoding='utf-8').write(lib)
open(f'{OUT}/sym-lib-table','w').write('(sym_lib_table\n  (lib (name "BMS")(type "KiCad")(uri "${KIPRJMOD}/BMS.kicad_sym")(options "")(descr "BMS_AOUT project symbols"))\n)\n')
json.dump({"meta":{"filename":f"{PROJ}.kicad_pro","version":1},"schematic":{"drawing":{"default_line_thickness":6.0}},"sheets":[[ROOT_UUID,""]]+[[SHEET_UUID[s[0]],s[1]] for s in SHEETS]},open(f'{OUT}/{PROJ}.kicad_pro','w'),indent=2,ensure_ascii=False)
json.dump({'comps':[[c[0],c[1],c[2],c[3],c[4],c[5],c[6]] for c in C],'kinds':{n:kind(n) for n in net_sheets}},open(f'{OUT}/../expected.json','w'),ensure_ascii=False)
print('components',len(C),'nets',len(net_sheets))
