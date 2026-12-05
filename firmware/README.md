# Firmware

Zephyr applications used by the HIL rack. The west manifest pins **Zephyr v4.5.0** and pulls only the
modules the lab boards need.

| App | What it proves |
|---|---|
| [`hil-smoke/`](hil-smoke/) | the board flashes, boots and prints `raven-lab hil-smoke board=<target> tick=<n>` every second (blinks led0) |

## Build

Fresh workspace in the repo root (Zephyr and modules land in git-ignored folders):

```bash
pip install west
west init -l firmware
west update
west zephyr-export && pip install -r zephyr/scripts/requirements-base.txt
west sdk install -t arm-zephyr-eabi            # Zephyr SDK, ARM toolchain only

west build -p -b nrf52840dk/nrf52840        firmware/hil-smoke -d build/nrf52840dk
west build -p -b nrf5340dk/nrf5340/cpuapp   firmware/hil-smoke -d build/nrf5340dk
west build -p -b nrf54l15dk/nrf54l15/cpuapp firmware/hil-smoke -d build/nrf54l15dk
west build -p -b stm32f3_disco@E            firmware/hil-smoke -d build/f3discovery
west build -p -b nucleo_f446re              firmware/hil-smoke -d build/nucleo_f446re
west build -p -b nrf52840dongle/nrf52840/bare firmware/hil-smoke -d build/nrf52840dongle
```

With nRF Connect SDK already installed (VS Code extension), the app builds there too: *Add
existing application* → `firmware/hil-smoke`.

Apps that use Wi-Fi on the gateway add the shield: `west build ... -- -DSHIELD=nrf7002ek`.

Checked: all six targets build against Zephyr v4.5.0 (`CONFIG_BOARD_TARGET` = `nrf52840dk/nrf52840`,
`nrf5340dk/nrf5340/cpuapp`, `nrf54l15dk/nrf54l15/cpuapp`, `stm32f3_disco@E/stm32f303xc`, `nucleo_f446re/stm32f446xx`,
`nrf52840dongle/nrf52840/bare`).

The dongle has no UART bridge: its console is the nRF52840's own USB (CDC ACM, VID 2fe3 PID 0004),
set up by the board files. `bare` means no Nordic USB bootloader, because HIL flashes it over SWD
(see [hil/README.md](../hil/README.md)).

Board targets must match `zephyr_board` in [`hil/inventory.yaml`](../hil/inventory.yaml). The
STM32F3DISCOVERY here is revision **E** (MB1035E), hence `@E`; Zephyr's default is rev B.

CI builds all four in [`.github/workflows/firmware.yml`](../.github/workflows/firmware.yml).
