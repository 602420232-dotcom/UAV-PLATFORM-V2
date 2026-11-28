package com.uav.platform.controller;

import com.uav.common.core.result.Result;
import com.uav.platform.service.UsageService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import jakarta.validation.constraints.NotNull;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/usage")
@RequiredArgsConstructor
@Validated
public class UsageController {

    private final UsageService usageService;

    @GetMapping("/daily")
    @PreAuthorize("@perm.has('api:v1:usage:GET:daily') or hasAnyRole('ADMIN','OPERATOR','VIEWER','OBSERVER')")
    public Result<List<Map<String, Object>>> dailyAggregation(
            @RequestParam @NotNull Long tenantId,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {
        return Result.success(usageService.getDailyAggregation(tenantId, startDate, endDate));
    }

    @GetMapping("/api-path")
    @PreAuthorize("@perm.has('api:v1:usage:GET:api-path') or hasAnyRole('ADMIN','OPERATOR','VIEWER','OBSERVER')")
    public Result<List<Map<String, Object>>> apiPathAggregation(
            @RequestParam @NotNull Long tenantId,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {
        return Result.success(usageService.getApiPathAggregation(tenantId, startDate, endDate));
    }
}
