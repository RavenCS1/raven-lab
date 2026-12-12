"""pytest fixtures for the HIL rack.

    pytest hil/tests --board nucleo_f446re --image build/zephyr/zephyr.elf

Without --board every test is skipped, so `pytest` stays green on machines without hardware.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest

HIL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HIL))
from lab import board as board_cfg, is_todo, load_inventory  # noqa: E402


def pytest_addoption(parser):
    parser.addoption("--board", help="board id from hil/inventory.yaml")
    parser.addoption("--image", type=Path, help="firmware to flash before the tests (.elf/.hex)")
    parser.addoption("--no-power-cycle", action="store_true", help="don't toggle the hub port first")


@pytest.fixture(scope="session")
def board_id(request) -> str:
    bid = request.config.getoption("--board")
    if not bid:
        pytest.skip("no --board given (HIL tests need the rack)")
    return bid


@pytest.fixture(scope="session")
def board(board_id) -> dict:
    cfg = board_cfg(board_id, load_inventory())
    if cfg.get("on_rack") is False:
        pytest.skip(f"{board_id} is not on the rack (on_rack: false in inventory.yaml)")
    return cfg


@pytest.fixture(scope="session")
def flashed(request, board_id, board) -> dict:
    """Power-cycle (if a hub port is configured) and flash --image once per session."""
    inv = load_inventory()
    if board.get("hub_port") and not is_todo(inv["hub"]["location"]) and not request.config.getoption("--no-power-cycle"):
        subprocess.run([sys.executable, str(HIL / "power" / "power.py"), board_id, "cycle"], check=True)
        time.sleep(2.0)                                  # let the debugger enumerate again
    image = request.config.getoption("--image")
    if image:
        subprocess.run([sys.executable, str(HIL / "flash" / "flash.py"), board_id, str(image)], check=True)
    return board


@pytest.fixture
def uart(flashed):
    serial = pytest.importorskip("serial")
    dev = flashed.get("uart")
    if is_todo(dev):
        pytest.skip("no UART configured for this board in inventory.yaml")
    # USB CDC ports (dongle, re-enumerating debuggers) need a moment after a reset or power cycle
    deadline = time.monotonic() + 15.0
    while not Path(dev).exists() and time.monotonic() < deadline:
        time.sleep(0.25)
    if not Path(dev).exists():
        pytest.fail(f"{dev} did not appear within 15 s")
    with serial.Serial(dev, flashed.get("baud", 115200), timeout=0.2) as port:
        port.reset_input_buffer()
        yield port
