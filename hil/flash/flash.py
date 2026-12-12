#!/usr/bin/env python3
"""Flash a board from the HIL rack, using the tool and probe given in hil/inventory.yaml.

    flash.py nrf52840dk build/zephyr/zephyr.elf
    flash.py nucleo_f446re zephyr.hex --dry-run
    flash.py nrf5340dk_nrf7002ek zephyr.hex --fallback      # nrfutil / openocd instead of probe-rs
    flash.py nrf52840dk --recover                           # unlock (APPROTECT / RDP): erases everything
    flash.py tangnano20k build/hil-smoke.fs                 # FPGA bitstream through openFPGALoader

probe-rs picks the probe by VID:PID:SERIAL, so several boards of the same kind can stay plugged in.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab import board, is_todo, run  # noqa: E402


def probe_rs(cfg: dict, image: Path | None, recover: bool, dry: bool) -> None:
    f = cfg["flash"]
    base = ["--non-interactive", "--chip", f["chip"]]
    if not is_todo(f.get("probe")):
        base += ["--probe", f["probe"]]
    else:
        print("note: no probe selector in inventory.yaml, probe-rs uses the only connected probe", file=sys.stderr)
    under_reset = bool(f.get("connect_under_reset"))
    if under_reset:
        base += ["--connect-under-reset"]   # STM32 running Zephyr, see inventory.yaml

    def call(cmd: list[str]) -> None:
        # The first attach under reset after a board powers up times out: probe-rs sets the reset
        # catch before it enables halting debug (DHCSR.C_DEBUGEN, cleared only at power-on), so the
        # core doesn't stop. That failed attempt leaves C_DEBUGEN set, and the second one works.
        try:
            run(cmd, dry)
        except subprocess.CalledProcessError:
            if not under_reset:
                raise
            print("note: first attach under reset since power-up? trying once more", file=sys.stderr)
            run(cmd, dry)

    if recover:
        call(["probe-rs", "erase", *base, "--allow-erase-all"])
        return
    fmt = {".hex": ["--binary-format", "hex"], ".elf": [], "": []}.get(image.suffix.lower())
    if fmt is None:
        sys.exit(f"{image}: use an .elf or .hex image (a .bin would need a base address)")
    unlock = ["--allow-erase-all"] if f.get("allow_erase_all") else []   # nRF5340, see inventory.yaml
    call(["probe-rs", "download", *base, *unlock, *fmt, str(image)])
    if f.get("reset_after_download", True):
        call(["probe-rs", "reset", *base])


def nrfutil(cfg: dict, image: Path | None, recover: bool, dry: bool) -> None:
    sn = cfg["fallback"]["serial_number"]
    if is_todo(sn):
        sys.exit("fallback.serial_number is not set in inventory.yaml")
    if recover:
        run(["nrfutil", "device", "recover", "--serial-number", str(sn)], dry)
        return
    if image.suffix.lower() != ".hex":
        sys.exit("nrfutil needs a .hex image (Zephyr: build/zephyr/zephyr.hex or merged.hex)")
    run(["nrfutil", "device", "program", "--firmware", str(image), "--serial-number", str(sn),
         "--options", "chip_erase_mode=ERASE_RANGES_TOUCHED_BY_FIRMWARE"], dry)
    run(["nrfutil", "device", "reset", "--serial-number", str(sn)], dry)


def openocd(cfg: dict, image: Path | None, recover: bool, dry: bool) -> None:
    fb = cfg["fallback"]
    cmd = ["openocd"]
    for c in fb["config"]:
        cmd += ["-f", c]
    if not is_todo(fb.get("serial_number")):
        cmd += ["-c", f"adapter serial {fb['serial_number']}"]
    if recover:
        # read-out protection removal is family specific in OpenOCD; probe-rs handles it generically
        sys.exit("recover through OpenOCD is not scripted: use `flash.py <board> --recover` (probe-rs) "
                 "or STM32CubeProgrammer")
    cmd += ["-c", f"program {image} verify reset exit"]
    run(cmd, dry)


def openfpgaloader(cfg: dict, image: Path | None, recover: bool, dry: bool) -> None:
    f = cfg["flash"]
    if recover:
        sys.exit("nothing to recover on an FPGA: load a new bitstream")
    if image.suffix.lower() not in (".fs", ".bit", ".bin"):
        sys.exit(f"{image}: expected a bitstream (.fs for Gowin, .bit for Xilinx)")
    cmd = ["openFPGALoader", "-b", f["board"]]
    if not is_todo(f.get("serial")):
        cmd += ["--ftdi-serial", str(f["serial"])]
    if f.get("persist"):
        cmd += ["-f"]                                   # write the SPI flash instead of SRAM
    run([*cmd, str(image)], dry)


TOOLS = {"probe-rs": probe_rs, "nrfutil": nrfutil, "openocd": openocd, "openfpgaloader": openfpgaloader}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("board", help="board id from hil/inventory.yaml")
    ap.add_argument("image", nargs="?", type=Path, help=".elf / .hex (MCU) or .fs / .bit (FPGA)")
    ap.add_argument("--fallback", action="store_true", help="use the fallback tool from the inventory")
    ap.add_argument("--recover", action="store_true", help="full chip erase / unlock instead of flashing")
    ap.add_argument("--dry-run", action="store_true", help="print the commands only")
    a = ap.parse_args()

    cfg = board(a.board)
    if not a.recover:
        if a.image is None:
            ap.error("image is required unless --recover")
        if not a.dry_run and not a.image.is_file():
            sys.exit(f"{a.image}: no such file")
    if a.fallback and "fallback" not in cfg:
        sys.exit(f"{a.board} has no fallback flashing tool in inventory.yaml")
    tool = cfg["fallback"]["tool"] if a.fallback else cfg["flash"]["tool"]
    TOOLS[tool](cfg, a.image, a.recover, a.dry_run)


if __name__ == "__main__":
    main()
