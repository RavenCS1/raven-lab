"""Smoke test for firmware/hil-smoke (Zephyr) and fpga/hil-smoke (Tang Nano 20K): the board boots
and prints the same banner every second."""
from __future__ import annotations

import re
import time

BANNER = re.compile(r"raven-lab hil-smoke board=(?P<board>\S+) tick=(?P<tick>\d+)")


def read_banners(port, timeout: float, count: int) -> list[re.Match]:
    found, deadline = [], time.monotonic() + timeout
    while time.monotonic() < deadline and len(found) < count:
        line = port.readline().decode(errors="replace").strip()
        if line:
            print(line)
        m = BANNER.search(line)
        if m:
            found.append(m)
    return found


def test_banner_names_the_right_board(uart, board):
    banners = read_banners(uart, timeout=10.0, count=1)
    assert banners, "no hil-smoke banner on the UART within 10 s"
    # CONFIG_BOARD_TARGET is fully qualified (e.g. stm32f3_disco/stm32f303xc), the inventory may be shorter
    got, want = banners[0]["board"], board.get("banner_board") or board["zephyr_board"]
    assert got == want or got.startswith(want + "/"), f"banner says {got!r}, inventory expects {want!r}"


def test_firmware_keeps_running(uart):
    banners = read_banners(uart, timeout=6.0, count=3)
    assert len(banners) >= 3, f"expected 3 banners in 6 s, got {len(banners)}"
    ticks = [int(m["tick"]) for m in banners]
    assert ticks == sorted(ticks) and len(set(ticks)) == len(ticks), f"ticks not increasing: {ticks}"
