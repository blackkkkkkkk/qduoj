# 生产环境部署配置（裸机）

线上主机：`47.112.202.33`，站点 `https://lookbook.xin`。
本目录保存服务器上**实际生效**的配置文件，改动流程：先改本目录 → 同步到服务器 → 提交。

## 文件对应关系

| 本目录 | 服务器路径 | 说明 |
|---|---|---|
| `nginx-onlinejudge.conf` | `/etc/nginx/sites-enabled/onlinejudge` | 站点配置（80/443 两个 server 块） |
| `systemd/oj-backend.service` | `/etc/systemd/system/oj-backend.service` | Django `runserver 0.0.0.0:8000` |
| `systemd/oj-dramatiq.service` | `/etc/systemd/system/oj-dramatiq.service` | 判题任务 worker（消费 Redis 队列） |
| `systemd/oj-judge.service` | `/etc/systemd/system/oj-judge.service` | JudgeServer，监听 `127.0.0.1:5000` |
| `systemd/oj-judge-heartbeat.service` | `/etc/systemd/system/oj-judge-heartbeat.service` | 每 3 秒发一次心跳的常驻循环 |
| `heartbeat_loop.py` | `/root/JudgeServer/server/heartbeat_loop.py` | 心跳循环脚本（由上面单元调用） |

四个单元均已 `systemctl enable`，服务器重启后自动拉起。

## 为什么心跳是 3 秒

后端 `conf/models.py` 里 `JudgeServer.status` 的判定阈值是 **6 秒**——心跳超过 6 秒就判为 abnormal，调度器不再派题。所以心跳必须比 6 秒更频繁，这里取 3 秒。

## 缓存策略（重要）

`index.html` 与 `sw.js` 必须 `no-store`：

```nginx
location ~ \.html$ {
    add_header Cache-Control "no-store, no-cache, must-revalidate";
}
location = /sw.js {
    add_header Cache-Control "no-store, no-cache, must-revalidate";
}
```

否则浏览器会按启发式缓存保留旧入口页，而每次部署 `dist` 会替换掉旧的 hash bundle，导致「重开网站白屏、刷新才正常」。

`/static/` 用 `no-cache`（ETag 校验，命中返回 304），`/public/` 图片缓存 7 天。

## 更新配置的步骤

```bash
# 覆盖 → 校验 → 重载
cp nginx-onlinejudge.conf /etc/nginx/sites-enabled/onlinejudge
nginx -t && systemctl reload nginx

# systemd 单元
cp systemd/oj-*.service /etc/systemd/system/
systemctl daemon-reload
systemctl restart oj-backend oj-dramatiq oj-judge oj-judge-heartbeat
```

## 密钥文件（不入库）

判题机 token 不写在单元文件里，由 `/root/.oj-secrets/judge.env` 提供（权限 600）：

```bash
mkdir -p /root/.oj-secrets && chmod 700 /root/.oj-secrets
printf 'TOKEN=%s\n' "$(openssl rand -hex 32)" > /root/.oj-secrets/judge.env
chmod 600 /root/.oj-secrets/judge.env
```

改完要同步后端数据库里的 `SysOptions.judge_server_token`（判题机与后端必须一致），并重启 `oj-judge`、`oj-judge-heartbeat`。

## 生产环境变量

`oj-backend.service` 通过环境变量关闭调试并限制 Host：

```
Environment=OJ_DEBUG=0
Environment=OJ_ALLOWED_HOSTS=lookbook.xin,47.112.202.33,127.0.0.1,localhost
```

`oj/settings.py` 按 `OJ_ENV` 选择 dev/production 配置；这里不切 `OJ_ENV`，只覆盖 `DEBUG`/`ALLOWED_HOSTS`，避免 `DATA_DIR` 从 `/root/OnlineJudge/data` 变成 `/data`。

## 相关脚本（不在本仓库）

- `/root/deploy_dist.sh`：发布前端 dist（清理 `__STATIC_CDN_HOST__` 占位符 + 自检）
- 本地 `server-scripts/build-and-deploy.ps1`：本地构建 → 上传 → 调用上面的脚本发布
