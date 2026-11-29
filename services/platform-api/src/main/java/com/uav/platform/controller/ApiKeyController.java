package com.uav.platform.controller;

import com.uav.common.core.result.Result;
import com.uav.common.core.util.TenantContext;
import org.springframework.util.StringUtils;
import com.uav.platform.entity.ApiKey;
import com.uav.platform.service.ApiKeyServiceImpl;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.util.List;

@RestController
@RequestMapping("/api/v1/api-keys")
@RequiredArgsConstructor
@Validated
public class ApiKeyController {

    private final ApiKeyServiceImpl apiKeyService;

    private String currentTenantId() {
        String tenantId = TenantContext.getTenantId();
        return StringUtils.hasText(tenantId) ? tenantId : null;
    }

    private boolean tenantMismatch(Long tenantId) {
        String ctx = currentTenantId();
        return ctx != null && !ctx.equals(String.valueOf(tenantId));
    }

    @PostMapping
    @PreAuthorize("@perm.has('api:v1:api-keys:POST')")
    public Result<ApiKey> generate(@Valid @RequestBody GenerateApiKeyRequest request) {
        String ctx = currentTenantId();
        if (ctx != null) {
            request.setTenantId(Long.valueOf(ctx));
        }
        ApiKey apiKey = apiKeyService.generateApiKey(
                request.getTenantId(),
                request.getName(),
                request.getRateLimit(),
                request.getExpiresInDays()
        );
        return Result.success(apiKey);
    }

    @GetMapping("/{id}")
    @PreAuthorize("@perm.has('api:v1:api-keys:GET:{id}')")
    public Result<ApiKey> getById(@PathVariable Long id) {
        ApiKey apiKey = apiKeyService.getById(id);
        if (apiKey == null || tenantMismatch(apiKey.getTenantId())) {
            return Result.error(404, "API Key 不存在");
        }
        return Result.success(apiKey);
    }

    @GetMapping("/tenant/{tenantId}")
    @PreAuthorize("@perm.has('api:v1:api-keys:GET:{id}')")
    public Result<List<ApiKey>> listByTenant(@PathVariable Long tenantId) {
        if (tenantMismatch(tenantId)) {
            return Result.error(403, "无权访问其他租户 API Key");
        }
        return Result.success(apiKeyService.listByTenant(tenantId));
    }

    @PostMapping("/{id}/enable")
    @PreAuthorize("@perm.has('api:v1:api-keys:GET:tenant:{tenantId}')")
    public Result<Void> enable(@PathVariable Long id) {
        ApiKey apiKey = apiKeyService.getById(id);
        if (apiKey == null || tenantMismatch(apiKey.getTenantId())) {
            return Result.error(404, "API Key 不存在");
        }
        apiKeyService.enableApiKey(id);
        return Result.success();
    }

    @PostMapping("/{id}/disable")
    @PreAuthorize("@perm.has('api:v1:api-keys:POST:{id}:enable')")
    public Result<Void> disable(@PathVariable Long id) {
        ApiKey apiKey = apiKeyService.getById(id);
        if (apiKey == null || tenantMismatch(apiKey.getTenantId())) {
            return Result.error(404, "API Key 不存在");
        }
        apiKeyService.disableApiKey(id);
        return Result.success();
    }

    @DeleteMapping("/{id}")
    @PreAuthorize("@perm.has('api:v1:api-keys:POST:{id}:disable')")
    public Result<Void> delete(@PathVariable Long id) {
        ApiKey apiKey = apiKeyService.getById(id);
        if (apiKey == null || tenantMismatch(apiKey.getTenantId())) {
            return Result.error(404, "API Key 不存在");
        }
        apiKeyService.removeApiKey(id);
        return Result.success();
    }

    @lombok.Data
    public static class GenerateApiKeyRequest {
        @NotNull
        private Long tenantId;
        @NotBlank
        private String name;
        private Integer rateLimit;
        private Integer expiresInDays;
    }
}
