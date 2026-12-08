#!/bin/sh
set -ex

rm -rf /judger/*
mkdir -p /judger/run /judger/spj

chown compiler:code /judger/run
chmod 711 /judger/run

chown compiler:spj /judger/spj
chmod 710 /judger/spj

CPU_CORE_NUM="$(nproc)"
# 判题是 IO+CPU 混合，worker 数按核数自适应，最多 8（Go 判题核心已替代进程池，不会进程爆炸）
if [ "$CPU_CORE_NUM" -lt 2 ]; then
    export WORKER_NUM=2;
elif [ "$CPU_CORE_NUM" -lt 8 ]; then
    export WORKER_NUM="$CPU_CORE_NUM";
else
    export WORKER_NUM=8;
fi

# 2G 内存机器不再预热 JVM（省内存），仅预热轻量的 Node
( node -e '1' >/dev/null 2>&1 ) &

exec .venv/bin/gunicorn server:app --workers $WORKER_NUM --threads 4 --error-logfile /log/gunicorn.log --bind 0.0.0.0:8080
