"""Command-line entry points for running the application."""

import os

import uvicorn


def run_dev() -> None:
    os.environ.setdefault("APP_ENV", "local")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
