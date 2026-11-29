-- 2026-11-29 P6-5：OBSERVER 只读权限 seed（按 resource_key，幂等）
-- 最小权限：仅业务只读 API（必须含 :GET）+ MENU；不授予任何 POST/PUT/DELETE

-- 1) 清理 OBSERVER 的非白名单 API（含历史过度授权的写权限）
DELETE rp FROM sys_role_permission rp
JOIN sys_role r ON r.id = rp.role_id AND r.role_code = 'OBSERVER'
JOIN sys_permission p ON p.id = rp.permission_id
WHERE p.resource_type = 'API'
  AND NOT (
    p.resource_key LIKE '%:GET%' AND (
      p.resource_key LIKE 'api:v1:weather:%'
      OR p.resource_key LIKE 'api:v1:risk:%'
      OR p.resource_key LIKE 'api:v1:assimilation:%'
      OR p.resource_key LIKE 'api:v1:observation:%'
      OR p.resource_key LIKE 'api:v1:planning:%'
      OR p.resource_key LIKE 'api:v1:airspaces:%'
      OR p.resource_key LIKE 'api:v1:flight-plans:GET%'
      OR p.resource_key LIKE 'api:v1:tracking:GET%'
      OR p.resource_key LIKE 'api:v1:utm:GET:%'
    )
  );

-- 2) 授予白名单内只读 API
INSERT IGNORE INTO sys_role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM sys_role r
JOIN sys_permission p
WHERE r.role_code = 'OBSERVER'
  AND p.resource_type = 'API'
  AND p.resource_key LIKE '%:GET%'
  AND (p.resource_key LIKE 'api:v1:weather:%'
    OR p.resource_key LIKE 'api:v1:risk:%'
    OR p.resource_key LIKE 'api:v1:assimilation:%'
    OR p.resource_key LIKE 'api:v1:observation:%'
    OR p.resource_key LIKE 'api:v1:planning:%'
    OR p.resource_key LIKE 'api:v1:airspaces:%'
    OR p.resource_key LIKE 'api:v1:flight-plans:GET%'
    OR p.resource_key LIKE 'api:v1:tracking:GET%'
    OR p.resource_key LIKE 'api:v1:utm:GET:%');

-- 3) 菜单权限（只读导航）
INSERT IGNORE INTO sys_role_permission (role_id, permission_id)
SELECT r.id, p.id
FROM sys_role r
JOIN sys_permission p
WHERE r.role_code = 'OBSERVER'
  AND p.resource_type = 'MENU';
