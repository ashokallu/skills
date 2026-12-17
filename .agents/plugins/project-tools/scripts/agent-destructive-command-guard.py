#!/usr/bin/env python3
"""Forward an AGY plugin hook payload to the workspace-owned guard."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any


def deny(reason: str) -> None:
    print(json.dumps({"decision": "deny", "reason": reason}, separators=(",", ":")))


def find_guard(payload: dict[str, Any]) -> Path | None:
    candidates: list[str] = []
    paths = payload.get("workspacePaths")
    if isinstance(paths, list):
        candidates.extend(path for path in paths if isinstance(path, str))
    for key in ("cwd", "workspaceRoot", "workspacePath"):
        value = payload.get(key)
        if isinstance(value, str):
            candidates.append(value)
    for key in (
        "AGY_WORKSPACE_ROOT",
        "GEMINI_PROJECT_DIR",
        "PROJECT_ROOT",
        "PWD",
        "OLDPWD",
    ):
        value = os.environ.get(key)
        if value:
            candidates.append(value)

    for candidate in candidates:
        base = Path(candidate).resolve()
        for directory in (base, *base.parents):
            guard = directory / "scripts/dev/agent-destructive-command-guard.py"
            if guard.is_file():
                return guard
    return None


def main() -> None:
    try:
        payload: Any = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError, ValueError):
        deny("malformed AGY hook payload was denied by the project command guard")
        return

    if not isinstance(payload, dict):
        deny("malformed AGY hook payload was denied by the project command guard")
        return

    guard = find_guard(payload)
    if guard is None:
        fields = ",".join(sorted(str(key) for key in payload))
        deny(
            "AGY hook payload without a workspace was denied by the project "
            f"command guard; available fields: {fields}"
        )
        return

    tool_call = payload.get("toolCall")
    tool_args = tool_call.get("args") if isinstance(tool_call, dict) else None
    command_cwd = (
        tool_args.get("cwd") or tool_args.get("Cwd")
        if isinstance(tool_args, dict)
        else None
    )
    if not payload.get("cwd") and not command_cwd:
        payload["cwd"] = str(guard.parents[2])

    try:
        result = subprocess.run(
            [sys.executable, str(guard), "--runtime", "agy"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            timeout=8,
        )
    except (OSError, subprocess.SubprocessError):
        deny("workspace command guard failed; shell command denied")
        return

    if result.returncode != 0 or not result.stdout.strip():
        deny("workspace command guard failed; shell command denied")
        return
    print(result.stdout, end="")


if __name__ == "__main__":
    main()
