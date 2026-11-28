package com.uav.planning.dto;

import jakarta.validation.constraints.NotEmpty;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.List;
import java.util.Map;

/**
 * 任务规划请求
 */
@Data
public class PlanMissionRequest {

    /** 无人机列表 */
    @NotEmpty
    private List<Map<String, Object>> uavList;

    /** 任务列表 */
    @NotEmpty
    private List<Map<String, Object>> taskList;

    /** 区域边界 {minLon, minLat, maxLon, maxLat} */
    private Map<String, Double> areaBounds;

    /** 优先级配置 */
    private Map<String, Integer> priorities;

    /** 负载均衡惩罚权重（可选，默认 0.5；0=关闭均衡） */
    @Schema(description = "负载均衡惩罚权重：0 关闭均衡；默认 0.5；越大越均衡（距离代价略增）",
            example = "3.0", defaultValue = "0.5")
    private Double balanceWeight;
}
