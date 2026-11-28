package com.uav.utm.controller;

import com.uav.common.core.result.Result;
import com.uav.utm.dto.SubmitFlightPlanRequest;
import com.uav.utm.entity.FlightPlan;
import com.uav.utm.service.FlightPlanService;
import jakarta.validation.Valid;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/flight-plans")
public class FlightPlanController {

    private final FlightPlanService flightPlanService;

    public FlightPlanController(FlightPlanService flightPlanService) {
        this.flightPlanService = flightPlanService;
    }

    @PostMapping
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST') or hasAnyRole('ADMIN','OPERATOR')")
    public Result<FlightPlan> submitPlan(@Valid @RequestBody SubmitFlightPlanRequest request) {
        FlightPlan plan = new FlightPlan();
        plan.setUavId(request.getUavId());
        plan.setWaypointsJson(request.getWaypoints().toString());
        plan.setPlannedStartTime(request.getPlannedStartTime());
        plan.setPlannedEndTime(request.getPlannedEndTime());
        return Result.success(flightPlanService.submitPlan(plan));
    }

    @GetMapping("/{id}")
    @PreAuthorize("@perm.has('api:v1:flight-plans:GET:{id}') or hasAnyRole('ADMIN','OPERATOR','VIEWER','OBSERVER')")
    public Result<FlightPlan> getPlan(@PathVariable Long id) {
        return flightPlanService.getPlan(id)
                .map(Result::success)
                .orElse(Result.error(404, "Flight plan not found"));
    }

    @PostMapping("/{id}/approve")
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST:{id}:approve') or hasAnyRole('ADMIN','OPERATOR')")
    public Result<FlightPlan> approvePlan(@PathVariable Long id) {
        return Result.success(flightPlanService.approvePlan(id));
    }

    @PostMapping("/{id}/reject")
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST:{id}:approve') or hasAnyRole('ADMIN','OPERATOR')")
    public Result<FlightPlan> rejectPlan(@PathVariable Long id) {
        return Result.success(flightPlanService.rejectPlan(id));
    }

    @PostMapping("/{id}/start")
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST:{id}:reject') or hasAnyRole('ADMIN','OPERATOR')")
    public Result<FlightPlan> startFlight(@PathVariable Long id) {
        return Result.success(flightPlanService.startFlight(id));
    }

    @PostMapping("/{id}/complete")
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST:{id}:start') or hasAnyRole('ADMIN','OPERATOR')")
    public Result<FlightPlan> completeFlight(@PathVariable Long id) {
        return Result.success(flightPlanService.completeFlight(id));
    }

    @GetMapping
    @PreAuthorize("@perm.has('api:v1:flight-plans:POST:{id}:complete') or hasAnyRole('ADMIN','OPERATOR','VIEWER','OBSERVER')")
    public Result<List<FlightPlan>> listPlans() {
        return Result.success(flightPlanService.listPlans());
    }
}
