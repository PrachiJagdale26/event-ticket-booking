"""Serve the built single-page app from the same origin as the API.

Real files (JS, CSS, images) are returned as-is; any other non-API path
returns index.html so React Router can handle routes like /bookings.
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse


def mount_frontend(app: FastAPI, dist_dir: str | None) -> None:
    if not dist_dir:
        return
    root = Path(dist_dir).resolve()
    index = root / "index.html"
    if not index.is_file():
        return

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str):
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")
        candidate = (root / path).resolve()
        # Only serve files that really live inside the build folder.
        if path and candidate.is_file() and candidate.is_relative_to(root):
            return FileResponse(candidate)
        return FileResponse(index)
