#!/bin/bash
# ============================================================
# UAV Platform V2 - 部署脚本 (Bash)
# ============================================================
# 用法:
#   ./scripts/deploy.sh              # 构建并启动所有服务
#   ./scripts/deploy.sh --build-only # 仅构建镜像
#   ./scripts/deploy.sh --push       # 构建并推送到镜像仓库
#   ./scripts/deploy.sh --down       # 停止所有服务
#   ./scripts/deploy.sh --clean      # 停止并清除所有容器和镜像
# ============================================================

set -euo pipefail

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_FILE="$PROJECT_DIR/docker-compose.yml"
# 本地镜像名必须与 docker-compose 默认一致：<project>-<service>
COMPOSE_PROJECT="${COMPOSE_PROJECT:-uav-platform-v2}"
IMAGE_TAG="${IMAGE_TAG:-latest}"
# --push 时使用的远端仓库前缀（不改变本地 compose 使用的镜像名）
PUSH_REGISTRY="${PUSH_REGISTRY:-ghcr.io/uav-platform}"

# 兼容 .env 中 DB_* 命名；避免 seed/补丁阶段密码为空导致 "应用失败或已应用"
export MYSQL_ROOT_PASSWORD="${MYSQL_ROOT_PASSWORD:-${DB_ROOT_PASSWORD:-}}"
export MYSQL_PASSWORD="${MYSQL_PASSWORD:-${DB_PASSWORD:-}}"

local_image() {
    echo "${COMPOSE_PROJECT}-$1:${IMAGE_TAG}"
}

# 服务列表
JAVA_SERVICES=(
    "api-gateway"
    "platform-api"
    "weather-api"
    "assimilation-api"
    "risk-api"
    "observation-api"
    "planning-api"
    "utm-api"
)
PYTHON_SERVICES=(
    "algorithm-engine"
)
ALL_SERVICES=("${JAVA_SERVICES[@]}" "${PYTHON_SERVICES[@]}" "console")

# ============================================================
# 工具函数
# ============================================================
log_info() {
    echo -e "${BLUE}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $(date '+%Y-%m-%d %H:%M:%S') $1"
}

# ============================================================
# 构建函数
# ============================================================
build_java_services() {
    log_info "开始构建 Java 微服务..."
    cd "$PROJECT_DIR"

    # Maven 打包
    log_info "执行 Maven 打包..."
    mvn package -DskipTests -q

    for service in "${JAVA_SERVICES[@]}"; do
        log_info "构建镜像: $(local_image "$service")"

        if [ "$service" = "api-gateway" ]; then
            # 使用预构建 jar（避免构建镜像内 Maven 缺失/网络问题）
            docker build -t "$(local_image "$service")" \
                -f gateway/Dockerfile.simple .
        else
            docker build -t "$(local_image "$service")" \
                -f Dockerfile.jre . \
                --build-arg JAR_FILE="services/$service/target/$service-2.0.0.jar" \
                --build-arg SERVICE_NAME="$service"
        fi

        log_success "镜像构建完成: $(local_image "$service")"
    done
}

build_python_services() {
    log_info "开始构建 Python 服务..."
    cd "$PROJECT_DIR"

    for service in "${PYTHON_SERVICES[@]}"; do
        log_info "构建镜像: $(local_image "$service")"
        docker build -t "$(local_image "$service")" \
            -f python/$service/Dockerfile python/$service/
        log_success "镜像构建完成: $(local_image "$service")"
    done
}

build_frontend() {
    log_info "开始构建前端控制台..."
    cd "$PROJECT_DIR"
    docker build -t "$(local_image console)" \
        -f console/Dockerfile console/
    log_success "镜像构建完成: $(local_image console)"
}

build_all() {
    log_info "========== 开始构建所有 Docker 镜像 =========="
    build_java_services
    build_python_services
    build_frontend
    log_success "========== 所有镜像构建完成 =========="
}

# ============================================================
# 推送函数
# ============================================================
push_images() {
    log_info "========== 开始推送镜像到仓库 =========="
    for service in "${ALL_SERVICES[@]}"; do
        local src; src="$(local_image "$service")"
        local dst="$PUSH_REGISTRY/$service:$IMAGE_TAG"
        log_info "推送镜像: $src -> $dst"
        docker tag "$src" "$dst" && docker push "$dst" || log_warn "推送失败: $service"
    done
    log_success "========== 镜像推送完成 =========="
}

