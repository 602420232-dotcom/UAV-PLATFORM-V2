# risk-api 契约（源码底稿）

> 网关前缀：`/api/v1/risk/**`（已路由）、`/api/v1/airworthiness/**`（**未路由，网关 404**）。
> 认证：Bearer token；读 `ADMIN/OPERATOR/VIEWER`，写 `ADMIN/OPERATOR`。

## POST /api/v1/risk/assess

- 请求：`{"type":"COMPOSITE","longitude":116.4,"latitude":39.9,"altitude":100}`
- 成功：`{"code":200,"data":{"id":...,"type":"COMPOSITE","level":2,"score":...,"factorsJson":"{...}"}}`
- 说明：`factorsJson` 为风险因子（terrainScore 等）；评估为演示/规则模型，**不构成适航结论**。
- 典型失败：未知 `type` 或坐标越界 → 业务错误码。

## GET /api/v1/risk/history

- 参数：`tenantId?、type?、limit?`
- 成功：`{"code":200,"data":[RiskAssessment...]}`
- 备注：租户隔离由 JWT/租户上下文决定；`limit` 上限由 controller 限制。

## GET /api/v1/risk/map

- 参数：`minLon,minLat,maxLon,maxLat`（区域风险格点）
- 成功：`{"code":200,"data":[{...}]}`

## airworthiness（存在但网关不可达）

| 端点 | 状态 |
|---|---|
| GET `/api/v1/airworthiness/standards/{uavModel}` | 控制器存在；网关 404，补路由前不视为已支持 |
| POST `/api/v1/airworthiness/assess` | 同上 |

## 边界

- 风险评分是规则/演示实现，未取真实适航条款与审定数据；不要写成"适航已支持"。
