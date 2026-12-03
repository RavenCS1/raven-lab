# raven-lab

**An embedded homelab: 3D-printed enclosures for my dev boards, hardware-in-the-loop (HIL) testing,
remote flashing, and Yocto builds on a Raspberry Pi 5.**

![The four enclosures](docs/img/enclosures_overview.png)

Every board on the desk gets a matching enclosure with a low-poly raven 🐦‍⬛, a fixed place on the
HIL rack and an entry in the inventory. CI builds and flashes the boards through a
Raspberry Pi 5 that acts as the lab controller.

## Status

| Area | What | State |
|---|---|---|
| [`enclosures/`](enclosures/) | Parametric enclosures (Python + manifold3d), STL/3MF for the Bambu Lab A1 | ✅ v10, printed on the A1 |
| [`firmware/`](firmware/) | Zephyr 4.5 `hil-smoke` app used as the first HIL test | ✅ builds for all four boards, waiting for the rig |
| [`hil/`](hil/) | Board inventory, flashing (probe-rs), UART capture, pytest tests | 🟡 waiting for the RPi 5 |
| [`yocto/`](yocto/) | kas config + `meta-raven` layer, Yocto 6.0 *wrynose* (LTS) for the RPi 5 | 🟡 layers parse and the image resolves; no full build yet |
| [`infra/`](infra/) | Ansible for the RPi 5 HIL node, self-hosted GitHub runners | 🟡 draft |
| [`.github/workflows/`](.github/workflows/) | CI: enclosures, firmware, HIL, Yocto | ✅ enclosures and firmware / 🟡 HIL and Yocto (self-hosted) |

Plan and progress: [docs/roadmap.md](docs/roadmap.md).

## Boards

| Board | MCU | On-board debugger | Enclosure |
|---|---|---|---|
| nRF52840 DK (PCA10056) | nRF52840 | SEGGER J-Link OB | ✅ |
| nRF5340 DK (PCA10095) + nRF7002 EK | nRF5340 + nRF7002 (Wi-Fi 6) | SEGGER J-Link OB | ✅ (gateway) |
| STM32F3DISCOVERY (MB1035) | STM32F303VC | ST-LINK | ✅ |
| NUCLEO-F446RE (MB1136) | STM32F446RE | ST-LINK/V2-1 | ✅ |
| Raspberry Pi 5 8 GB | BCM2712 | – | HIL controller, *coming soon* |
| Yocto target board | TBD | – | *coming soon* |

The full hardware list, including cables and power, is in [docs/inventory.md](docs/inventory.md).

## Architecture

```mermaid
flowchart LR
    dev[Laptop / PC<br/>VS Code, nRF Connect, STM32Cube] -->|git push| gh[GitHub]
    gh -->|hosted runner| ci[CI: enclosures, Zephyr builds]
    gh -->|self-hosted, label yocto| build[Build host<br/>kas + bitbake, sstate cache]
    gh -->|self-hosted, label hil| rpi[Raspberry Pi 5 8 GB<br/>HIL controller]
    build -->|wic image| rpi
    ci -->|firmware artifacts| rpi
    rpi -->|SWD via J-Link OB / ST-LINK, UART| mcu[nRF52840 DK<br/>nRF5340 DK + nRF7002 EK<br/>F3 Discovery<br/>Nucleo-F446RE]
    rpi -->|SD mux / netboot, UART| sbc[Yocto target]
    rpi -->|uhubctl| hub[USB hub with per-port power]
    hub --- mcu
```

More detail in [docs/architecture.md](docs/architecture.md). Design decisions are recorded in [docs/adr/](docs/adr/).

## Quick start

**Print an enclosure.** Open `enclosures/models/<board>/<board>_plate_A1.3mf` in Bambu Studio. Print
settings and assembly are in [enclosures/README.md](enclosures/README.md).

**Rebuild the models after changing a board definition.**

```bash
cd enclosures/generator
pip install -r requirements.txt
python build_all.py --no-render     # STL + 3MF into ../models
python verify.py                    # no collisions, all STL watertight
```

**Build the HIL smoke firmware** (Zephyr 4.5):

```bash
west init -l firmware && west update
west build -b nrf52840dk/nrf52840 firmware/hil-smoke
```

**Flash a board from the HIL node:**

```bash
python hil/flash/flash.py nrf52840dk build/zephyr/zephyr.elf
```

**Build the Yocto image for the RPi 5:**

```bash
pip install kas
kas build yocto/kas/rpi5.yml
```

## Repository layout

```
raven-lab/
├── enclosures/      generator (Python), STL/3MF models, print plates, Bambu preset, photos
├── firmware/        Zephyr apps used by HIL (west manifest pinned to Zephyr v4.5.0)
├── hil/             inventory.yaml, flash/, power/, rpi-flash/, tests/, udev/
├── yocto/           kas/ configs and the meta-raven layer
├── infra/           Ansible for the HIL node, GitHub self-hosted runner notes
├── docs/            architecture, roadmap, inventory, GitHub setup, ADRs, images
└── .github/         CI workflows
```

## Photos

Photos of the printed enclosures go in [`enclosures/photos/`](enclosures/photos/).

---

*Designed and printed at home on a Bambu Lab A1. MIT licensed, see [LICENSE](LICENSE).*
