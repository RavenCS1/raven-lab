# Roadmap

## Phase 0: enclosures ✅

- [x] Parametric generator, data taken from the manufacturers' production files
- [x] nRF52840 DK, nRF5340 DK + nRF7002 EK, nRF54L15 DK, STM32F3DISCOVERY, NUCLEO-F446RE
- [x] Snap-fit panel, lid detents, snap-in button caps, raven inlays
- [x] v10 STM panels (ribs, continuous bottom strip)
- [x] v11: nRF54L15 DK enclosure (from the PCA10156 production files)
- [x] Print the nRF54L15 DK enclosure
- [x] v12: Power Profiler Kit II enclosure (vented)
- [x] Print the PPK II enclosure
- [x] v13: transport lids for every enclosure (fit the frames already printed)
- [x] Print the lid fit test, then the lids (v17: the raven drawn as a line)
- [x] Final prints in black PLA, ravens glued (all but the FRDM-IMX8MPLUS)
- [ ] Photos in `enclosures/photos/`

## Phase 0.5: more boards ✅ (files) / 🟡 (rig)

- [x] nRF52840 Dongle: inventory, Zephyr `hil-smoke` (bare, USB CDC ACM console), flashing over SWD
- [x] Tang Nano 20K: `fpga/hil-smoke` (simulated, builds), openFPGALoader flashing, `fpga.yml`
- [ ] SWD wires on the dongle's pads + a probe that follows target voltage
- [x] Reprint the STM enclosures in PLA, same colour as the rest
- [x] Print `nrf54_ppk2_A1.3mf` (PLA) + the nRF54L15 / PPK II ravens, Ø8 mm feet
- [x] v15: FRDM-IMX8MPLUS enclosure (from NXP's STEP, Gerber, IPC-356 and BOM)
- [ ] When the board arrives: check the 11 mm pillars, then print the four FRDM-IMX8MPLUS plates

## Phase 1: HIL controller

- [x] Raspberry Pi 5 8 GB: Raspberry Pi OS 64-bit (with desktop, so it doubles as a desk computer), SSH key, hostname `raven-hil-01`
- [x] Ansible: `infra/ansible/playbooks/hil-node.yml` (first run on Debian trixie: probe-rs 0.32.0, openFPGALoader knows `tangnano20k`, user in `plugdev` + `dialout`)
- [ ] USB hub with per-port power switching (check it against the uhubctl compatibility list; candidate: Waveshare PCIe to USB 3.2 Gen1 HAT+)
- [x] Probe serials, UART paths and udev rules (`/dev/raven/<board>-uart`) for the nRF52840 DK, nRF5340 DK, F3DISCOVERY, NUCLEO-F446RE and Tang Nano 20K
- [x] `pytest hil/tests` by hand: `hil-smoke` passes on those five boards
- [ ] The same for the nRF54L15 DK (to buy) and the nRF52840 Dongle (needs SWD wires)
- [ ] nRF5340: give the network core an image that keeps debug access open, then drop `allow_erase_all` / `reset_after_download`
- [x] GitHub self-hosted runner `raven-hil-01` (labels `hil`, `arm64`), jobs run as `gh-runner`

## Phase 2: HIL in CI

- [x] `firmware.yml` builds `hil-smoke` for all six targets, `fpga.yml` the Tang Nano 20K bitstream (hosted runners)
- [x] `hil.yml` flashes and runs `pytest hil/tests` on the RPi 5 (started by hand, `boards` input)
- [x] JUnit report + UART logs as artifacts
- [ ] Automatic HIL runs after `firmware.yml` / `fpga.yml` on `main` (with the USB hub; push events from this repo only)
- [ ] Power-cycle and probe recovery (nRF APPROTECT, ST read-out protection) as fixtures
- [ ] Second test app: GPIO loopback / UART echo between boards

## Phase 3: Yocto

- [x] Choose the Yocto target board: NXP FRDM-IMX8MPLUS (ordered); the RPi 5 config stays as a second target
- [ ] kas config for the FRDM-IMX8MPLUS (meta-freescale / NXP BSP layers), `uuu` or SD mux for flashing
- [ ] Build host (the Fedora desktop to start) with persistent `DL_DIR` / `SSTATE_DIR`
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
