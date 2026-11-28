-- 2026-11-29 P6-5：OBSERVER 只读权限 seed（按 resource_key，幂等）
-- 适用：sys_permission 存在 resource_key 的库（当前 V2 实际数据）
INSERT IGNORE INTO sys_role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM sys_role r
JOIN sys_permission p
WHERE r.role_code = 'OBSERVER'
  AND ((p.resource_type = 'API' AND p.resource_key LIKE '%:GET%')
       OR p.resource_type = 'MENU');
