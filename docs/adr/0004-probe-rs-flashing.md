# ADR 0004: probe-rs as the single flashing tool on the HIL node

**Status:** proposed (confirm on the RPi 5) · **Date:** 2026-12-02

## Context
The boards have two kinds of on-board debuggers: SEGGER J-Link OB (Nordic DKs) and ST-LINK (ST boards).
Vendor tools (nrfutil + J-Link software, STM32CubeProgrammer) each cover only one family and are awkward
on an ARM64 Linux host.

## Decision
Use [probe-rs](https://probe.rs) for flashing and reset: one CLI for J-Link and ST-LINK, prebuilt for
aarch64 Linux, selects the probe by `VID:PID:serial`. `hil/flash/flash.py` keeps a fallback per board
(`nrfutil` / `openocd`) in `hil/inventory.yaml` for cases probe-rs can't handle.

## Consequences
- One place (`inventory.yaml`) holds chip names and probe serials.
- nRF5340: probe-rs flashes the application core; the network core image needs its own step.
- Locked nRF parts (APPROTECT) need a one-time `probe-rs erase --allow-erase-all`.
