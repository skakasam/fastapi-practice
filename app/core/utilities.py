"""Utility functions for the FastAPI application"""

import logging
from datetime import datetime, timedelta, timezone
from time import perf_counter

logger = logging.getLogger(__name__)


def curr_dttm() -> str:
    return datetime.now(timezone(timedelta(hours=-5), "EST")).strftime(
        "%Y-%m-%d %I:%M:%S %p %z"
    )


def get_elapsed_time():
    start = perf_counter()
    try:
        yield
    finally:
        logger.info("Elapsed time: %.3f ms", (perf_counter() - start) * 1000)
