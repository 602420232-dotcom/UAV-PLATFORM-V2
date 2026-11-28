# planning-api 接口文档（节选）

> 2026-11-28：记录任务规划主链路。服务端口容器内 8086，宿主 `8256`，经网关 `8258`。
> 认证：`POST /api/v1/auth/login` 取 `data.token`，后续 `Authorization: Bearer <token>`。
> 权限：写接口 `ROLE_ADMIN/ROLE_OPERATOR`，读接口加 `ROLE_VIEWER`。

## POST /api/v1/planning/mission

提交集群任务规划（VRPTW）。异步：立即返回任务，结果通过 `GET /tasks/{id}` 轮询。

### 请求体

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| uavList | array | 是 | 无人机列表，元素可含 `id/name/maxPayload/maxEndurance/speed/lat/lng` |
| taskList | array | 是 | 任务点列表，元素含 `id/lat/lng/demand`（可选 `earliest/latest/service_time`） |
| areaBounds | object | 否 | 区域边界 `{minLat,maxLat,minLng,maxLng}`；缺省用任务点均值 |
| priorities | object | 否 | 优先级映射 |
| **balanceWeight** | **number** | **否** | **负载均衡权重：0=关闭；默认 0.5；越大越均衡（距离代价略增）** |

```json
{
  "uavList": [
    {"id": "U1", "maxPayload": 40.0, "maxEndurance": 3600, "speed": 15, "lat": 30.6, "lng": 104.0}
  ],
  "taskList": [{"id": "T1", "lat": 30.61, "lng": 104.02, "demand": 1.0}],
  "areaBounds": {"minLat": 30.5, "maxLat": 31.0, "minLng": 103.8, "maxLng": 104.5},
  "balanceWeight": 3.0
}
```

### 响应

`{"code":200,"success":true,"data": PlanningTask}`，`data.id` 用于轮询。

## GET /api/v1/planning/tasks/{id}

返回任务状态（`QUEUED/RUNNING/SUCCESS/FAILED`）、进度与错误。

## GET /api/v1/planning/tasks/{id}/mission

返回任务规划结果；`data.scheduleJson` 为引擎结果（`routes[].waypoints/load/cost`、`total_cost`、`vehicles_used`）。

## 引擎参数（planning-api → algorithm-engine）

planning-api 将 `uavList/taskList` 转换为 VRPTW 入参后经 Kafka 发送：

| 参数 | 来源 | 说明 |
|---|---|---|
| start / goal | areaBounds 中心 | 仓库点 |
| waypoints | taskList 的 lat/lng | 任务点序列 |
| num_vehicles | uavList 数量 | **车队上限（硬约束）** |
| capacity | 首架 UAV 的 maxPayload（默认 10） | 单车容量 |
| speed | 首架 UAV 的 speed | 速度 |
| balance_weight | 请求 `balanceWeight` | 负载均衡权重（缺省 0.5） |

## 实测参考（2026-11-28）

- 10 架 / 200 单：`balanceWeight=0.5` → 10 条路线、每架 20 单、4.1 s；
- `balanceWeight=0` → spread 37；`balanceWeight=3` → spread 1（7 条路线，代价 +5.4%）。
- 证据：`trae/docs/evidence/ch7/perf/v2_mission_10x200_balanced_20261128.json`、`v2_mission_balance_weight_compare_20261128.json`。

## 任务语义（P6-6 补充）

- 状态：`QUEUED → RUNNING → SUCCESS | FAILED`；`CANCELLED` 可发生在未完成阶段。
- 失败原因：`errorMsg`（引擎校验失败、执行异常、超时）；**不要把失败当成功**，前端需显式展示。
- 结果：`/mission` 的 `scheduleJson` 为引擎输出（`routes[].waypoints/load/cost`、`total_cost`、`vehicles_used`）。
- 车队约束：`num_vehicles` 为硬上限；`balanceWeight` 控制负载均衡（0 关闭）。
- 气象来源：规划请求当前不携带逐点气象覆盖，天气影响在引擎侧按参数/外部上下文处理；**任务结果不自动附带气象来源**。
- 风险判定：`risk-api` 的评估与规划解耦；规划结果**不包含**适航/风险结论，需单独调用风险评估。
- 超时/并发：服务端 Kafka 异步执行；并发能力见 `trae/docs/evidence/ch7/p6_concurrency_observability_20261129.md`。
