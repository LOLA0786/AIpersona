"""Serve the built client alongside the API, with no cross-origin requests."""

from pathlib import Path

from fastapi.staticfiles import StaticFiles

from .api import app

app.mount(
    "/", StaticFiles(directory=Path(__file__).resolve().parents[1] / "dist", html=True)
)
