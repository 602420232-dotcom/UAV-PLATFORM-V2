package com.uav.common.security.rbac;

import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;

/**
 * P6-5 JWT/RBAC 迁移阶段 1：权限校验器。
 *
 * <p>角色表示"用户是谁"，权限表示"能做什么"。权限以
 * {@code sys_permission.resource_key}（如 {@code api:v1:planning:POST:mission}）
 * 写入 JWT 的 {@code permissions} claim，由 JWT 过滤器加入 authorities。</p>
 *
 * <p>为迁移期兼容：ADMIN/SUPER_ADMIN 仍全放行；其他用户按 authority 精确匹配。</p>
 */
@Component("perm")
public class PermissionChecker {

    public boolean has(String permission) {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth == null || !auth.isAuthenticated()) {
            return false;
        }
        for (GrantedAuthority authority : auth.getAuthorities()) {
            String value = authority.getAuthority();
            if ("ROLE_ADMIN".equals(value) || "ROLE_SUPER_ADMIN".equals(value)) {
                return true;
            }
            if (permission.equals(value)) {
                return true;
            }
        }
        return false;
    }
}
