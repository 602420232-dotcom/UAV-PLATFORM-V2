-- 2026-11-29 P6-5 阶段3：补齐端点权限键并按原角色授权（幂等）

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:DELETE:{id}','API','api:v1:algorithms:DELETE:{id}','api:v1:algorithms:DELETE:{id}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:DELETE:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:DELETE:{id}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:GET','API','api:v1:algorithms:GET','api:v1:algorithms:GET',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:GET:registry:stats','API','api:v1:algorithms:GET:registry:stats','api:v1:algorithms:GET:registry:stats',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:stats';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:stats';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:stats';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:stats';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:GET:registry:{category}','API','api:v1:algorithms:GET:registry:{category}','api:v1:algorithms:GET:registry:{category}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:{category}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:{category}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:{category}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:registry:{category}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:GET:{id}','API','api:v1:algorithms:GET:{id}','api:v1:algorithms:GET:{id}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:GET:{id}:versions','API','api:v1:algorithms:GET:{id}:versions','api:v1:algorithms:GET:{id}:versions',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}:versions';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}:versions';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}:versions';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:GET:{id}:versions';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:health-check-all','API','api:v1:algorithms:POST:health-check-all','api:v1:algorithms:POST:health-check-all',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:health-check-all';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:health-check-all';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:register','API','api:v1:algorithms:POST:register','api:v1:algorithms:POST:register',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:register';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:register';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:register';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:registry:{id}:test','API','api:v1:algorithms:POST:registry:{id}:test','api:v1:algorithms:POST:registry:{id}:test',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:registry:{id}:test';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:registry:{id}:test';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:registry:{id}:test';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:{id}:health-check','API','api:v1:algorithms:POST:{id}:health-check','api:v1:algorithms:POST:{id}:health-check',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:health-check';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:health-check';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:health-check';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:{id}:status','API','api:v1:algorithms:POST:{id}:status','api:v1:algorithms:POST:{id}:status',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:status';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:status';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:POST:{id}:versions','API','api:v1:algorithms:POST:{id}:versions','api:v1:algorithms:POST:{id}:versions',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:versions';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:versions';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:POST:{id}:versions';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:algorithms:PUT:registry:{id}:status','API','api:v1:algorithms:PUT:registry:{id}:status','api:v1:algorithms:PUT:registry:{id}:status',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:algorithms:PUT:registry:{id}:status';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:algorithms:PUT:registry:{id}:status';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:api-keys:GET:tenant:{tenantId}','API','api:v1:api-keys:GET:tenant:{tenantId}','api:v1:api-keys:GET:tenant:{tenantId}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:api-keys:GET:tenant:{tenantId}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:api-keys:GET:tenant:{tenantId}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:assimilation:GET:gpr:uncertainty','API','api:v1:assimilation:GET:gpr:uncertainty','api:v1:assimilation:GET:gpr:uncertainty',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:assimilation:GET:gpr:uncertainty';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:assimilation:GET:gpr:uncertainty';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 4, id FROM sys_permission WHERE resource_key='api:v1:assimilation:GET:gpr:uncertainty';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:assimilation:POST:gpr-postprocess','API','api:v1:assimilation:POST:gpr-postprocess','api:v1:assimilation:POST:gpr-postprocess',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:assimilation:POST:gpr-postprocess';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:assimilation:POST:gpr-postprocess';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:auth:POST:reset-password','API','api:v1:auth:POST:reset-password','api:v1:auth:POST:reset-password',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:auth:POST:reset-password';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:auth:POST:reset-password';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:DELETE:{id}','API','api:v1:experiments:DELETE:{id}','api:v1:experiments:DELETE:{id}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:DELETE:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:DELETE:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:DELETE:{id}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:GET','API','api:v1:experiments:GET','api:v1:experiments:GET',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:GET:metrics:summary','API','api:v1:experiments:GET:metrics:summary','api:v1:experiments:GET:metrics:summary',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:metrics:summary';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:metrics:summary';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:metrics:summary';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:GET:{id}','API','api:v1:experiments:GET:{id}','api:v1:experiments:GET:{id}',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:GET:{id}:report','API','api:v1:experiments:GET:{id}:report','api:v1:experiments:GET:{id}:report',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:report';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:report';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:report';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:GET:{id}:snapshot','API','api:v1:experiments:GET:{id}:snapshot','api:v1:experiments:GET:{id}:snapshot',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:snapshot';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:snapshot';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:GET:{id}:snapshot';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:POST','API','api:v1:experiments:POST','api:v1:experiments:POST',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:POST:compare','API','api:v1:experiments:POST:compare','api:v1:experiments:POST:compare',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:compare';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:compare';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:compare';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:POST:{id}:restore','API','api:v1:experiments:POST:{id}:restore','api:v1:experiments:POST:{id}:restore',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:restore';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:restore';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:restore';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:experiments:POST:{id}:snapshot','API','api:v1:experiments:POST:{id}:snapshot','api:v1:experiments:POST:{id}:snapshot',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:snapshot';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:snapshot';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 5, id FROM sys_permission WHERE resource_key='api:v1:experiments:POST:{id}:snapshot';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:system:config:PUT:demo-mode','API','api:v1:system:config:PUT:demo-mode','api:v1:system:config:PUT:demo-mode',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:system:config:PUT:demo-mode';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:system:config:PUT:demo-mode';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:utm:GET:conflict-alerts','API','api:v1:utm:GET:conflict-alerts','api:v1:utm:GET:conflict-alerts',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:utm:GET:conflict-alerts';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:utm:GET:conflict-alerts';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 4, id FROM sys_permission WHERE resource_key='api:v1:utm:GET:conflict-alerts';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:utm:environment:GET:config','API','api:v1:utm:environment:GET:config','api:v1:utm:environment:GET:config',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:GET:config';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:GET:config';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 3, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:GET:config';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:utm:environment:POST:switch','API','api:v1:utm:environment:POST:switch','api:v1:utm:environment:POST:switch',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:POST:switch';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:POST:switch';

INSERT IGNORE INTO sys_permission (permission_name, resource_type, resource_key, permission_code, parent_id, sort_order) VALUES ('api:v1:utm:environment:POST:test-connection','API','api:v1:utm:environment:POST:test-connection','api:v1:utm:environment:POST:test-connection',0,100);
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 1, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:POST:test-connection';
INSERT IGNORE INTO sys_role_permission (role_id, permission_id) SELECT 2, id FROM sys_permission WHERE resource_key='api:v1:utm:environment:POST:test-connection';
