"""Kafka consumer for algorithm tasks (Java planning-api -> engine).

Message format (topic uav.algorithm.tasks, snake_case):
{
  "task_id": "uuid",
  "algorithm_id": "VRPTW",
  "params": {...},
  "timestamp": "ISO-8601",
  "priority": 0,
  "callback_topic": "uav.algorithm.results"
}
"""

from __future__ import annotations

import json
import logging
from typing import Any, Awaitable, Callable, Optional

from aiokafka import AIOKafkaConsumer

logger = logging.getLogger(__name__)

SubmitHandler = Callable[[dict[str, Any]], Awaitable[None]]


class KafkaTaskConsumer:
    """Consume algorithm task messages and hand them to the scheduler."""

    def __init__(
        self,
        bootstrap_servers: str = "localhost:9092",
        topic: str = "uav.algorithm.tasks",
        group_id: str = "algorithm-engine-tasks",
    ) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._topic = topic
        self._group_id = group_id
        self._consumer: Optional[AIOKafkaConsumer] = None
        self._handler: Optional[SubmitHandler] = None

    def on_task(self, handler: SubmitHandler) -> None:
        self._handler = handler

    async def start(self) -> None:
        consumer = AIOKafkaConsumer(
            self._topic,
            bootstrap_servers=self._bootstrap_servers,
            group_id=self._group_id,
            value_deserializer=lambda v: json.loads(v.decode("utf-8")),
            auto_offset_reset="latest",
        )
        await consumer.start()
        self._consumer = consumer
        logger.info(
            "KafkaTaskConsumer started (servers=%s, topic=%s, group=%s)",
            self._bootstrap_servers,
            self._topic,
            self._group_id,
        )

    async def stop(self) -> None:
        if self._consumer:
            await self._consumer.stop()
            self._consumer = None
            logger.info("KafkaTaskConsumer stopped")

    async def consume(self) -> None:
        if self._consumer is None:
            raise RuntimeError("Consumer not started. Call start() first.")
        if self._handler is None:
            raise RuntimeError("No task handler registered")
        async for message in self._consumer:
            data = message.value
            if not isinstance(data, dict):
                logger.warning("Ignoring non-dict task message: %r", data)
                continue
            try:
                await self._handler(data)
            except Exception:  # noqa: BLE001
                logger.exception("Failed to submit task %s", data.get("task_id"))
