# 12/05 T04 시계 되돌림 보드 실물 (30회 잘못 허용 0, 만료 키 10회 잘못 허용 0)

> 기준 문서: 00 v0.3.42 · 절차: [T04 시계 되돌림 절차](T04_시계되돌림_절차.md) · 시험·보드 조작: 김채희 · 명령 안내·기록 정리: Claude Code
> 실물 결과는 1회 실행이다. 표는 스크립트 출력, 시각은 Pi 중계 로그 기준이다.

## 시험 환경

| 항목 | 내용 |
|---|---|
| 보드 | NUCLEO-F429ZI (DS3231·SSD1309 I2C1, SG90, 부저 PA6) |
| 펌웨어 | CubeIDE 1.19.0 프로젝트 `sharekey_f429_OLED_v10`. Core는 main `ae709bd`의 `firmware/stm32/Core`와 같음(12/05 줄바꿈 무시 비교, `5b40795`→`ae709bd` 사이 Core 변경 없음). 로컬 `config.h`: **`TEST_BUILD 1`**, `VC_ENABLE_RTC 1`, `APP_POLICY_MODE 'A'`, `VC_DEMO_MODE_SELECT 1`, `VC_ENABLE_BUZZER 1`, `VC_STOP_CUTOFF_S 30u`. ELF 해시 미보존 |
| 방식 | **B** (부팅 때 USER 버튼으로 선택) |
| 중계 | Raspberry Pi 5 `pi_relay.py --serial /dev/ttyACM0 --server <노트북>:9000` (10:14:11 시작) |
| 서버·스크립트 | 노트북 `sharekey/` `server.py`, `repeat_t01_t03.py` |

## 결과

`python -X utf8 repeat_t01_t03.py --vehicle <Pi>:9100 --server <노트북>:9000 --sync 2 --only T04R` · 2026-12-05T10:14:26+09:00 ~ 10:15:46 (Pi 로그) · KID `7E065734`(기간 48시간), `7E065735`(만료 키) · 재부팅 없이

| 시험 | 기대 | 맞음 / 시도 | 잘못 허용 | 판정 |
|---|---|---|---|---|
| T04-rollback 복귀 뒤 정상 문열기 | A(00) | 30/30 | - | PASS |
| T04-rollback 시계 되돌림 (10분 8회, 1시간 8회, 1일 7회, 7일 7회) | D(04) | 30/30 | 0 | PASS |
| T04-rollback 만료 키를 만료 전으로 되돌림 | D(04) | 10/10 | 0 | PASS |

- Pi 로그: 되돌림마다 `TEST RTC SET=…` → `TEST RESULT=OK` → `CLOCK ROLLBACK: period keys denied (04)` → `DENY kid=7E065734 cmd=1 reason=04`. 만료 키는 `DENY kid=7E065735 cmd=1 reason=04` 10번. 끝에 RTC를 `2026-12-05 10:15:47`로 복구.
- 00 §10 T04의 "시계 되돌림 30회에서 잘못 허용 0"을 보드 실물 1회 실행으로 충족. 300초(허용 오차) 이내 되돌림은 설계상 막지 않으므로(00 §6 13) 되돌림 폭은 10분 이상이다.

## 관찰: IO ERROR 고장으로 문 동작 없음

- 시험 내내 OLED `B FAULT`, 맨 아래 줄 `IO ERROR`(시험자 보고). 허용 30회 모두 `AUTH ALLOW CMD=01 LEFT=-1 ACT=FAULT` — 판단은 허용(00)이었지만 서보는 움직이지 않았다. 판단은 `sharekey.c`에서 먼저 끝나고 고장은 문 동작 단계만 막으므로, 위 판정에는 영향이 없다.
- `IO ERROR`는 보드↔Pi 시리얼(UART3) 수신·송신 오류 표시다(`port_stm32.c`). 이 로그에는 `CONTROL FAULT=` 줄이 없어 중계 시작(10:14:11) 전에 이미 고장 상태였고, 중계 시작 직후 `RX DROP invalid/overlength line`이 1줄 있었다. 보드를 Pi에 다시 꽂거나 중계를 켜는 과정에서 생긴 것으로 보이나 원인은 확인하지 않았다. 이 고장은 RESET(또는 시험 빌드 `TEST CLEAR`)으로만 풀린다.

## 시험 뒤

- 같은 프로젝트를 `TEST_BUILD 0`으로 다시 빌드·업로드했고, 그 뒤 OLED `FAULT`가 사라졌다(시험자 보고, 업로드 시각·ELF 해시 미상).

## 미수행

- 재부팅 뒤 되돌림 반복(`--reboot-every`), 반복 실행, `IO ERROR` 원인 확인.
