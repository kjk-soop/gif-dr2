# gif-dr2

## 팩킹 결과물 읽는 법

### 색상 방식
| 방식 | 용량 | 화질 | 설명 |
|---|---|---|---|
| **ic** (indexed color) | ⬇️ 작음 | ⬇️ 낮음 | 팔레트 색상으로 줄인 방식. 같은 크기에서 tc의 약 1/3 용량 |
| **tc** (true color) | ⬆️ 큼 | ⬆️ 높음 | 양자화 전 원본 색상을 그대로 쓰는 방식 |

### 파일 종류
| 파일 | 용도 |
|---|---|
| `128_ic.webp` | 이모지용 |
| `240_ic.png` | 디스코드 스티커용 (APNG) |
| `320_ic.webp` | 원본 사이즈 ic |
| `320_tc.webp` | 원본 사이즈 tc |

### 파일명
```
{이름}_{프레임 범위}_{프레임 수}_{재생속도}_{이미지 크기}_{색상 방식}.webp
예) apologize_007-097_54_0.087_320_ic.webp
```
| 항목 | 예 | 뜻 |
|---|---|---|
| 이름 | `apologize` | 포즈 이름 |
| 프레임 범위 | `007-097` | 원본 클립에서 잘라 쓴 프레임 번호 구간 |
| 프레임 수 | `54` | 파일에 실제로 들어간 프레임 수 (ic와 tc는 서로 다를 수 있음) |
| 재생속도 | `0.087` | 프레임 하나가 보이는 시간(초). 0.087 = 87ms |
| 이미지 크기 | `320` | px |
| 색상 방식 | `ic` / `tc` | 위 표 참고 |

폴더의 `_config.json`은 그 포즈를 팩킹할 때 확정된 설정값입니다.

## 320 미리보기 (ic / tc)

클릭하면 해당 팩킹 폴더로 이동합니다.

## discord/dr2

