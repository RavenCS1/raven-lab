# Roadmap

## Phase 0: enclosures ✅

- [x] Parametric generator, data taken from the manufacturers' production files
- [x] nRF52840 DK, nRF5340 DK + nRF7002 EK, nRF54L15 DK, STM32F3DISCOVERY, NUCLEO-F446RE
- [x] Snap-fit panel, lid detents, snap-in button caps, raven inlays
- [x] v10 STM panels (ribs, continuous bottom strip)
- [x] v11: nRF54L15 DK enclosure (from the PCA10156 production files)
- [ ] Print the nRF54L15 DK enclosure
- [x] v12: Power Profiler Kit II enclosure (vented)
- [ ] Print the PPK II enclosure
- [x] v13: transport lids for every enclosure (fit the frames already printed)
- [ ] Print the lid fit test, then the lids
- [ ] Final prints in PETG, ravens glued
- [ ] Photos in `enclosures/photos/`

## Phase 0.5: more boards ✅ (files) / 🟡 (rig)

- [x] nRF52840 Dongle: inventory, Zephyr `hil-smoke` (bare, USB CDC ACM console), flashing over SWD
- [x] Tang Nano 20K: `fpga/hil-smoke` (simulated, builds), openFPGALoader flashing, `fpga.yml`
- [ ] SWD wires on the dongle's pads + a probe that follows target voltage
- [ ] Reprint `stm_petg_reprint_A1.3mf` in PLA, same colour as the rest
- [ ] Print `nrf54_ppk2_A1.3mf` (PLA) + `ravens_nrf54_ppk2_A1.3mf` (silver), Ø8 mm feet
- [x] v15: FRDM-IMX8MPLUS enclosure (from NXP's STEP, Gerber, IPC-356 and BOM)
- [ ] When the board arrives: check the 11 mm pillars, then print the four FRDM-IMX8MPLUS plates

## Phase 1: HIL controller

- [x] Raspberry Pi 5 8 GB: Raspberry Pi OS 64-bit (with desktop, so it doubles as a desk computer), SSH key, hostname `raven-hil-01`
- [x] Ansible: `infra/ansible/playbooks/hil-node.yml` (first run on Debian trixie: probe-rs 0.32.0, openFPGALoader knows `tangnano20k`, user in `plugdev` + `dialout`)
- [ ] USB hub with per-port power switching (check it against the uhubctl compatibility list; candidate: Waveshare PCIe to USB 3.2 Gen1 HAT+)
- [ ] Fill in probe serials and UART paths in `hil/inventory.yaml` (`probe-rs list`, `ls /dev/serial/by-id`): nRF52840 DK, nRF5340 DK, F3DISCOVERY, NUCLEO-F446RE and Tang Nano 20K done; nRF54L15 DK and dongle left
- [ ] udev rules → stable `/dev/raven/<board>-uart` (working for the five boards above)
- [ ] Manual check: `python hil/flash/flash.py <board> <elf>` for every board (`hil-smoke` passes on nRF52840 DK, nRF5340 DK, F3DISCOVERY, NUCLEO-F446RE; Tang Nano 20K loads and prints)
- [ ] nRF5340: give the network core an image that keeps debug access open, then drop `allow_erase_all` / `reset_after_download`
- [ ] GitHub self-hosted runner with labels `hil, arm64`

## Phase 2: HIL in CI

- [ ] `firmware.yml` builds `hil-smoke` for all four boards (hosted runner)
- [ ] `hil.yml` flashes and runs `pytest hil/tests` on the RPi 5
- [ ] JUnit report + UART logs as artifacts
- [ ] Power-cycle and probe recovery (nRF APPROTECT, ST read-out protection) as fixtures
- [ ] Second test app: GPIO loopback / UART echo between boards

## Phase 3: Yocto

- [x] Choose the Yocto target board: NXP FRDM-IMX8MPLUS (ordered); the RPi 5 config stays as a second target
- [ ] kas config for the FRDM-IMX8MPLUS (meta-freescale / NXP BSP layers), `uuu` or SD mux for flashing
- [ ] Build host (or WSL2 to start) with persistent `DL_DIR` / `SSTATE_DIR`
- [ ] `kas build yocto/kas/rpi5.yml` → `raven-image` boots, serial console shows the banner
- [ ] Self-hosted runner `yocto`, `yocto.yml` manual → nightly
- [ ] SD mux (usbsdmux or SDWire) **or** network boot for remote flashing
- [ ] Test on target: boot, login over serial, `uname -r`, network up

## Phase 4: nice to have

- [ ] Enclosure for the RPi 5 in the same raven style (the Yocto board has one: v15)
- [ ] 10" mini rack: printed trays with pockets shaped like each enclosure (no reprint needed)
- [ ] Gridfinity bins with the same pockets, for a transport case
- [ ] Current measurement (nRF PPK2) in HIL tests
- [ ] sstate mirror served to the dev machines
- [ ] Dashboard with the latest HIL results per board
