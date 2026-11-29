# Release Checklist（2.1.0-p8，2026-11-29）

## 1. 版本与制品
- [x] 版本：`2.1.0-p8`（`VERSION` / `VERSION_STATUS.md`）
- [x] CHANGELOG 更新
- [ ] 镜像推送远端仓库（需 `PUSH_REGISTRY` 凭据；当前仅本地）
- [x] 本地镜像 10 个：`uav-platform-v2-<service>:latest`（gateway/platform/weather/risk/assimilation/observation/planning/utm/algorithm-engine/console）

## 2. 配置与密钥
- [ ] `.env` 由部署方注入：`JWT_SECRET`、`DB_ROOT_PASSWORD`、`DB_PASSWORD`、`REDIS_PASSWORD`、`GF_SECURITY_ADMIN_PASSWORD`、`NACOS_AUTH_TOKEN`
- [x] 密钥不以明文入库/入日志；DPAPI 备份在 `G:\FILES\weather\.secrets`
- [x] 默认凭据门禁：deploy.sh 检测 `admin/admin123` 并拒绝
- [ ] 生产建议 Vault/KMS（待外部）

## 3. 部署前检查
- [ ] `docker compose -p uav-platform-v2 -f docker-compose.yml config --quiet`
- [ ] 磁盘/内存/端口（3002/8258/8251-8259/8087/19091/3001/3100）
- [ ] 备份当前 MySQL/Loki（Loki 脚本 + MySQL dump）
- [ ] seed 幂等：observer/phase3/endpoint-grants

## 4. 部署与验证
- [ ] `SKIP_BUILD=1 bash scripts/deploy.sh`
- [ ] 默认凭据门禁输出"已禁用"
- [ ] 安全回归 `pwsh scripts/p7-security-regression.ps1`（28/28）
- [ ] 前端 11 页冒烟（Playwright）
- [ ] `/v3/api-docs` 带 token=404、无 token=403
- [ ] Prometheus targets（10/10）、Loki/Promtail up
- [ ] 容量基线 10 并发 < 1min（20 并发约 110s，按需限流）

## 5. 回滚
- [ ] 保留上一版本镜像 tag（本发布前 `latest` 快照）
- [ ] 保留 `.env` 备份（不提交）
- [ ] 回滚：恢复镜像/`.env` → `docker compose ... up -d --force-recreate` → `console` 重建
- [ ] 回滚后验证登录/安全回归/Prometheus/Loki
- 注意：回滚 JWT secret 会使新 token 失效、旧 token 重新有效，需评估安全窗口。

## 6. 外部阻塞
- 镜像仓库凭据（推送/拉取验证）
- 团队告警 webhook URL（P7-2）
- 正式服务器窗口/地址/凭据/运维责任（P8 交付前置）
- UTM/雷达北斗/适航/PX4 外部输入（挂起）
