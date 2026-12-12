# Architecture

The lab has three roles. One machine can hold more than one role while the lab is small.

| Role | Hardware | Runs | GitHub runner labels |
|---|---|---|---|
| **Dev** | Fedora desktop | VS Code, Bambu Studio, Ansible, patches with `git am` | – |
| **Build host** | x86-64 Linux box with ≥ 32 GB RAM and ≥ 300 GB SSD (the Fedora desktop to start) | kas + bitbake, shared `DL_DIR` / `SSTATE_DIR` | `self-hosted, linux, x64, yocto` |
| **HIL controller** | Raspberry Pi 5 8 GB, Raspberry Pi OS 64-bit | probe-rs, openFPGALoader, uhubctl, pyserial, pytest, SD mux control | `self-hosted, linux, arm64, hil` |

GitHub-hosted runners do the cheap jobs: enclosure generator checks and Zephyr builds.

```mermaid
flowchart TB
    subgraph cloud[GitHub]
        repo[(raven-lab)]
        hosted[hosted runners<br/>enclosures, firmware, FPGA]
    end
    subgraph lab[Homelab LAN]
        build[Build host<br/>runner: yocto]
        subgraph rack[HIL rack]
            rpi[RPi 5 8 GB<br/>runner: hil]
            hub[USB hub<br/>per-port power]
            mux[SD mux]
            n52[nRF52840 DK]
            n53[nRF5340 DK + nRF7002 EK]
            n54[nRF54L15 DK]
            f3[F3 Discovery]
            nu[Nucleo-F446RE]
            dg[nRF52840 Dongle]
            tn[Tang Nano 20K]
            sbc[Yocto target]
        end
    end
    repo --> hosted
    repo --> build
    repo --> rpi
    hosted -- firmware + bitstreams --> rpi
    build -- wic.bz2 + bmap --> rpi
    rpi --- hub
    hub --- n52 & n53 & n54 & f3 & nu & dg & tn
    rpi -- usbsdmux / sd-mux-ctrl --> mux --- sbc
    rpi -- UART --> sbc
```

## Flows

### MCU boards (HIL)

1. A push to `firmware/**` builds `hil-smoke` for every board on a hosted runner (`firmware.yml`).
2. `hil.yml` runs on the RPi 5. It downloads the artifacts, power-cycles the board's USB port
   (`hil/power/power.py`, uhubctl), flashes it (`hil/flash/flash.py`, probe-rs over the on-board
   J-Link OB / ST-LINK), and runs `pytest hil/tests`, which reads the board's UART and checks the banner.
3. Logs and a JUnit report are uploaded as workflow artifacts.

Every board is described once in [`hil/inventory.yaml`](../hil/inventory.yaml): Zephyr target,
probe-rs chip, probe serial, UART device and hub port. The scripts and tests read it from there.

### FPGA (HIL)

Same pattern: `fpga.yml` simulates and builds the bitstream on a hosted runner (open-source Gowin
flow), `hil.yml` loads it on the Tang Nano 20K through openFPGALoader and runs the same
`test_smoke.py` against the UART banner. The RPi 5 never synthesizes.

### Yocto target

1. `yocto.yml` (manual, or nightly once stable) runs `kas build yocto/kas/rpi5.yml` on the build
   host with persistent `DL_DIR` / `SSTATE_DIR`.
2. The image (`.wic.bz2` + `.wic.bmap`) is copied to the HIL controller.
3. `hil/rpi-flash/flash-sd.sh` switches the SD mux to the controller, writes the card with
   `bmaptool`, switches it back to the target and power-cycles the target.
4. A test logs in on the serial console and checks the `raven-lab` banner and kernel version.

Network boot (RPi 5 EEPROM `BOOT_ORDER` with network boot) is the alternative that avoids SD card
wear. It needs a TFTP/HTTP server on the lab network; see [`hil/rpi-flash/README.md`](../hil/rpi-flash/README.md).

## Naming

- Hosts: `raven-build`, `raven-hil-01`.
- Board IDs (inventory, workflows, logs): `nrf52840dk`, `nrf5340dk_nrf7002ek`, `nrf54l15dk`,
  `f3discovery`, `nucleo_f446re` (the same keys the enclosure generator uses), `nrf52840dongle`,
  `tangnano20k`.
- udev symlinks: `/dev/raven/<board>-uart`.

## Network (planned)

| Host | Address | Notes |
|---|---|---|
| raven-hil-01 | Wi-Fi, `raven-hil-01.local` (mDNS); DHCP reservation later | SSH key only; runner as a systemd service under its own user (planned) |
| raven-build | DHCP reservation | sstate mirror served over HTTP to dev machines (later) |

Fill in real addresses in `infra/ansible/inventory.ini` (not committed; see the example file).
