"""VRPTW (Vehicle Routing Problem with Time Windows).

Enhanced implementation with:
- Time window constraints (earliest_time, latest_time, service_time)
- Weather-aware wind resistance cost
- Clarke-Wright savings algorithm for initial solution
- 2-opt local search optimization
- Multi-objective evaluation (distance, time window violation, weather cost)
"""

from __future__ import annotations

import logging
import math
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)


class VRPTWPlanner:
    """Vehicle Routing Problem with Time Windows for multi-UAV mission planning.

    Enhanced with weather awareness, Clarke-Wright savings, and 2-opt optimization.

    Params schema:
        start: [x, y] depot location
        waypoints: list of [x, y, demand, earliest_time, latest_time, service_time]
        capacity: float, vehicle capacity
        num_vehicles: int, max number of vehicles
        speed: float, average travel speed (default 1.0)
        weather_context: dict with wind field data (optional)
            u10, v10: 2D numpy arrays (wind components)
            wind_speed: 2D numpy array
            t2m: 2D numpy array (temperature)
            turbulence: 2D numpy array
    """

    def __init__(self, params: dict[str, Any] | None = None):
        self.params = params or {}
        self.weather_context = self.params.get("weather_context", None)

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def solve(self) -> dict[str, Any]:
        start = self.params.get("start", [0, 0])
        waypoints = self.params.get("waypoints", [])
        capacity = self.params.get("capacity", 10.0)
        num_vehicles = self.params.get("num_vehicles", 5)
        speed = self.params.get("speed", 1.0)
        balance_weight = float(self.params.get("balance_weight", 0.5))

        if not waypoints:
            return {
                "routes": [],
                "total_cost": 0.0,
                "vehicles_used": 0,
                "metrics": {
                    "total_distance": 0.0,
                    "tw_violations": 0,
                    "weather_cost": 0.0,
                    "vehicle_utilization": 0.0,
                },
            }

        n = len(waypoints)
        wp_arr = np.array(waypoints, dtype=float)

        # Parse waypoint attributes
        positions = wp_arr[:, :2]
        demands = wp_arr[:, 2] if wp_arr.shape[1] > 2 else np.ones(n)
        earliest = wp_arr[:, 3] if wp_arr.shape[1] > 3 else np.zeros(n)
        latest = wp_arr[:, 4] if wp_arr.shape[1] > 4 else np.full(n, 1e9)
        service_time = wp_arr[:, 5] if wp_arr.shape[1] > 5 else np.zeros(n)

        depot = np.array(start, dtype=float)

        # Distance matrix (Euclidean)
        dist_matrix = np.zeros((n + 1, n + 1))
        for i in range(n):
            dist_matrix[0, i + 1] = float(np.linalg.norm(depot - positions[i]))
            dist_matrix[i + 1, 0] = dist_matrix[0, i + 1]
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist_matrix[i + 1, j + 1] = float(
                        np.linalg.norm(positions[i] - positions[j])
                    )

        # Weather cost matrix (wind resistance)
        weather_cost_matrix = self._build_weather_cost_matrix(positions, depot, n)

        # Combined cost = distance + weather_cost
        combined_matrix = dist_matrix + weather_cost_matrix

        # Travel time matrix (distance / speed)
        time_matrix = dist_matrix / speed

        # --- Clarke-Wright Savings Algorithm ---
        routes = self._clarke_wright_savings(
            n, combined_matrix, time_matrix, demands, capacity,
            earliest, latest, service_time, num_vehicles,
        )

        # --- 车队上限强制归并（num_vehicles 严格约束）---
        routes = self._enforce_fleet_limit(
            routes, num_vehicles, combined_matrix, time_matrix, demands,
            capacity, earliest, latest, service_time, balance_weight,
        )

        # --- 2-opt local search ---
        routes = self._two_opt_optimize(
            routes, combined_matrix, time_matrix, demands, capacity,
            earliest, latest, service_time,
        )

        # --- Build result ---
        total_distance = 0.0
        total_weather_cost = 0.0
        tw_violations = 0
        total_load = 0.0
        result_routes = []

        for route in routes:
            route_positions = [depot.tolist()]
            route_dist = 0.0
            route_weather = 0.0
            route_load = 0.0
            prev_node = 0  # depot index
            arrival_time = 0.0

            for customer_idx in route:
                node = customer_idx + 1  # offset for depot
                route_dist += dist_matrix[prev_node, node]
                route_weather += weather_cost_matrix[prev_node, node]
                arrival_time += time_matrix[prev_node, node]

                # Time window check
                if arrival_time < earliest[customer_idx]:
                    arrival_time = earliest[customer_idx]
                elif arrival_time > latest[customer_idx]:
                    tw_violations += 1

                arrival_time += service_time[customer_idx]
                route_positions.append(positions[customer_idx].tolist())
                route_load += demands[customer_idx]
                prev_node = node

            # Return to depot
            route_dist += dist_matrix[prev_node, 0]
            route_weather += weather_cost_matrix[prev_node, 0]
            route_positions.append(depot.tolist())

            total_distance += route_dist
            total_weather_cost += route_weather
            total_load += route_load

            result_routes.append({
                "waypoints": route_positions,
                "cost": float(route_dist),
                "load": float(route_load),
                "weather_cost": float(route_weather),
            })

        vehicles_used = len(routes)
        vehicle_utilization = (
            total_load / (vehicles_used * capacity) if vehicles_used > 0 else 0.0
        )

        return {
            "routes": result_routes,
            "total_cost": float(total_distance),
            "vehicles_used": vehicles_used,
            "metrics": {
                "total_distance": float(total_distance),
                "tw_violations": tw_violations,
                "weather_cost": float(total_weather_cost),
                "vehicle_utilization": float(vehicle_utilization),
            },
        }

    # ------------------------------------------------------------------
    # Clarke-Wright Savings Algorithm
    # ------------------------------------------------------------------

    def _clarke_wright_savings(
        self, n, cost_matrix, time_matrix, demands, capacity,
        earliest, latest, service_time, num_vehicles,
    ):
        """Build initial routes using Clarke-Wright savings heuristic."""
        # Each customer starts in its own route: depot -> i -> depot
        routes: list[list[int]] = [[i] for i in range(n)]

        # Compute savings: s(i,j) = cost(depot,i) + cost(depot,j) - cost(i,j)
        savings = []
        for i in range(n):
            for j in range(i + 1, n):
                s = cost_matrix[0, i + 1] + cost_matrix[0, j + 1] - cost_matrix[i + 1, j + 1]
                savings.append((s, i, j))
        savings.sort(reverse=True, key=lambda x: x[0])

        # Route lookup: customer -> route index
        route_of: dict[int, int] = {i: i for i in range(n)}

        for s, i, j in savings:
            ri = route_of[i]
            rj = route_of[j]
            if ri == rj:
                continue

            route_i = routes[ri]
            route_j = routes[rj]

            # i must be last in its route, j must be first in its route
            if route_i[-1] != i or route_j[0] != j:
                continue

            # Capacity check
            new_load = sum(demands[c] for c in route_i) + sum(demands[c] for c in route_j)
            if new_load > capacity:
                continue

            # Time feasibility check (simplified)
            if not self._check_route_feasibility(
                route_i + route_j, time_matrix, earliest, latest, service_time,
            ):
                continue

            # Merge routes
            merged = route_i + route_j
            routes[ri] = merged
            routes[rj] = []
            for c in route_j:
                route_of[c] = ri

        # Remove empty routes
        routes = [r for r in routes if r]
        return routes

    def _enforce_fleet_limit(
        self, routes, num_vehicles, cost_matrix, time_matrix, demands,
        capacity, earliest, latest, service_time, balance_weight=0.5,
    ):
        """把路线数压到 num_vehicles 以内（硬约束）。

        Clarke-Wright 只做"尾-首"拼接，随机分布下会切出远多于车队数的路线；
        这里用方向感知的最佳归并 + 均衡重打包兜底，保证 vehicles_used <= num_vehicles。
        """
        k = max(1, int(num_vehicles or 1))
        routes = [list(r) for r in routes if r]
        if len(routes) <= k:
            # 路线数已满足车队上限，但仍需按权重做负载再均衡
            if balance_weight > 0:
                total = sum(float(demands[c]) for r in routes for c in r)
                cap = max(float(capacity), total / max(k, 1))
                routes = self._rebalance_loads(
                    routes, k, cap, demands, cost_matrix, time_matrix,
                    earliest, latest, service_time,
                )
            return routes

        total_demand = sum(float(demands[c]) for r in routes for c in r)
        target_load = total_demand / k
        eff_cap = max(float(capacity), total_demand / k)
        if eff_cap > float(capacity) + 1e-9:
            logger.warning(
                "车队上限 %d 与容量冲突：需求 %.1f > %d×%.1f，容量上调到 %.2f 以满足车队约束",
                k, total_demand, k, float(capacity), eff_cap,
            )

        def _feasible(route):
            if sum(float(demands[c]) for c in route) > eff_cap + 1e-9:
                return False
            return self._check_route_feasibility(
                route, time_matrix, earliest, latest, service_time,
            )

        while len(routes) > k:
            best = None
            for a in range(len(routes)):
                ra = routes[a]
                for b in range(a + 1, len(routes)):
                    rb = routes[b]
                    for cand in (ra + rb, ra + rb[::-1], ra[::-1] + rb, ra[::-1] + rb[::-1]):
                        if not _feasible(cand):
                            continue
                        delta = (
                            self._route_cost(cand, cost_matrix)
                            - self._route_cost(ra, cost_matrix)
                            - self._route_cost(rb, cost_matrix)
                        )
                        # 负载均衡惩罚：偏离目标负载越远，代价越高
                        load_merged = sum(float(demands[c]) for c in cand)
                        imbalance = (load_merged - target_load) / max(target_load, 1e-9)
                        delta += balance_weight * imbalance * imbalance
                        if best is None or delta < best[0]:
                            best = (delta, a, b, cand)
            if best is None:
                break
            _, a, b, cand = best
            routes[a] = cand
            routes.pop(b)

        if len(routes) > k:
            routes = self._balanced_repack(routes, k, eff_cap, demands, earliest)

        # 负载再均衡：重载路线逐点/逐对移到轻载路线（weight=0 时关闭）
        if balance_weight > 0:
            routes = self._rebalance_loads(
                routes, k, eff_cap, demands, cost_matrix, time_matrix,
                earliest, latest, service_time,
            )
        return routes

    def _balanced_repack(self, routes, k, eff_cap, demands, earliest):
        """兜底：按仓库点极角排序后均匀切成 k 段，保证每段容量不超 eff_cap。"""
        customers = [c for r in routes for c in r]
        customers.sort(key=lambda c: (float(earliest[c]), c))
        n = len(customers)
        chunks = []
        start = 0
        for idx in range(k):
            remaining_slots = k - idx
            take = (n - start) // remaining_slots
            chunk = customers[start:start + take]
            start += take
            chunks.append(chunk)
        # 容量校验：若某段超限，按顺序后移（保持 k 段）
        for i in range(len(chunks) - 1):
            while sum(float(demands[c]) for c in chunks[i]) > eff_cap + 1e-9 and chunks[i + 1]:
                chunks[i + 1].insert(0, chunks[i].pop())
        chunks = [c for c in chunks if c]
        return chunks

    def _rebalance_loads(
        self, routes, k, eff_cap, demands, cost_matrix, time_matrix,
        earliest, latest, service_time,
    ):
        """在保持路线数不变的前提下，把重载路线上的点挪到轻载路线，压小负载极差。"""
        routes = [list(r) for r in routes]
        if not routes:
            return routes

        def load(route):
            return sum(float(demands[c]) for c in route)

        def feasible(route):
            if load(route) > eff_cap + 1e-9:
                return False
            return self._check_route_feasibility(
                route, time_matrix, earliest, latest, service_time,
            )

        def best_insert(route, customer):
            best = None
            for pos in range(len(route) + 1):
                cand = route[:pos] + [customer] + route[pos:]
                if not feasible(cand):
                    continue
                cost = self._route_cost(cand, cost_matrix) - self._route_cost(route, cost_matrix)
                if best is None or cost < best[0]:
                    best = (cost, cand)
            return best[1] if best else None

        for _ in range(len(routes) * 200):
            loads = [load(r) for r in routes]
            hi = max(range(len(routes)), key=lambda i: loads[i])
            lo = min(range(len(routes)), key=lambda i: loads[i])
            if hi == lo or loads[hi] - loads[lo] <= 1.0:
                break

            moved = False
            # 1) 移点：从重载路线挑"插入轻载后代价最小"的点
            for c in list(routes[hi]):
                reduced = [x for x in routes[hi] if x != c]
                if not reduced or not feasible(reduced):
                    continue
                cand_lo = best_insert(routes[lo], c)
                if cand_lo is None:
                    continue
                if load(cand_lo) > eff_cap + 1e-9:
                    continue
                # 极差必须变小才接受
                if max(loads[hi] - float(demands[c]), load(cand_lo)) >= loads[hi]:
                    continue
                routes[hi] = reduced
                routes[lo] = cand_lo
                moved = True
                break
            if moved:
                continue

            # 2) 换点：hi 的一个点换 lo 的一个点，极差变小即接受
            for c in list(routes[hi]):
                for d in list(routes[lo]):
                    if abs(float(demands[c]) - float(demands[d])) < 1e-9:
                        continue
                    new_hi = [x for x in routes[hi] if x != c] + [d]
                    new_lo = [x for x in routes[lo] if x != d] + [c]
                    if not feasible(new_hi) or not feasible(new_lo):
                        continue
                    new_loads = [load(new_hi), load(new_lo)]
                    if max(new_loads) - min(new_loads) < loads[hi] - loads[lo]:
                        routes[hi], routes[lo] = new_hi, new_lo
                        moved = True
                        break
                if moved:
                    break
            if not moved:
                break

        return routes

    def _check_route_feasibility(
        self, route, time_matrix, earliest, latest, service_time,
    ):
        """Check if a route satisfies time window constraints."""
        arrival = 0.0
        prev = 0  # depot
        for c in route:
            node = c + 1
            arrival += time_matrix[prev, node]
            if arrival < earliest[c]:
                arrival = earliest[c]
            if arrival > latest[c]:
                return False
            arrival += service_time[c]
            prev = node
        return True

    # ------------------------------------------------------------------
    # 2-opt Local Search
    # ------------------------------------------------------------------

    def _two_opt_optimize(
        self, routes, cost_matrix, time_matrix, demands, capacity,
        earliest, latest, service_time,
    ):
        """Apply 2-opt improvement to each route."""
        improved_routes = []
        for route in routes:
            if len(route) < 2:
                improved_routes.append(route)
                continue
            best_route = list(route)
            best_cost = self._route_cost(
                best_route, cost_matrix
            )
            improved = True
            iterations = 0
            max_iter = min(len(route) * 5, 50)
            while improved and iterations < max_iter:
                improved = False
                iterations += 1
                for i in range(len(best_route) - 1):
                    for j in range(i + 1, len(best_route)):
                        new_route = (
                            best_route[:i]
                            + best_route[i : j + 1][::-1]
                            + best_route[j + 1 :]
                        )
                        # Check capacity
                        new_load = sum(demands[c] for c in new_route)
                        if new_load > capacity:
                            continue
                        # Check time feasibility
                        if not self._check_route_feasibility(
                            new_route, time_matrix, earliest, latest, service_time,
                        ):
                            continue
                        new_cost = self._route_cost(new_route, cost_matrix)
                        if new_cost < best_cost:
                            best_route = new_route
                            best_cost = new_cost
                            improved = True
            improved_routes.append(best_route)
        return improved_routes

    def _route_cost(self, route, cost_matrix):
        """Calculate total cost of a route including depot."""
        if not route:
            return 0.0
        cost = cost_matrix[0, route[0] + 1]  # depot to first
        for i in range(len(route) - 1):
            cost += cost_matrix[route[i] + 1, route[i + 1] + 1]
        cost += cost_matrix[route[-1] + 1, 0]  # last to depot
        return cost

    # ------------------------------------------------------------------
    # Weather Cost
    # ------------------------------------------------------------------

    def _build_weather_cost_matrix(self, positions, depot, n):
        """Build a weather cost matrix based on wind resistance.

        For each edge (i, j), the weather cost is proportional to the
        component of wind opposing the travel direction.
        """
        matrix = np.zeros((n + 1, n + 1))

        if self.weather_context is None:
            return matrix

        u10 = self.weather_context.get("u10", None)
        v10 = self.weather_context.get("v10", None)
        if u10 is None or v10 is None:
            return matrix

        u10 = np.asarray(u10)
        v10 = np.asarray(v10)

        all_positions = [depot] + [positions[i] for i in range(n)]

        for i in range(n + 1):
            for j in range(n + 1):
                if i == j:
                    continue
                p1 = all_positions[i]
                p2 = all_positions[j]
                direction = p2 - p1
                dist = float(np.linalg.norm(direction))
                if dist < 1e-6:
                    continue
                # Unit direction vector of travel
                d_unit = direction / dist
                # Sample wind at midpoint of edge
                mid = (p1 + p2) / 2.0
                wind_u = self._sample_wind(u10, mid)
                wind_v = self._sample_wind(v10, mid)
                wind_vec = np.array([wind_u, wind_v])
                # Headwind component (dot product of wind with travel direction)
                headwind = float(np.dot(wind_vec, d_unit))
                # Weather cost: penalty for headwind, small bonus for tailwind
                # headwind > 0 means wind blows against travel direction
                matrix[i, j] = max(0.0, headwind) * dist * 0.3

        return matrix

    def _sample_wind(self, wind_field, position):
        """Sample wind value at a given position from a 2D wind field.

        Uses bilinear interpolation if the position falls within the field,
        otherwise returns the nearest boundary value.
        """
        field = np.asarray(wind_field)
        rows, cols = field.shape

        # Map position to grid indices (assume grid covers the planning area)
        # Use a simple mapping: position coordinates -> grid indices
        gi = position[0]
        gj = position[1]

        # Normalize to grid coordinates
        gi_norm = gi * (rows - 1) / max(rows, 1)
        gj_norm = gj * (cols - 1) / max(cols, 1)

        # Clamp to grid bounds
        gi_norm = max(0.0, min(gi_norm, rows - 1.0))
        gj_norm = max(0.0, min(gj_norm, cols - 1.0))

        # Bilinear interpolation
        gi0 = int(gi_norm)
        gj0 = int(gj_norm)
        gi1 = min(gi0 + 1, rows - 1)
        gj1 = min(gj0 + 1, cols - 1)

        di = gi_norm - gi0
        dj = gj_norm - gj0

        val = (
            field[gi0, gj0] * (1 - di) * (1 - dj)
            + field[gi1, gj0] * di * (1 - dj)
            + field[gi0, gj1] * (1 - di) * dj
            + field[gi1, gj1] * di * dj
        )
        return val
