# assimilation-api 契约（源码底稿）

> 网关前缀：`/api/v1/assimilation/**`；认证 Bearer；读 `ADMIN/OPERATOR/VIEWER`，写 `ADMIN/OPERATOR`。
> OpenAPI 运行时不可用（500），以下以控制器源码为准。

## 任务接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/v1/assimilation/tasks` | 提交同化任务（异步，返回任务 id / status） |
| GET | `/api/v1/assimilation/tasks` | 任务分页：`{current,pages,size,total,records[]}` |
| GET | `/api/v1/assimilation/tasks/{id}` | 单个任务状态 |
| GET | `/api/v1/assimilation/tasks/{id}/result` | 任务结果（完成前为空/提示未完成） |
| POST | `/api/v1/assimilation/tasks/{id}/cancel` | 取消任务 |

成功示例（列表）：`{"code":200,"data":{"current":1,"size":10,"total":0,"records":[]}}`
典型失败：任务不存在 → 业务 404；未完成取结果 → 业务错误。

## GPR 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| POST | `/api/v1/assimilation/gpr-postprocess` | GPR 后处理（参数见控制器 DTO） |
| GET | `/api/v1/assimilation/gpr/uncertainty` | GPR 不确定度查询 |

## 边界

- 同化算法实际执行依赖 algorithm-engine / 外部数据；无数据时返回空任务是可观察到的正常状态。
