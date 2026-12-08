#!/usr/bin/env python3
"""국내 PC(GitHub self-hosted runner)에서 도는 수집 실행기.

해외·데이터센터 접속을 막는 출처(sources.json의 pc_only)까지 포함해 전체를 수집하고 main에 올린다.
오늘 PC 수집이 이미 정상으로 끝났으면 아무것도 하지 않는다(09시에 됐으면 11시는 건너뜀).
PC가 꺼져 있어 못 돈 날의 항목은 다음에 켜졌을 때 한꺼번에 잡힌다(직전 스냅샷과 비교하므로).

종료 코드  0 수집 완료 또는 건너뜀, 1 수집·반영 실패
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KST = timezone(timedelta(hours=9))
BOT = ["-c", "user.name=reg-watch-bot", "-c", "user.email=reg-watch-bot@users.noreply.github.com"]


def git(*args, check=True):
    return subprocess.run(["git", *BOT, *args], cwd=ROOT, check=check)


def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return json.load(f)


def pc_rows():
    ids = {s["id"] for s in load("sources.json")["sources"] if s.get("pc_only")}
    try:
        rows = load(os.path.join("data", "status.json")).get("sources", [])
    except (OSError, ValueError):
        rows = []
    return ids, [r for r in rows if r.get("id") in ids]


def done_today():
    ids, rows = pc_rows()
    today = datetime.now(KST).strftime("%Y-%m-%d")
    return bool(ids) and len(rows) == len(ids) and all(
        r.get("ok") and str(r.get("checked_at", "")).startswith(today) for r in rows)


def main():
    env = dict(os.environ, REG_WATCH_PC="1", PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    for attempt in range(3):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        if done_today() and "--force" not in sys.argv:
            print("오늘 PC 수집이 이미 정상으로 끝남. 건너뜀")
            return 0
        code = subprocess.run([sys.executable, os.path.join("scripts", "check.py")], cwd=ROOT, env=env).returncode
        if code != 0:
            print("수집 실패(check.py 종료 코드 %d)" % code)
            return 1
        git("add", "data")
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            print("변경 없음")
        else:
            git("commit", "-q", "-m", "수집 %s (PC)" % datetime.now(KST).strftime("%Y-%m-%d %H:%M"))
            if git("push", "-q", "origin", "HEAD:main", check=False).returncode != 0:
                print("올리지 못함. 최신 main을 받아 다시 수집(%d/3)" % (attempt + 1))
                continue
        bad = [r for r in pc_rows()[1] if not r.get("ok")]
        for r in bad:
            print("PC에서도 실패: %s %s" % (r.get("id"), r.get("error")))
        return 1 if bad else 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
