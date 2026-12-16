# 법령·규정 변경 점검

공시·회계·IR 관련 법령과 규정의 변경을 평일 오전에 점검하고, 변경이 있는 날 한 장 보고서(OPR)를 웹 페이지에 올린다. 모든 자료는 공개된 정부·기관 사이트에서 가져온다.

## 동작 순서

| 시각(한국) | 주체 | 하는 일 |
|---|---|---|
| 평일 08:30 | 예약 작업(Claude) | `ROUTINE.md` 절차대로 `scripts/collect.sh`로 수집하고, 새 항목의 관련성을 판단해 `reports/날짜.json` 작성, `scripts/publish.py`로 검사·반영 |
| 요청 시 | GitHub Actions `daily-check` | 예약 작업의 실행 환경에서 사이트 접속이 막혀 있으면 `collect-request.txt`가 올라온다. 이때 GitHub 서버가 대신 수집해 `data/`에 저장 |
| 평일 오후 | GitHub Actions `daily-check` | 보조 수집. 07:40으로 예약했으나 GitHub 예약은 몇 시간 늦게 도는 일이 잦다. 이때 잡힌 항목은 다음 날 아침 보고서에 들어감 |
| 실패 시 즉시, 평일 10:00 | GitHub Actions `pc-check`(국내 PC) | 국내 PC에 설치한 실행기(self-hosted runner)가 전체 출처를 수집. 해외·데이터센터 접속을 막는 출처(`sources.json`의 `pc_only`, 현재 한국거래소 규정 2곳)는 여기서만 수집된다. 08:30 수집에 실패한 출처가 있으면 `pc-request.txt`가 올라와 PC가 바로 수집하고, 그와 별개로 10시에 한 번 수집함(그날 이미 정상 수집했으면 건너뜀). 10:37 전에 잡힌 항목은 당일 보고서에 더해지고, 그 뒤에 잡힌 항목은 다음 날 아침 보고서에 들어감 |
| 평일 10:37 | 예약 작업(Claude) | PC 수집 뒤 새로 쌓인 항목을 같은 `ROUTINE.md` 절차로 오늘 보고서에 더해 한 번 더 반영. 대기 항목이 없으면 가동 기록만 남김 |
| 수시 | GitHub Pages | `index.html`이 `data/`와 `reports/`를 읽어 화면에 표시 |

수집은 `scripts/check.py`가 한다. 출처를 읽어 직전 스냅샷과 비교하고 새 항목을 `data/pending.json`에 쌓는다. `pc_only` 출처는 PC가 아닌 곳에서는 접속하지 않고 PC 수집의 마지막 결과를 그대로 싣는다. PC 수집이 4일 넘게 없으면 실패로 표시한다. PC가 꺼져 있던 날의 항목은 다음 PC 수집 때 한꺼번에 잡힌다. 모든 출처가 실패하면(실행 환경의 망 차단) 마지막 정상 결과를 덮어쓰지 않고 점검 기록에 실패 한 줄만 남긴다.

## 파일

| 경로 | 내용 |
|---|---|
| `sources.json` | 점검 출처, 관심 단어, 제외 단어 |
| `scripts/check.py` | 수집과 비교(파이썬 표준 라이브러리만 사용) |
| `scripts/collect.sh` | 수집 실행기. 직접 수집하고, 접속이 막히면 GitHub 서버에 수집을 맡김 |
| `scripts/pc_collect.py` | 국내 PC용 수집 실행기. 전체 수집 후 main에 올림. 오늘 이미 정상 수집했으면 건너뜀 |
| `PC-RUNNER.md` | 국내 PC에 수집 실행기를 설치하는 방법 |
| `collect-request.txt` | GitHub 서버 수집 요청 표시(내용은 요청 시각) |
| `scripts/publish.py` | 보고서 형식 검사, 변경 이력 반영, 대기 항목 비우기 |
| `ROUTINE.md` | 예약 작업이 따르는 절차와 보고서 작성 규칙 |
| `data/state.json` | 출처별로 이미 본 항목 |
| `data/pending.json` | 아직 보고서로 정리하지 않은 새 항목 |
| `data/status.json` | 마지막 점검 결과와 출처별 상태 |
| `data/changes.json` | 보고서 목록 |
| `reports/` | 날짜별 보고서 |

## 출처를 더하거나 고칠 때

`sources.json`의 `sources`에 한 줄을 더한다.

- 법률·시행령: `{"id": "...", "type": "law", "area": "공시", "name": "법령 정식 명칭"}`
- 금융위 고시 등 행정규칙: `"type": "admrul"`
- 게시판: `"type": "board"`, 목록 주소 `url`, 글 링크에서 번호를 뽑는 정규식 `link_re`, 글 주소 틀 `item_url`

고친 뒤 `python3 scripts/check.py --dry-run --only 새id`로 읽히는지 확인한다. 처음 보는 출처는 기준선만 잡고 알리지 않는다.

## 한계

- 국회에 계류 중인 의원 발의 법안은 점검하지 않는다. 법률은 공포된 시점에 잡힌다.
- 첨부 파일(hwp, pdf) 안의 내용은 읽지 않는다. 본문에 요지가 없으면 보고서에 원문 확인이 필요하다고 적는다.
- 자동으로 정리한 문서이므로 적용 전에 원문을 확인해야 한다.
