# Hardware-in-the-loop

The Raspberry Pi 5 (`raven-hil-01`) is the lab controller. It powers, flashes and talks to every
board, and runs the tests as a GitHub self-hosted runner (label `hil`, user `gh-runner`), started
by hand from *Actions → hil*. `hil-smoke` passes on the nRF52840 DK, nRF5340 DK, F3DISCOVERY,
NUCLEO-F446RE and Tang Nano 20K.

```
hil/
├── inventory.yaml     every board: Zephyr target, probe-rs chip, probe serial, UART, hub port
├── lab.py             shared helpers (inventory loading, command runner)
├── flash/flash.py     flash / recover a board (probe-rs, openFPGALoader; fallback nrfutil / OpenOCD)
├── power/power.py     USB port power through uhubctl
├── tests/             pytest: conftest (fixtures) + test_smoke (hil-smoke banner)
├── udev/              stable /dev/raven/<board>-uart names
└── rpi-flash/         remote flashing of Linux targets (SD mux / netboot)
```

## First setup on the RPi 5

0. Write the card with Raspberry Pi Imager: device **Raspberry Pi 5**, OS **Raspberry Pi OS (64-bit)**,
   customisation: hostname `raven-hil-01`, user `raven`, time zone and keyboard, SSH with your public
   key (the `.pub` file). A card that comes with a kit may hold the 32-bit image: on the Pi,
   `dpkg --print-architecture` must print `arm64`. Then `ssh raven@raven-hil-01.local`.
1. Provision the Pi with [`infra/ansible/playbooks/hil-node.yml`](../infra/ansible/playbooks/hil-node.yml)
   (probe-rs, uhubctl, Python venv, udev rules, plugdev group), see [`infra/ansible`](../infra/ansible/README.md),
   then reboot the Pi so the new groups and udev rules apply.
2. Plug in the boards one by one and fill in the TODOs in `inventory.yaml`:
   ```bash
   probe-rs list                      # -> flash.probe  (VID:PID:SERIAL)
   ls -l /dev/serial/by-id/           # -> serial numbers for udev/99-raven-lab.rules
   sudo uhubctl                       # -> hub.location and hub_port
   ```
3. Reload udev and check `ls -l /dev/raven/`.
4. Try every board by hand:
   ```bash
   python hil/flash/flash.py nucleo_f446re zephyr.elf
   python hil/power/power.py nucleo_f446re cycle
   pytest hil/tests --board nucleo_f446re --image zephyr.elf -v
   ```

`--dry-run` on `flash.py` and `power.py` prints the commands without touching hardware.

## Notes per board

- **nRF52840 DK / nRF5340 DK:** J-Link OB. If a board refuses to connect (APPROTECT), run
  `flash.py <board> --recover` once; it erases the whole chip. On the nRF5340, probe-rs flashes the
  application core; a network-core image (e.g. Bluetooth controller) needs its own step.
  Both cores come up locked (APPROTECT), and the empty network core locks itself again whenever it
  starts, so probe-rs stops with `lacked the permission to do so: erase_all`. The nRF5340 entry
  therefore downloads with `--allow-erase-all` (erasing a locked core just before programming it) and
  skips the extra `probe-rs reset`: the download already leaves the firmware running. Don't add
  `--allow-erase-all` to read/reset commands by hand: on a locked core they erase the image.
- **nRF54L15 DK:** J-Link OB (an nRF5340 runs the debugger firmware), like the other DKs. probe-rs
  supports the nRF54L15 with a hand-written target description (no CMSIS pack yet), so if flashing
  fails after a probe-rs update, check `probe-rs chip list | grep nRF54L`.
  The P4 header (VDD:nRF) is where the Power Profiler Kit goes for current measurements; the enclosure
  panel leaves it open.
