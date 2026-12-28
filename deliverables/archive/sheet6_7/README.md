# 보관: 시트 6·7 (1차측 MCU 선택 회로)

최종 회로도·BOM·전원부 문서에서 뺀 회로입니다. 1차측에 MCU를 따로 둘 때만 씁니다.

- 시트 6: +5V 3A 입력 보호. U1 LM74502DDFR + Q1·Q2 AOD4184A 역직렬, 과전압 차단 6.04 V, UVLO 4.32 V, 돌입 약 0.34 A, 과전류는 F1 5 A.
- 시트 7: 1차측 MCU용 3.3 V(TLV76733)와 STM32H743VIT6 디커플링.
- 도면: `sheet6_7.html` (시트 6 개요, 시트 6 세부 LM74502, 시트 7).
- 세부 계산은 데이터시트 LM74502 SNOSDE5A 기준이며 패키지 페이지 변경 이력에도 남아 있습니다.

## 부품 목록 (보드당)

| 시트 | 기호 | 부품 | 값·사양 | 수량 | 비고 |
|---|---|---|---|---|---|
| 6 | F1 | Littelfuse 0454005.MR | 5A 슬로우 블로, 2410 | 1 |  |
| 6 | D1 | Littelfuse SMBJ6.0A (DO-214AA) | TVS 단방향 600W, VRWM 6.0V, VBR 6.67–7.37V, VC 10.3V(58.3A) | 1 | F1 뒤 +5V–PGND. IR 최대 800µA @6.0V(데이터시트), 5.25V에서는 그보다 작고 대기 전류일 뿐. VC 10.3V < U1 VS 정격 65V·Q1/Q2 40V. AEC-Q101이 필요하면 SMC SMBJ6.0A "-A"(같은 값) |
| 6 | L_CM | TDK ACM90V-701-2PL-TL00 (700Ω@100MHz, 5A, DCR 10mΩ max, 80V, −40–125°C, AEC-Q200, 9×7×4.5mm) | 또는 0Ω 점퍼 ×2 | 1 | 초기에는 점퍼. 3A 부하(F1 5A). 2순위: Laird CM7060R501R-10 |
| 6 | C0 | Panasonic EEE-FK1C101P | 100µF 16V 알루미늄 전해 (FK) | 1 | 링잉 감쇠 |
| 6 | C1 | MLCC X7R | 1µF 25V | 1 |  |
| 6 | C1b | MLCC X7R | 0.1µF | 1 | U1 VS(5)–GND 가까이 (데이터시트: 100nF, 최소 22nF) |
| 6 | U1 | TI LM74502DDFR | 역극성·과전압 보호 컨트롤러(외부 N-MOSFET 2개 구동), VS 4–60V(절대 ±65V), 차지 펌프 게이트 약 12V, IQ 45µA, SOT-23-8 (DDF) | 1 | 핀: 1 EN/UVLO, 2 GND, 3 N.C(개방), 4 VCAP, 5 VS, 6 GATE, 7 OV, 8 SRC. 전류 제한 기능 없음 → 과전류는 F1(5A)이 맡음. LM74502H는 돌입 전류 제한 회로를 쓸 수 없어(데이터시트 8.3.3.1) 같은 핀 배치의 일반형 선택. 기존 TPS259472A(VQFN-HR)를 리드 패키지로 교체 |
| 6 | Q1, Q2 | AOS AOD4184A | N-MOSFET 40V 50A, RDS(on) < 7mΩ @10V, VGS ±20V, TO-252 (DPAK) | 2 | 역직렬(back-to-back): Q1 드레인 = 입력, Q2 드레인 = 출력, 두 소스 = SRC(8), 두 게이트 = GATE(6). 게이트 구동 최대 13.9V < 15V 조건 충족. 3A에서 두 개 합쳐 약 42mV·0.13W |
| 6 | C_VCAP | Murata GCM188R71E224KA55D (X7R 0603 25V, AEC-Q200) | 0.22µF | 1 | VCAP(4)–VS(5). 10 × Ciss(Q1+Q2 약 3.6nF) = 36nF 이상, 데이터시트 예제 0.22µF. 게이트 구동 시작 지연 75µs + 0.22µF × 6.5V / 300µA ≈ 4.8ms |
| 6 | R_OV1 | Vishay CRCW0603100KFKEA (후막 0603 1%, AEC-Q200) | 100kΩ 1% 0.1W | 1 | 입력(VS 노드)–OV(7). 과전압 차단 1.25V × (100k+26.1k)/26.1k = 6.04V (임계 1.165–1.333V → 5.63–6.44V), 복귀 1.143V → 5.52V |
| 6 | R_OV2 | Vishay CRCW060326K1FKEA (후막 0603 1%, AEC-Q200) | 26.1kΩ 1% 0.1W | 1 | OV–GND |
| 6 | R_EN1 | Vishay CRCW060310K0FKEA (후막 0603 1%, AEC-Q200) | 10.0kΩ 1% | 1 | 입력–EN/UVLO(1). 켜짐 1.24V × (10k+4.02k)/4.02k = 4.32V (최대 4.60V), 꺼짐 1.14V → 3.98V. EN 내부 싱크 전류(최대 5µA) 영향을 약 0.05V로 줄이려고 낮은 저항 사용 |
| 6 | R_EN2 | Vishay CRCW06034K02FKEA (후막 0603 1%, AEC-Q200) | 4.02kΩ 1% 0.1W | 1 | EN/UVLO–GND |
| 6 | R_G | Vishay CRCW06031K00FKEA (후막 0603, AEC-Q200) | 1kΩ 1% ±100ppm 0.1W 75V | 1 | GATE–C_dVdt 사이 분리 저항(데이터시트 그림 8-2). 값은 데이터시트에 없어 1kΩ로 정함 |
| 6 | C_dVdt | Murata GCM188R71H473KA55D (X7R 0603 50V, AEC-Q200) | 47nF | 1 | R_G 거쳐 GND. 돌입 전류 = 60µA × 264µF / 47nF ≈ 0.34A (데이터시트 식 2), 0→5V 약 3.9ms |
| 6 | C2 | MLCC X7R | 0.1µF | 1 |  |
| 6 | L1 | Bourns SRP5030CA-2R2M (2.2µH ±20%, Isat 10A, Irms 9.7A, DCR 14.5mΩ max, AEC-Q200) | 2.2µH, Isat 5A 이상, DCR 15mΩ 이하 | 1 | 3A에서 강하 44mV·손실 0.13W. 입력 4.75V일 때 출력 약 4.62V. 기존 Coilcraft XGL5050-222MEC는 DigiKey 미등록이라 교체 |
| 6 | C3 | MLCC X7R | 22µF 10V | 2 |  |
| 6 | C4 | Panasonic EEE-FK1A221P | 220µF 10V 알루미늄 전해 (FK) | 1 |  |
| 7 | FB1 | 페라이트 비드 | 600Ω@100MHz, 1A 이상 | 1 | 선택 |
| 7 | C1 | MLCC X7R | 10µF 16V | 1 |  |
| 7 | C2 | MLCC X7R | 0.1µF | 1 |  |
| 7 | U1 | TI TLV76733DGNR | 3.3V 고정 1A | 1 | EN = IN |
| 7 | C3 | MLCC X7R | 10µF 10V | 1 |  |
| 7 | C4 | MLCC X7R | 0.1µF | 1 |  |
| 7 | FB2 | 페라이트 비드 | 600Ω@100MHz, 200mA 이상 | 1 | +3V3A 분리 |
| 7 | C_VDD | Murata GCM188R71H104KA57D (X7R 0603 50V, AEC-Q200) | 100nF (VDD 핀마다) | 5 | LQFP100 VDD 핀 11·27·50·75·100 |
| 7 | C_BULK | MLCC X7R | 4.7µF | 1 |  |
| 7 | C_VDDA/VREF | MLCC X7R | 1µF | 2 | VDDA, VREF+ |
| 7 | C_VDDA/VREF 0.1 | MLCC X7R | 100nF | 2 | VDDA, VREF+ |
| 7 | C_VBAT | MLCC X7R | 100nF | 1 |  |
| 7 | C_USB | MLCC X7R | 1µF | 0 | VDD33USB: STM32H743VIT6(LQFP100)에는 핀이 없어 미실장(VDD와 내부 연결) |
| 7 | C_USB 0.1 | MLCC X7R | 100nF | 0 | VDD33USB: LQFP100에는 핀이 없어 미실장 |
| 7 | C_VCAP | Murata GRM21BR71C225KA12L (X7R 0805 16V, 상용 등급) | 2.2µF | 2 | VCAP 핀 48·73에 하나씩 (데이터시트 CEXT 2.2µF) |
| 7 | C_NRST | MLCC X7R | 100nF | 1 |  |
| 7 | R_BOOT0 | 저항 | 10kΩ | 1 | 풀다운 |
| 7 | U2 | ST STM32H743VIT6 (선택) | 1차측에 MCU를 따로 둘 때만, 시트 5 MCU와 같은 품번 | 1 | VDD33USB는 LQFP100에서 VDD와 내부 연결 |
