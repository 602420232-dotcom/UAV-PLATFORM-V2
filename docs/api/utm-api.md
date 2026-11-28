# utm-api 契约（源码底稿）

> 网关前缀（已路由）：`/api/v1/utm/**`、`/api/v1/airspaces/**`、`/api/v1/flight-plans/**`、`/api/v1/tracking/**`。
> 认证 Bearer；写 `ADMIN/OPERATOR`，读加 `VIEWER`。

## 本地空域与飞行计划

| 方法 | 路径 | 说明 | 实测 |
|---|---|---|---|
| GET | `/api/v1/airspaces` | 空域列表 | 200 `data: []` |
| POST | `/api/v1/airspaces` | 创建空域 | 需请求体 |
| GET | `/api/v1/airspaces/check?lon&lat&altitude` | 空域限制检查 | 需参数 |
| POST | `/api/v1/flight-plans` | 提交飞行计划 | — |
| GET | `/api/v1/flight-plans` | 飞行计划列表 | 200 `data: []` |
| GET | `/api/v1/flight-plans/{id}` | 详情 | — |
| POST | `/api/v1/flight-plans/{id}/{approve\|reject\|start\|complete}` | 状态流转 | — |

## 跟踪（本地）

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/v1/tracking/positions` | 上报位置 |
| GET | `/api/v1/tracking/uavs/{uavId}/position` | 最新位置 |
| GET | `/api/v1/tracking/uavs/{uavId}/history` | 轨迹历史 |
| POST | `/api/v1/tracking/conflicts/check` | 冲突检测 |
| GET | `/api/v1/tracking/ws/subscriptions` | WebSocket 订阅信息（**实测业务 code=2000，未实现/异常**） |

## 告警

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/v1/utm/conflict-alerts?status=&offset=&limit=` | 冲突告警分页（limit 上限 200），返回 `conflict_alert` 行 |

## 环境配置（**本地开关，不代表外部 UTM 联调完成**）

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/v1/utm/environment/config` | 当前模式 `MOCK/HYBRID/REAL`、外部 base-url、api-key 掩码 |
| POST | `/api/v1/utm/environment/switch` | 切换模式（受控） |
| POST | `/api/v1/utm/environment/test-connection` | 测试外部 UTM 连通性 |

## 边界（必须显式区分）

- 本地接口（空域/飞行计划/跟踪/冲突告警）可用性以实测为准；当前空域与飞行计划列表为空属正常。
- **外部 UTM 平台对接未完成联调**：`environment` 只是配置与连通性测试入口；解挂条件见 `D:\weather\docs\141_P6任务规划_20261129.md`。
- `tracking/ws/subscriptions` 当前 200 但业务异常，不要写成已支持。
