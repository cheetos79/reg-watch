# 국내 PC 수집 실행기 설치

한국거래소 규정 사이트는 해외·데이터센터에서 오는 접속을 막는다. 그래서 국내 PC를 GitHub Actions 실행기(self-hosted runner)로 등록해 그 PC에서 수집한다. 설치는 한 번만 한다.

## 먼저 확인할 것

- PC 브라우저에서 `https://rule.krx.co.kr/out/index.do`가 열리는지 본다. 열리지 않으면 이 방법으로도 수집되지 않는다.
- 이 저장소는 공개 상태다. 공개 저장소의 실행기는 외부 사람이 보낸 pull request의 코드를 PC에서 돌릴 수 있다. 설치 전에 아래 설정을 반드시 한다.
  - 저장소 Settings → Actions → General → "Fork pull request workflows from outside collaborators"를 **Require approval for all external contributors**로 둔다.
  - 모르는 사람이 보낸 pull request의 실행 승인 버튼을 누르지 않는다.
  - 더 안전하게 하려면 저장소를 비공개로 바꾼다(GitHub Pages 공개 여부는 요금제에 따라 달라진다).

## 설치(Windows 기준)

1. Python 3와 Git for Windows를 설치한다. 명령 프롬프트에서 `python --version`, `git --version`이 나오면 된다.
2. 저장소 Settings → Actions → Runners → **New self-hosted runner** → Windows를 고른다. 화면에 나오는 명령을 PowerShell에 그대로 붙여 실행한다(내려받기, 압축 풀기, `config.cmd`).
3. `config.cmd`가 묻는 항목 중 **labels**에 `reg-watch-pc`를 넣는다. 나머지는 Enter로 넘긴다.
4. "Would you like to run the runner as service?"에 `Y`로 답한다. PC를 켜면 로그인하지 않아도 실행기가 돈다.
5. 저장소 Settings → Actions → Runners에서 실행기가 **Idle**로 보이면 끝이다.

## 시험

저장소 Actions → `pc-check` → **Run workflow**를 누른다. 끝난 뒤 웹 페이지의 출처 상태에서 한국거래소 2곳이 정상으로 바뀌면 된다.

## 동작

- 예약 없이 요청이 올 때만 돈다. 평일 10시 수집에 실패한 출처가 있거나 한국거래소가 오늘 수집되지 않았으면 요청이 온다. GitHub 예약은 늦게 시작하는 일이 있다.
- 그날 PC 수집이 이미 정상으로 끝났으면 다시 수집하지 않는다.
- PC가 꺼져 있으면 실행이 대기하다가 PC가 켜지면 돈다. GitHub는 하루까지 대기시키고, 그보다 오래 꺼져 있으면 그 실행은 실패로 끝난다. 못 잡은 항목은 다음 수집 때 한꺼번에 잡힌다. 다만 게시판 첫 화면에서 밀려날 만큼 오래 꺼 두면 빠질 수 있다.
- PC 수집이 4일 넘게 없으면 웹 페이지에 한국거래소 출처가 실패로 표시된다.
