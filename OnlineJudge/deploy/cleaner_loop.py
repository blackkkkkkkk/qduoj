"""每天凌晨 3 点（北京时间）执行一次压缩包过期清理。"""
import subprocess
import time
from datetime import datetime, timedelta, timezone

# 中国固定 UTC+8（无夏令时），避免依赖 tzdata
CST = timezone(timedelta(hours=8))


def next_run(now):
    run = now.replace(hour=3, minute=0, second=0, microsecond=0)
    if run <= now:
        run += timedelta(days=1)
    return run


def main():
    while True:
        now = datetime.now(CST)
        run = next_run(now)
        wait = (run - now).total_seconds()
        print("next clean at %s (in %.0f seconds)"
              % (run.strftime("%Y-%m-%d %H:%M:%S"), wait), flush=True)
        time.sleep(wait)
        try:
            subprocess.run(["python3", "manage.py", "clean_expired_packages"],
                           cwd="/app", check=False)
        except Exception as exc:  # noqa: BLE001
            print("clean failed:", exc, flush=True)
        time.sleep(60)


if __name__ == "__main__":
    main()