- **nRF7002 EK:** a shield on the nRF5340 DK; build with `--shield nrf7002ek`. It has no debugger of its own.
- **STM32F3DISCOVERY:** no mounting holes. Ours has an ST-LINK/V2-1 (`0483:374b`) with a virtual COM
  port, so the Zephyr console (USART1) comes out as `/dev/raven/f3discovery-uart`. Older boards with an
  ST-LINK/V2 (`0483:3748`) have no VCP and need a 3.3 V USB-UART on the console pins.
- **NUCLEO-F446RE:** ST-LINK/V2-1 with a virtual COM port (USART2 → `/dev/raven/nucleo_f446re-uart`).
- **STM32 boards (F3, Nucleo):** Zephyr's idle loop puts the core to sleep and, unless the image is
  built with `CONFIG_DEBUG`, switches the debug port off while it sleeps
  (`CONFIG_STM32_ENABLE_DEBUG_SLEEP_STOP`). A running `hil-smoke` therefore refuses a normal attach
  (`JtagNoDeviceConnected`); the first flash only worked because the factory demo was still on the
  chip. Both entries set `connect_under_reset: true`, so flash.py holds NRST while probe-rs attaches.
  By hand: add `--connect-under-reset` to any probe-rs command.
  The first attach under reset after the board powers up always times out (`Timeout while attaching
  to target under reset`). probe-rs 0.32 sets the reset vector catch before it enables halting debug
  (`DHCSR.C_DEBUGEN`, which only a power-on clears), so the core runs into Zephyr instead of
  stopping. The failed attempt leaves `C_DEBUGEN` set and the STM32 sequence never clears it, so the
  second attempt works, until the next power-up. flash.py retries once for these boards; by hand,
  just run the command again.

- **nRF52840 Dongle:** no debugger on board, and its factory USB bootloader needs `nrfutil
  nrf5sdk-tools`, which has no Linux ARM64 build, so the RPi 5 can't use it. HIL flashes the dongle
  over **SWD** instead: solder wires (or use a pogo adapter) to the SWD pads on the underside
  (SWDIO, SWDCLK, VDD, GND) and connect a probe that follows the target voltage (e.g. a J-Link,
  which senses it on VTref); the nRF52840 DK's *Debug out* header (P20) can also program external
  nRF boards. From then on it's a probe-rs board like the DKs and can't
  be bricked remotely. Flashing over SWD erases the Nordic USB bootloader; the firmware is built for
  `nrf52840dongle/nrf52840/bare` (starts at 0x0) and prints over the dongle's own USB (CDC ACM).
  A factory dongle runs at 1.8 V; Zephyr switches it to 3.0 V on the first boot from USB.
- **Tang Nano 20K:** the on-board BL616 is both the JTAG programmer (openFPGALoader sees an FT2232,
  `SIPEED USB Debugger`, serial from `openFPGALoader --scan-usb`) and a USB-UART on interface 01. `flash.py tangnano20k build/hil-smoke.fs` loads the bitstream into SRAM: quick,
  nothing wears out, gone after a power cycle. Set `persist: true` to write the SPI flash instead.
  The bitstream is built with the open-source flow in [`fpga/`](../fpga/).

## Power

The RPi 5's USB ports switch power as one group, so a power cycle would reset every board. The
boards hang off an external hub with real per-port switching (check it against the
[uhubctl compatibility list](https://github.com/mvp/uhubctl#compatible-usb-hubs) before buying).

## CI

[`.github/workflows/hil.yml`](../.github/workflows/hil.yml) downloads the `hil-smoke` builds from
`firmware.yml` / `fpga.yml`, then for each board: power cycle → flash → `pytest --junitxml`. The UART
log and the report are uploaded as artifacts. It never runs on pull requests (see
[ADR 0005](../docs/adr/0005-self-hosted-runners.md)). For now it is started by hand (*Actions → hil →
Run workflow*, `boards` = the ids that are plugged in); automatic runs after a build come back with
the USB hub. Boards with `on_rack: false` in the inventory are skipped. Runner setup:
[infra/runner](../infra/runner/README.md).
