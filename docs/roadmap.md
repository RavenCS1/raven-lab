# Roadmap

## Phase 0: enclosures ✅

- [x] Parametric generator, data taken from the manufacturers' production files
- [x] nRF52840 DK, nRF5340 DK + nRF7002 EK, STM32F3DISCOVERY, NUCLEO-F446RE
- [x] Snap-fit panel, lid detents, snap-in button caps, raven inlays
- [x] v10 STM panels (ribs, continuous bottom strip)
- [ ] Final prints in PETG, ravens glued
- [ ] Photos in `enclosures/photos/`

## Phase 1: HIL controller

- [ ] Raspberry Pi 5 8 GB: Raspberry Pi OS Lite 64-bit, SSH key, hostname `raven-hil-01`
- [ ] Ansible: `infra/ansible/playbooks/hil-node.yml`
- [ ] USB hub with per-port power switching (check it against the uhubctl compatibility list)
- [ ] Fill in probe serials and UART paths in `hil/inventory.yaml` (`probe-rs list`, `ls /dev/serial/by-id`)
- [ ] udev rules → stable `/dev/raven/<board>-uart`
- [ ] Manual check: `python hil/flash/flash.py <board> <elf>` for every board
- [ ] GitHub self-hosted runner with labels `hil, arm64`

## Phase 2: HIL in CI

- [ ] `firmware.yml` builds `hil-smoke` for all four boards (hosted runner)
- [ ] `hil.yml` flashes and runs `pytest hil/tests` on the RPi 5
- [ ] JUnit report + UART logs as artifacts
- [ ] Power-cycle and probe recovery (nRF APPROTECT, ST read-out protection) as fixtures
- [ ] Second test app: GPIO loopback / UART echo between boards

## Phase 3: Yocto

- [ ] Choose the Yocto target board (RPi 5 / CM5 first; maybe an i.MX or STM32MP1 board later)
- [ ] Build host (or WSL2 to start) with persistent `DL_DIR` / `SSTATE_DIR`
- [ ] `kas build yocto/kas/rpi5.yml` → `raven-image` boots, serial console shows the banner
- [ ] Self-hosted runner `yocto`, `yocto.yml` manual → nightly
- [ ] SD mux (usbsdmux or SDWire) **or** network boot for remote flashing
- [ ] Test on target: boot, login over serial, `uname -r`, network up

## Phase 4: nice to have

- [ ] Enclosure for the RPi 5 and the Yocto board in the same raven style
- [ ] Rack / pegboard mount for all enclosures
- [ ] Current measurement (nRF PPK2) in HIL tests
- [ ] sstate mirror served to the dev machines
- [ ] Dashboard with the latest HIL results per board
