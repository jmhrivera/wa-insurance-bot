from __future__ import annotations
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from datetime import datetime
from typing import Callable
from loguru import logger

scheduler = AsyncIOScheduler()

def schedule_once(run_at: datetime, func: Callable, *args, **kwargs):
    trigger = DateTrigger(run_date=run_at)
    job = scheduler.add_job(func, trigger, args=args, kwargs=kwargs, misfire_grace_time=60)
    logger.info(f"Scheduled job {job.id} at {run_at.isoformat()}")
    return job
