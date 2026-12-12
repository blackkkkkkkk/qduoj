"""常驻心跳：QDUOJ 后端要求 6 秒内有心跳，这里每 3 秒发一次。"""
import os
import sys
import time

os.chdir("/root/JudgeServer/server")
sys.path.insert(0, "/root/JudgeServer/server")

from service import JudgeService  # noqa: E402

svc = JudgeService()
while True:
    try:
        svc.heartbeat()
    except Exception as e:  # noqa: BLE001
        print("heartbeat failed:", e, flush=True)
    time.sleep(3)
