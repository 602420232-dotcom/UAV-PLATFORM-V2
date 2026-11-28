# weather-api 契约（源码底稿）

> 网关前缀：`/api/v1/weather/**`；认证：Bearer token；读权限 `ADMIN/OPERATOR/VIEWER`。
> OpenAPI 运行时不可用（500），以下以 `WeatherController.java` 为准。

## POST /api/v1/weather/point

- 权限：`ADMIN/OPERATOR`
- 请求：`{"longitude":116.4,"latitude":39.9,"altitude":100.0,"source":"ERA5","forecastTime":"2026-11-29T00:00:00"}`
- 成功：`{"code":200,"data":{"longitude":...,"latitude":...,"temperature":...,"windSpeed":...,"windDirection":...,"humidity":...,"pressure":...,"visibility":...}}`
- 典型失败：缺 `longitude/latitude` → `{"code":1000,"message":"must not be null"}`

## GET /api/v1/weather/region

- 权限：`ADMIN/OPERATOR/VIEWER`
- 参数：`minLon,minLat,maxLon,maxLat,altitude?,source?,forecastTime?`
- 成功：`{"code":200,"data":[WeatherGrid...]}`
- 失败：参数缺失/非法 → 400 参数校验错误

## POST /api/v1/weather/wind-profile

- 权限：`ADMIN/OPERATOR`
- 请求：`{"longitude":116.4,"latitude":39.9,"minAltitude":0,"maxAltitude":1000,"interval":50}`
- 成功：`{"code":200,"data":{"longitude":...,"latitude":...,"levels":[...]}}`

## POST /api/v1/weather/fusion

- 权限：`ADMIN/OPERATOR`
- 请求同 `point`；成功返回融合后的 `WeatherGrid`（`source` 标注来源）

## 说明

- 气象页前端走 console nginx → gateway → 本服务，字段已由前端映射为 `lon/lat` 展示。
- 当前数据为服务内置模拟/真实源混合，`source` 字段可用于区分，但**不代表所有点为真实观测**。
