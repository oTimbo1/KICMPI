"""Translated-markdown dataset store — one .md file per ingested file.

After every source type (PDF/image/text/audio/video) is converted to the
canonical KicMPi Markdown, the **full pre-chunking document** is saved to a
host-visible folder. This is the feature side of the supervised
classification/tagging dataset: tagged files ↔ their complete translated
Markdown. Layout (per ingestion):

    {TRANSLATED_DIR}/{hh-mm_dd-mm-yy}/{original filename with .md}.md

In Docker, ``TRANSLATED_DIR`` (default ``/data/translated``) is bind-mounted
to ``webapp/data/`` on the host (see docker-compose.yml), so the files are
directly accessible outside the container. The timestamp folder is named in
``TRANSLATED_TZ`` (default Europe/Amsterdam) at the moment the Markdown is
saved — an invalid timezone falls back to UTC with a warning instead of
failing a long-running ingestion at the last step. Re-uploading the same
filename within the same minute overwrites the copy.

The job manifest records the relative path (``markdown_file``) so the
dataset builder can map document → file, and job deletion removes it again
(``remove_markdown_copy``).
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from ..config import env

#: Folder-name format: hour-minute_day-month-year (e.g. 16-45_09-12-26).
_FOLDER_FORMAT = "%H-%M_%d-%m-%y"


def _timestamp_folder() -> str:
    """Current local time in ``TRANSLATED_TZ`` as the folder name."""
    try:
        tz: ZoneInfo = ZoneInfo(env.translated_tz)
    except Exception as e:  # bad TRANSLATED_TZ — never fail the ingestion over it
        print(f"dataset: invalid TRANSLATED_TZ {env.translated_tz!r} ({e}) — using UTC",
              file=sys.stderr)
        tz = ZoneInfo("UTC")
    return datetime.now(tz).strftime(_FOLDER_FORMAT)


def save_markdown_copy(markdown: str, filename: str) -> str:
    """Save the full canonical Markdown as a dataset file.

    ``filename`` keeps its original name (dots included) with the extension
    swapped for ``.md``. Returns the path **relative to** ``TRANSLATED_DIR``
    (stored in the job manifest as ``markdown_file``).

    Raises on I/O failure — a dataset copy that silently did not happen must
    fail the ingestion honestly (the job then errors and the isolated
    chunks are discarded, like every other pipeline failure).
    """
    out_dir = Path(env.translated_dir) / _timestamp_folder()
    out_dir.mkdir(parents=True, exist_ok=True)
    md_name = Path(filename).with_suffix(".md").name
    (out_dir / md_name).write_text(markdown, encoding="utf-8")
    return f"{out_dir.name}/{md_name}"


def remove_markdown_copy(entry: dict[str, Any]) -> None:
    """Delete the dataset .md recorded in a job entry (best effort).

    Also removes the timestamp folder when it becomes empty. Never raises —
    cleanup must not block job deletion.
    """
    rel = entry.get("markdown_file")
    if not rel:
        return
    try:
        root = Path(env.translated_dir).resolve()
        target = (root / rel).resolve()
        if not target.is_relative_to(root):  # sanity: never touch anything else
            return
        target.unlink(missing_ok=True)
        target.parent.rmdir()  # only succeeds when the folder is empty
    except OSError:
        pass