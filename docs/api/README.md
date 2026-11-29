# API 文档索引（受控入口，P6-6）

> **定位**：按服务索引 + 源码契约，不做运行时聚合。所有入口以 **经 API 网关实际可达** 为准。
> **认证**：`POST /api/v1/auth/login` 取 token，请求头 `Authorization: Bearer <token>`。
> **OpenAPI 运行时已明确禁用（P7-4）**：各服务 `/v3/api-docs` 需认证且返回 HTTP 404（不再 500）；本目录以控制器源码为底稿，标记每条入口的可达状态。

## 服务索引

| 服务 | 网关前缀 | 文档 | 状态 |
|---|---|---|---|
| planning-api | `/api/v1/planning/**` | [planning-api.md](planning-api.md) | ✅ 手工契约（含任务语义） |
| weather-api | `/api/v1/weather/**` | [weather-api.md](weather-api.md) | ✅ 源码契约；OpenAPI ❌ |
| risk-api | `/api/v1/risk/**`、`/api/v1/airworthiness/**` | [risk-api.md](risk-api.md) | ✅ 源码契约；airworthiness 网关未路由 |
| assimilation-api | `/api/v1/assimilation/**` | [assimilation-api.md](assimilation-api.md) | ✅ 源码契约；OpenAPI ❌ |
| utm-api | `/api/v1/utm/**`、`/api/v1/airspaces/**`、`/api/v1/flight-plans/**`、`/api/v1/tracking/**` | [utm-api.md](utm-api.md) | ✅ 源码契约；本地/外部 UTM 分开标注 |

## 可达性实测（2026-11-29）

| 入口 | 结果 |
|---|---|
| `GET /api/v1/weather/region` | 200 |
| `GET /api/v1/assimilation/tasks` | 200 |
| `GET /api/v1/utm/environment/config` | 200 |
| `GET /api/v1/airworthiness/standards/{model}` | **404（网关未路由，需补）** |
| `GET /api/v1/tracking/ws/subscriptions` | 200 但业务 code=2000（未实现/异常） |
| `GET /v3/api-docs`（任一服务） | 需认证；认证后 200 但业务 500（springdoc 生成失败） |

## 权限约定

- 读：`ADMIN/OPERATOR/VIEWER`；写：`ADMIN/OPERATOR`（控制器已按角色校验）。
- 管理类（用户/角色/权限/数据库）：`SUPER_ADMIN`。
- 未认证仅：`/actuator/health`（无详情）、`/api/v1/auth/**`、少量公共业务接口。

## 不可用/已知问题

1. OpenAPI 运行时 500：springdoc 生成失败，需单独修复（不影响本索引）。
2. `airworthiness` 控制器存在但网关无路由（404），补路由前不写入"已支持"。
3. 文档不可用服务已明确标注，不拖垮本索引。
