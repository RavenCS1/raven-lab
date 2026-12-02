#!/usr/bin/env python3
"""Switch a board's USB port on the HIL hub (uhubctl).

    power.py nucleo_f446re cycle        # off, wait, on
    power.py nrf52840dk off
    power.py --all on

The Raspberry Pi 5's own USB ports are ganged (all switch together), so the boards hang off an
external hub with per-port power switching. hub.location and boards.<id>.hub_port come from
hil/inventory.yaml.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab import is_todo, load_inventory, run  # noqa: E402


def switch(location: str, port: int, action: str, delay: float, dry: bool) -> None:
    cmd = ["uhubctl", "-l", location, "-p", str(port), "-a", action]
    if action == "cycle":
        cmd += ["-d", str(delay)]
    run(cmd, dry)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("board", nargs="?", help="board id from hil/inventory.yaml")
    ap.add_argument("action", choices=["on", "off", "cycle"])
    ap.add_argument("--all", action="store_true", help="every board with a hub_port")
    ap.add_argument("--delay", type=float, default=2.0, help="off time for cycle [s]")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    inv = load_inventory()
    loc = inv["hub"]["location"]
    if is_todo(loc):
        sys.exit("hub.location is not set in hil/inventory.yaml (run `sudo uhubctl`)")
    if a.all:
        targets = [(k, b) for k, b in inv["boards"].items() if b.get("hub_port")]
    elif a.board:
        targets = [(a.board, inv["boards"][a.board])]
    else:
        ap.error("give a board id or --all")
    for _, b in targets:
        switch(loc, b["hub_port"], a.action, a.delay, a.dry_run)


if __name__ == "__main__":
    main()
