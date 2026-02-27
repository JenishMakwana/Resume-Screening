"""
api/dependencies.py
────────────────────
Shared FastAPI dependencies.
Handles safe temporary file creation and cleanup for uploaded resumes.
"""

import os
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import UploadFile


async def save_upload_to_temp(file: UploadFile) -> str:
    """
    Saves an uploaded file to a temp path and returns the path.
    Caller is responsible for deleting the file after use.

    Usage:
        tmp_path = await save_upload_to_temp(file)
        try:
            ...process...
        finally:
            os.remove(tmp_path)
    """
    suffix = Path(file.filename).suffix or ".pdf"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        content = await file.read()
        tmp.write(content)
        return tmp.name
