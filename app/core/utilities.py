"""Utility functions for the FastAPI application"""

import logging
from datetime import UTC, datetime
from time import perf_counter

logger = logging.getLogger(__name__)


def curr_dttm() -> datetime:
    return datetime.now(UTC)


def curr_dttm_str() -> str:
    return curr_dttm().strftime("%Y-%m-%d %I:%M:%S %p %Z")


def get_elapsed_time():
    start = perf_counter()
    try:
        yield
    finally:
        logger.info("Elapsed time: %.3f ms", (perf_counter() - start) * 1000)
