"""Utility functions for the FastAPI application"""

import logging
from datetime import UTC, datetime
from time import perf_counter

logger = logging.getLogger(__name__)


def curr_dttm() -> datetime:
    """Returns the current UTC datetime"""
    return datetime.now(UTC)


def curr_dttm_str() -> str:
    """Returns the current UTC datetime as a string in the format YYYY-MM-DD HH:MM:SS AM/PM TZ"""
    return curr_dttm().strftime("%Y-%m-%d %I:%M:%S %p %Z")


def dttm_to_str(dttm: datetime) -> str:
    """Convert a datetime object to a string in the format YYYY-MM-DD HH:MM:SS"""
    return dttm.strftime("%Y-%m-%d %H:%M:%S")


def get_elapsed_time():
    """Context manager to measure elapsed time of a code block"""
    start = perf_counter()
    try:
        yield
    finally:
        logger.info("Elapsed time: %.3f ms", (perf_counter() - start) * 1000)
