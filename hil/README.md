# Hardware-in-the-loop

The Raspberry Pi 5 (`raven-hil-01`) is the lab controller. It powers, flashes and talks to every
board, and runs the tests as a GitHub self-hosted runner (label `hil`).

```
hil/
├── inventory.yaml     every board: Zephyr target, probe-rs chip, probe serial, UART, hub port
├── lab.py             shared helpers (inventory loading, command runner)
├── flash/flash.py     flash / recover a board (probe-rs, fallback nrfutil / OpenOCD)
├── power/power.py     USB port power through uhubctl
├── tests/             pytest: conftest (fixtures) + test_smoke (hil-smoke banner)
├── udev/              stable /dev/raven/<board>-uart names
└── rpi-flash/         remote flashing of Linux targets (SD mux / netboot)
```

## First setup on the RPi 5

1. Provision the Pi with [`infra/ansible/playbooks/hil-node.yml`](../infra/ansible/playbooks/hil-node.yml)
   (probe-rs, uhubctl, Python venv, udev rules, plugdev group).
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
- **nRF7002 EK:** a shield on the nRF5340 DK; build with `--shield nrf7002ek`. It has no debugger of its own.
- **STM32F3DISCOVERY:** ST-LINK, no mounting holes; check whether its ST-LINK revision has a
  virtual COM port. If not, use a USB-UART on the Zephyr console pins.
- **NUCLEO-F446RE:** ST-LINK/V2-1 with a virtual COM port (USART2 → `/dev/raven/nucleo_f446re-uart`).

## Power

The RPi 5's USB ports switch power as one group, so a power cycle would reset every board. The
boards hang off an external hub with real per-port switching (check it against the
[uhubctl compatibility list](https://github.com/mvp/uhubctl#compatible-usb-hubs) before buying).

## CI

[`.github/workflows/hil.yml`](../.github/workflows/hil.yml) downloads the `hil-smoke` builds from
`firmware.yml`, then for each board: power cycle → flash → `pytest --junitxml`. The UART log and the
report are uploaded as artifacts. It never runs on pull requests (see
[ADR 0005](../docs/adr/0005-self-hosted-runners.md)).
