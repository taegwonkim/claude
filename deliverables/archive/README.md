# archive — 사용하지 않는 비교·검토 자료

최종 설계의 리드백 ADC는 **MCP3564R ×2**(시트 3-2)입니다. 이 폴더의 자료는 그 결정에 이르기까지 검토한 다른 안이며, 앞으로 쓰거나 갱신하지 않습니다. 회로·BOM이 지금 설계와 다를 수 있으니 제작에는 쓰지 마세요.

| 폴더 | 내용 | 마지막 상태 |
|---|---|---|
| `mcp3465rt/` | MCP3465RT ×8 채널별 16비트 ADC 검토 | 채택 안 함. 16비트(1 LSB 183 µV)라 운전 중 DAC 자체 보정이 안 되고 MCP3564R ×2보다 비쌈 |
| `ads1158/` | ADS1258 자리에 ADS1158을 넣는 대체안 (KiCad 스냅숏 포함) | 사용 안 함. ADS1258 시절 설계(BUF634A 등) 기준이고, ADS1158(VQFN-48)은 MCP3564R 자리에 들어가지 않음 |
| `readback_extmux/` | 단일 ADC + 외부 아날로그 MUX 리드백 검토 | 채택 안 함. ADS1258 시절 검토 |
| `sheet6_7/` | 1차측 MCU용 시트 6(+5V 3A 입력 보호, LM74502 + AOD4184A ×2)과 시트 7(TLV76733 + STM32H7 디커플링) 도면·부품 목록 | 최종본에서 뺌(2026-12). 1차측에 MCU를 따로 둘 때만 다시 씀 |

지금 설계는 다음을 보세요.

- 회로: `kicad/`(KiCad 프로젝트·PDF·README), `unified/`(채널 1 통합 회로도)
- 리드백: `readback/`, 채택 근거는 `mcp3564r/`
- 부품: `정밀출력보드_BOM.xlsx`, 전체 요약은 `package/precision-board-package.html`

이 폴더로 옮긴 뒤(2026-12) 안의 페이지·스크립트·KiCad 파일은 수정하지 않았습니다. 이전 위치는 `deliverables/ads1158/`, `deliverables/mcp3465rt/`, `deliverables/readback_extmux/`이며 git 이력에 남아 있습니다.