# ============================================================
# 部署函数
# ============================================================
deploy() {
    log_info "========== 开始部署 UAV Platform V2 =========="
    cd "$PROJECT_DIR"

    # 启动基础设施
    log_info "启动基础设施服务 (MySQL, Redis, Nacos, Kafka)..."
    docker compose -f "$COMPOSE_FILE" up -d mysql redis zookeeper kafka nacos

    # 等待基础设施就绪
    log_info "等待基础设施服务就绪..."
    wait_for_service "uav-mysql" 60

    # 2026-11-28: 应用 RBAC 列差异补丁（幂等；重复列错误忽略）
    log_info "应用 RBAC 补丁 (patch-20261128-rbac.sql)..."
    docker exec -i uav-mysql mysql --force -uroot -p"${MYSQL_ROOT_PASSWORD:-}" uav_platform < "$SCRIPT_DIR/patch-20261128-rbac.sql" 2>/dev/null || \
        log_warn "RBAC 补丁应用失败或已应用（可忽略重复列错误）"

    # 2026-11-29 P6-5 阶段4：按注解角色补全端点授权（幂等）
    log_info "应用端点授权 seed..."
    docker exec -i uav-mysql mysql --force -uroot -p"${MYSQL_ROOT_PASSWORD:-}" uav_platform < "$SCRIPT_DIR/seed-rbac-endpoint-grants.sql" 2>/dev/null || \
        log_warn "端点授权 seed 应用失败或已应用"

    # 2026-11-29 P6-5 阶段3：补齐端点权限键（幂等）
    log_info "应用阶段3权限键 seed..."
    docker exec -i uav-mysql mysql --force -uroot -p"${MYSQL_ROOT_PASSWORD:-}" uav_platform < "$SCRIPT_DIR/seed-rbac-phase3-perms.sql" 2>/dev/null || \
        log_warn "阶段3权限 seed 应用失败或已应用"

    # 2026-11-29 P6-5：OBSERVER 只读权限 seed（按 resource_key，幂等）
    log_info "应用 OBSERVER 权限 seed..."
    docker exec -i uav-mysql mysql --force -uroot -p"${MYSQL_ROOT_PASSWORD:-}" uav_platform < "$SCRIPT_DIR/seed-observer-perms.sql" 2>/dev/null || \
        log_warn "OBSERVER 权限 seed 应用失败或已应用"

    wait_for_service "uav-redis" 30
    wait_for_service "uav-nacos" 60

    # 启动业务服务
    log_info "启动业务微服务..."
    docker compose -f "$COMPOSE_FILE" up -d \
        api-gateway \
        platform-api \
        weather-api \
        assimilation-api \
        risk-api \
        observation-api \
        planning-api \
        utm-api \
        algorithm-engine \
        console

    # 等待所有服务就绪
    log_info "等待所有服务就绪..."
    local services=(
        "uav-gateway"
        "uav-platform-api"
        "uav-weather-api"
        "uav-assimilation-api"
        "uav-risk-api"
        "uav-observation-api"
        "uav-planning-api"
        "uav-utm-api"
        "uav-algorithm-engine"
        "uav-console"
    )

    for service in "${services[@]}"; do
        wait_for_service "$service" 120 || log_warn "服务 $service 启动超时"
    done

    # 2026-11-29: gateway 重建后必须刷新 console，否则 nginx 缓存旧网关 IP（登录 502）
    log_info "刷新前端控制台（刷新 nginx 上游 DNS 缓存）..."
    docker compose -f "$COMPOSE_FILE" up -d --no-deps --force-recreate console
    wait_for_service "uav-console" 60 || log_warn "console 启动超时"

    # 2026-11-29 P6-5: 部署时拒绝默认凭据（admin/admin123）
    log_info "检查默认管理员凭据..."
    DEFAULT_LOGIN=$(curl -s -X POST http://localhost:3002/api/v1/auth/login \
        -H "Content-Type: application/json" \
        -d '{"username":"admin","password":"admin123"}' || true)
    if echo "$DEFAULT_LOGIN" | grep -q '"success":true'; then
        if [ "${ALLOW_DEFAULT_ADMIN:-0}" = "1" ]; then
            log_warn "检测到默认凭据，但 ALLOW_DEFAULT_ADMIN=1 允许本次部署"
        else
            log_error "检测到默认凭据 admin/admin123，拒绝部署；请先轮换密码或显式设置 ALLOW_DEFAULT_ADMIN=1"
            exit 1
        fi
    else
        log_success "默认管理员凭据已禁用"
    fi

    # 显示服务状态
    show_status

    log_success "========== UAV Platform V2 部署完成 =========="
    echo ""
    echo "服务访问地址:"
    echo "  - API 网关:    http://localhost:8258"
    echo "  - 前端控制台:  http://localhost:3002"
    echo "  - Nacos 控制台: http://localhost:8950/nacos"
    echo "  - Grafana:      http://localhost:3001"
    echo "  - Prometheus:   http://localhost:19091"
}

# ============================================================
# 健康检查
# ============================================================
wait_for_service() {
    local container_name=$1
    local timeout=${2:-60}
    local elapsed=0

    while [ $elapsed -lt $timeout ]; do
        local status
        status=$(docker inspect --format='{{.State.Health.Status}}' "$container_name" 2>/dev/null || echo "not found")

        if [ "$status" = "healthy" ]; then
            log_success "$container_name is healthy"
            return 0
        elif [ "$status" = "unhealthy" ]; then
            log_error "$container_name is unhealthy"
            return 1
        fi

        sleep 5
        elapsed=$((elapsed + 5))
    done

    log_warn "$container_name health check timed out after ${timeout}s"
    return 1
}

# ============================================================
# 状态显示
# ============================================================
show_status() {
    echo ""
    echo "============================================================"
    echo "  UAV Platform V2 - 服务状态"
    echo "============================================================"
    docker compose -f "$COMPOSE_FILE" ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"
    echo "============================================================"
}

# ============================================================
# 主逻辑
# ============================================================
case "${1:-}" in
    --build-only)
        build_all
        ;;
    --push)
        build_all
        push_images
        ;;
    --down)
        log_info "停止所有服务..."
        docker compose -f "$COMPOSE_FILE" down
        log_success "所有服务已停止"
        ;;
    --clean)
        log_info "停止并清除所有容器、网络和镜像..."
        docker compose -f "$COMPOSE_FILE" down --volumes --rmi local
        log_success "清理完成"
        ;;
    --status)
        show_status
        ;;
    *)
        # 2026-11-29: 支持 SKIP_BUILD=1 复用已有镜像（镜像构建失败的离线环境）
        if [ "${SKIP_BUILD:-0}" = "1" ]; then
            log_warn "SKIP_BUILD=1，跳过镜像构建，直接部署已有镜像"
        else
            build_all
        fi
        deploy
        ;;
esac