| pose | ic | tc |
|---|---|---|
| [base_make](discord/dr2/pack/base_make) | <a href="discord/dr2/pack/base_make"><img src="discord/dr2/pack/base_make/base_make_007-241_235_0.021_320_ic.webp" width="160" alt="base_make base_make_007-241_235_0.021_320_ic.webp"></a> | <a href="discord/dr2/pack/base_make"><img src="discord/dr2/pack/base_make/base_make_007-241_235_0.052_320_tc.webp" width="160" alt="base_make base_make_007-241_235_0.052_320_tc.webp"></a> |
| [bat_threat](discord/dr2/pack/bat_threat) | <a href="discord/dr2/pack/bat_threat"><img src="discord/dr2/pack/bat_threat/bat_threat_078-114_37_0.052_320_ic.webp" width="160" alt="bat_threat bat_threat_078-114_37_0.052_320_ic.webp"></a> | <a href="discord/dr2/pack/bat_threat"><img src="discord/dr2/pack/bat_threat/bat_threat_078-114_37_0.052_320_tc.webp" width="160" alt="bat_threat bat_threat_078-114_37_0.052_320_tc.webp"></a> |
| [boxing](discord/dr2/pack/boxing) | <a href="discord/dr2/pack/boxing"><img src="discord/dr2/pack/boxing/boxing_039-071_33_0.052_320_ic.webp" width="160" alt="boxing boxing_039-071_33_0.052_320_ic.webp"></a> | <a href="discord/dr2/pack/boxing"><img src="discord/dr2/pack/boxing/boxing_039-071_33_0.052_320_tc.webp" width="160" alt="boxing boxing_039-071_33_0.052_320_tc.webp"></a> |
| [gift_1_pull](discord/dr2/pack/gift_1_pull) | <a href="discord/dr2/pack/gift_1_pull"><img src="discord/dr2/pack/gift_1_pull/gift_1_pull_001-097_97_0.052_320_ic.webp" width="160" alt="gift_1_pull gift_1_pull_001-097_97_0.052_320_ic.webp"></a> | <a href="discord/dr2/pack/gift_1_pull"><img src="discord/dr2/pack/gift_1_pull/gift_1_pull_001-097_97_0.052_320_tc.webp" width="160" alt="gift_1_pull gift_1_pull_001-097_97_0.052_320_tc.webp"></a> |
| [gift_2_jackbox](discord/dr2/pack/gift_2_jackbox) | <a href="discord/dr2/pack/gift_2_jackbox"><img src="discord/dr2/pack/gift_2_jackbox/gift_2_jackbox_001-097_97_0.052_320_ic.webp" width="160" alt="gift_2_jackbox gift_2_jackbox_001-097_97_0.052_320_ic.webp"></a> | <a href="discord/dr2/pack/gift_2_jackbox"><img src="discord/dr2/pack/gift_2_jackbox/gift_2_jackbox_001-097_97_0.052_320_tc.webp" width="160" alt="gift_2_jackbox gift_2_jackbox_001-097_97_0.052_320_tc.webp"></a> |
| [gift_mf](discord/dr2/pack/gift_mf) | <a href="discord/dr2/pack/gift_mf"><img src="discord/dr2/pack/gift_mf/gift_mf_clip_193_0.041_320_ic.webp" width="160" alt="gift_mf gift_mf_clip_193_0.041_320_ic.webp"></a> | <a href="discord/dr2/pack/gift_mf"><img src="discord/dr2/pack/gift_mf/gift_mf_clip_193_0.041_320_tc.webp" width="160" alt="gift_mf gift_mf_clip_193_0.041_320_tc.webp"></a> |
| [girl_4dir](discord/dr2/pack/girl_4dir) | - | - |
| [pig_chips](discord/dr2/pack/pig_chips) | <a href="discord/dr2/pack/pig_chips"><img src="discord/dr2/pack/pig_chips/pig_chips_006-161_156_0.032_320_ic.webp" width="160" alt="pig_chips pig_chips_006-161_156_0.032_320_ic.webp"></a> | <a href="discord/dr2/pack/pig_chips"><img src="discord/dr2/pack/pig_chips/pig_chips_006-161_156_0.052_320_tc.webp" width="160" alt="pig_chips pig_chips_006-161_156_0.052_320_tc.webp"></a> |
| [sleepwear_goodnight](discord/dr2/pack/sleepwear_goodnight) | <a href="discord/dr2/pack/sleepwear_goodnight"><img src="discord/dr2/pack/sleepwear_goodnight/sleepwear_goodnight_043-193_151_0.033_320_ic.webp" width="160" alt="sleepwear_goodnight sleepwear_goodnight_043-193_151_0.033_320_ic.webp"></a> | <a href="discord/dr2/pack/sleepwear_goodnight"><img src="discord/dr2/pack/sleepwear_goodnight/sleepwear_goodnight_043-193_151_0.052_320_tc.webp" width="160" alt="sleepwear_goodnight sleepwear_goodnight_043-193_151_0.052_320_tc.webp"></a> |
| [tantrum](discord/dr2/pack/tantrum) | <a href="discord/dr2/pack/tantrum"><img src="discord/dr2/pack/tantrum/tantrum_051-173_123_0.041_320_ic.webp" width="160" alt="tantrum tantrum_051-173_123_0.041_320_ic.webp"></a> | <a href="discord/dr2/pack/tantrum"><img src="discord/dr2/pack/tantrum/tantrum_051-173_123_0.052_320_tc.webp" width="160" alt="tantrum tantrum_051-173_123_0.052_320_tc.webp"></a> |
| [toilet_flush](discord/dr2/pack/toilet_flush) | <a href="discord/dr2/pack/toilet_flush"><img src="discord/dr2/pack/toilet_flush/toilet_flush_004-121_118_0.042_320_ic.webp" width="160" alt="toilet_flush toilet_flush_004-121_118_0.042_320_ic.webp"></a> | <a href="discord/dr2/pack/toilet_flush"><img src="discord/dr2/pack/toilet_flush/toilet_flush_004-121_118_0.052_320_tc.webp" width="160" alt="toilet_flush toilet_flush_004-121_118_0.052_320_tc.webp"></a> |
| [toilet_plunger](discord/dr2/pack/toilet_plunger) | <a href="discord/dr2/pack/toilet_plunger"><img src="discord/dr2/pack/toilet_plunger/toilet_plunger_044-121_78_0.052_320_ic.webp" width="160" alt="toilet_plunger toilet_plunger_044-121_78_0.052_320_ic.webp"></a> | <a href="discord/dr2/pack/toilet_plunger"><img src="discord/dr2/pack/toilet_plunger/toilet_plunger_044-121_78_0.052_320_tc.webp" width="160" alt="toilet_plunger toilet_plunger_044-121_78_0.052_320_tc.webp"></a> |
