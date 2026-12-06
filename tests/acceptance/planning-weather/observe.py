"""Test-only tap: record Kafka input as received by the real scheduler."""
import hashlib
import json

from app.core.scheduler import TaskScheduler
from app.main import app

submit = TaskScheduler.submit


async def observed_submit(self, algorithm_id, params, **kwargs):
    def digest(value):
        if value is None:
            return None
        canonical = json.dumps(value, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode()).hexdigest()

    print("ACCEPTANCE_INPUT " + json.dumps({
        "task_id": kwargs.get("task_id"), "algorithm_id": algorithm_id,
        "start": params.get("start"), "goal": params.get("goal"),
        "end": params.get("end"),
        "weather_hash": digest(params.get("weather_context")),
        "nested_weather_hash": digest((params.get("constraints") or {}).get("weather_context")),
    }), flush=True)
    return await submit(self, algorithm_id, params, **kwargs)


TaskScheduler.submit = observed_submit
