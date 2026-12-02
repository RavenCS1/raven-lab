"""Shared helpers for the HIL scripts: inventory loading and command execution."""
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
INVENTORY = Path(os.environ.get("RAVEN_INVENTORY", REPO / "hil" / "inventory.yaml"))


def load_inventory(path: Path = INVENTORY) -> dict:
    with open(path, encoding="utf-8") as f:
        inv = yaml.safe_load(f)
    if inv.get("version") != 1:
        raise SystemExit(f"{path}: unsupported inventory version {inv.get('version')!r}")
    return inv


def board(board_id: str, inv: dict | None = None) -> dict:
    inv = inv or load_inventory()
    try:
        return inv["boards"][board_id]
    except KeyError:
        known = ", ".join(inv.get("boards", {}))
        raise SystemExit(f"unknown board {board_id!r}; known: {known}") from None


def is_todo(value) -> bool:
    """True for unset inventory fields (None or anything still containing TODO)."""
    return value is None or "TODO" in str(value)


def run(cmd: list[str], dry_run: bool = False, **kw) -> subprocess.CompletedProcess | None:
    print("+", shlex.join(cmd), flush=True)
    if dry_run:
        return None
    return subprocess.run(cmd, check=True, **kw)
