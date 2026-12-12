# raven-lab

**An embedded homelab: 3D-printed enclosures for my dev boards, hardware-in-the-loop (HIL) testing,
remote flashing of MCUs and FPGAs, and Yocto builds on a Raspberry Pi 5.**

![The enclosures](docs/img/enclosures_overview.png)

Every board on the desk gets a matching enclosure with a low-poly raven 🐦‍⬛, a fixed place on the
HIL rack and an entry in the inventory. CI builds and flashes the boards through a
Raspberry Pi 5 that acts as the lab controller.

## Status

| Area | What | State |
|---|---|---|
| [`enclosures/`](enclosures/) | Parametric enclosures (Python + manifold3d), STL/3MF for the Bambu Lab A1 | ✅ v17, all printed on the A1 (the FRDM-IMX8MPLUS one waits for the board) |
| [`firmware/`](firmware/) | Zephyr 4.5 `hil-smoke` app used as the first HIL test | ✅ builds in CI; passes on the rig for nRF52840 DK, nRF5340 DK, F3 Discovery and Nucleo-F446RE |
| [`fpga/`](fpga/) | Tang Nano 20K `hil-smoke` gateware, open-source flow (Yosys + nextpnr + Apicula) | ✅ simulates, builds and runs on the rig |
| [`hil/`](hil/) | Board inventory, flashing (probe-rs, openFPGALoader), UART capture, pytest tests | ✅ runs from GitHub Actions on the RPi 5 (started by hand): `hil-smoke` passes on five boards / 🟡 USB hub next |
| [`yocto/`](yocto/) | kas config + `meta-raven` layer, Yocto 6.0 *wrynose* (LTS) for the RPi 5 | 🟡 layers parse and the image resolves; no full build yet |
| [`infra/`](infra/) | Ansible for the RPi 5 HIL node, self-hosted GitHub runners | ✅ Ansible provisions the RPi 5 (Raspberry Pi OS, trixie), HIL runner registered / 🟡 Yocto build host |
| [`.github/workflows/`](.github/workflows/) | CI: enclosures, firmware, FPGA, HIL, Yocto | ✅ enclosures, firmware, FPGA, HIL (self-hosted, by hand) / 🟡 Yocto (needs the build host) |

Plan and progress: [docs/roadmap.md](docs/roadmap.md).

## Boards

| Board | MCU | On-board debugger | Enclosure |
|---|---|---|---|
| nRF52840 DK (PCA10056) | nRF52840 | SEGGER J-Link OB | ✅ |
| nRF5340 DK (PCA10095) + nRF7002 EK | nRF5340 + nRF7002 (Wi-Fi 6) | SEGGER J-Link OB | ✅ (gateway) |
| nRF54L15 DK (PCA10156) | nRF54L15 | SEGGER J-Link OB | ✅ (board on the shopping list) |
| STM32F3DISCOVERY (MB1035) | STM32F303VC | ST-LINK/V2-1 | ✅ |
| NUCLEO-F446RE (MB1136) | STM32F446RE | ST-LINK/V2-1 | ✅ |
| nRF52840 Dongle (PCA10059) | nRF52840 | – (SWD probe for HIL) | – (USB stick) |
| Sipeed Tang Nano 20K | Gowin GW2AR-18 FPGA | BL616 (JTAG + UART) | – (on a breadboard) |
| Nordic Power Profiler Kit II (PCA63100) | – (current measurement, 200 nA – 1 A) | – | ✅ vented (PPK2 on the shopping list) |
| Raspberry Pi 5 8 GB | BCM2712 | – | official case with fan; HIL controller `raven-hil-01` |
| NXP FRDM-IMX8MPLUS (Yocto target) | i.MX 8M Plus (4× Cortex-A53 + M7, NPU) | USB-C debug UART (CH342F), JTAG header | ✅ v15 (board on its way) |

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
    rpi -->|SWD via J-Link OB / ST-LINK / probe, UART| mcu[nRF52840 DK<br/>nRF5340 DK + nRF7002 EK<br/>nRF54L15 DK<br/>F3 Discovery<br/>Nucleo-F446RE<br/>nRF52840 Dongle]
    rpi -->|openFPGALoader, UART| fpga[Tang Nano 20K]
    ci -->|bitstream| rpi
    rpi -->|SD mux / netboot, UART| sbc[Yocto target<br/>FRDM-IMX8MPLUS]
    rpi -->|uhubctl| hub[USB hub with per-port power]
    hub --- mcu
    hub --- fpga
```

More detail in [docs/architecture.md](docs/architecture.md). Design decisions are recorded in [docs/adr/](docs/adr/).

## Quick start

**Print an enclosure.** Open `enclosures/models/<board>/<board>_plate_A1.3mf` in Bambu Studio (the
FRDM-IMX8MPLUS is too big for one plate: `_plate_A1_1_base` … `_4_raven`). Print settings and assembly
are in [enclosures/README.md](enclosures/README.md).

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

**Build and simulate the FPGA smoke design** (Tang Nano 20K):

```bash
pip install yowasp-yosys yowasp-nextpnr-himbaechel-gowin apycula
cd fpga/hil-smoke && make sim && make YOSYS=yowasp-yosys NEXTPNR=yowasp-nextpnr-himbaechel-gowin
```

**Flash and test a board on the HIL node** (`ssh raven@raven-hil-01.local`, firmware from the
`firmware` / `fpga` workflow artifacts, see [hil/README.md](hil/README.md)):

```bash
python hil/flash/flash.py nrf52840dk build/zephyr/zephyr.elf
python hil/flash/flash.py tangnano20k fpga/hil-smoke/build/hil-smoke.fs
pytest hil/tests --board nrf52840dk --image build/zephyr/zephyr.elf -v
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
├── fpga/            gateware for HIL (Tang Nano 20K, Yosys + nextpnr + Apicula)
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
