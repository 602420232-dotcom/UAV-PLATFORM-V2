package com.uav.utm.controller;

import com.uav.common.core.result.Result;
import com.uav.utm.entity.ConflictAlert;
import com.uav.utm.service.UavTrackingService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * UTM 冲突告警查询（P5-1 补口：前端 /api/v1/utm/conflict-alerts 原 404）。
 */
@RestController
@RequestMapping("/api/v1/utm")
@RequiredArgsConstructor
@Tag(name = "UTM 冲突告警", description = "查询空域/无人机冲突告警")
public class ConflictAlertController {

    private final UavTrackingService uavTrackingService;

    @GetMapping("/conflict-alerts")
    @PreAuthorize("@perm.has('api:v1:utm:GET:conflict-alerts') or hasAnyRole('ADMIN','OPERATOR','VIEWER','OBSERVER')")
    @Operation(summary = "冲突告警列表", description = "按状态与条数查询冲突告警，默认 ACTIVE、50 条")
    public Result<List<ConflictAlert>> listAlerts(
            @RequestParam(required = false) String status,
            @RequestParam(defaultValue = "0") int offset,
            @RequestParam(defaultValue = "50") int limit) {
        int capped = Math.max(1, Math.min(limit, 200));
        int safeOffset = Math.max(0, offset);
        return Result.success(uavTrackingService.listAlerts(status, safeOffset, capped));
    }
}
