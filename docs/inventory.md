# Inventory

The machine-readable version for HIL is [`hil/inventory.yaml`](../hil/inventory.yaml); this page is
the human one. Keep both in sync.

## Boards

| ID | Board | Rev. / PCA | MCU | Debugger | USB on board | Enclosure |
|---|---|---|---|---|---|---|
| `nrf52840dk` | nRF52840 DK | PCA10056 | nRF52840 | J-Link OB (SWD + VCOM) | J2 (debugger), J3 (nRF USB) | ✅ |
| `nrf5340dk_nrf7002ek` | nRF5340 DK + nRF7002 EK | PCA10095 | nRF5340 (app + net core) + nRF7002 | J-Link OB (SWD + VCOM) | J2, J3 | ✅ |
| `nrf54l15dk` | nRF54L15 DK | PCA10156 v1.0.0 | nRF54L15 | J-Link OB (SWD + 2 VCOM) | J3 USB-C (debugger) | ✅ printed (board on the shopping list) |
| `f3discovery` | STM32F3DISCOVERY | MB1035 | STM32F303VCT6 | ST-LINK/V2-1 (SWD + VCP) | CN1 ST-LINK, CN2 USER | ✅ |
| `nucleo_f446re` | NUCLEO-F446RE | MB1136 | STM32F446RET6 | ST-LINK/V2-1 (SWD + VCP) | CN1 | ✅ |
| `nrf52840dongle` | nRF52840 Dongle | PCA10059 | nRF52840 | none: SWD pads on the underside + external probe | nRF USB (CDC ACM console) | – USB stick |
| `imx8mp_frdm` | NXP FRDM-IMX8MPLUS (Yocto target) | 95022 B1 | i.MX 8M Plus: 4× Cortex-A53 + Cortex-M7, NPU | CH342F USB-UART (J19 USB-C), JTAG J20 | J2 USB-C PD power, J3 USB-C 3.0, J4 USB-A 3.0 | ✅ v15 |
| `tangnano20k` | Sipeed Tang Nano 20K | – | Gowin GW2AR-LV18QN88C8/I7 FPGA | BL616 (JTAG as FT2232 + UART) | USB-C | – on a breadboard |

## Lab hardware

| Item | Status | Notes |
|---|---|---|
| Bambu Lab A1, 0.4 mm stainless nozzle, Textured PEI | ✅ | hardened 0.4 mm nozzle needed for PETG-CF |
| Raspberry Pi 5 8 GB | ✅ | HIL controller `raven-hil-01`: Raspberry Pi OS 64-bit (trixie) with desktop, official case with fan, 27 W PSU |
| microSD 32 GB for the RPi 5 | ✅ | came with the kit; no NVMe, the Pi's only PCIe port goes to the USB hub HAT |
| USB hub with per-port power switching | 🛒 | the RPi 5's own ports switch only all together; candidate: Waveshare PCIe to USB 3.2 Gen1 HAT+ (4 ports, uhubctl per port) |
| Yocto target board: NXP FRDM-IMX8MPLUS | 🚚 | ordered, on its way; 4 GB LPDDR4, 32 GB eMMC, 2× GbE, Wi-Fi 6 / BT 5.4 / 802.15.4 (IW612) |
| USB-C PD charger ≥ 45 W (65 W preferred) | 🛒 | powers the FRDM-IMX8MPLUS through J2 (12–20 V); a phone charger won't do |
| 40 mm fan, 5 V, 2-pin 2.0 mm plug | ❓ | optional, on the FRDM-IMX8MPLUS panel grille, J29 |
| SD mux (usbsdmux or SDWire) | ❓ | only if the Yocto target boots from SD |
| USB-UART adapters (3.3 V) | ❓ | for boards without a virtual COM port |
| SWD probe that follows target voltage (e.g. J-Link EDU Mini) | ❓ | for the nRF52840 Dongle; the nRF52840 DK's Debug out header works meanwhile |
| Nordic PPK2 (PCA63100) | 🛒 | current measurements; vented enclosure already printed; DK headers: P6 VDD (nRF54L15 DK), P4 VDD:nRF |

## Consumables

| Item | Notes |
|---|---|
| PLA, PETG, PETG-CF | PETG-CF only with a hardened nozzle; button caps never in CF |
| Cyanoacrylate gel | ravens; small dots, not a bead (see enclosures/README.md) |
| M3 self-tapping or M2.5 screws, ~6 mm | PCB to base posts (2.5 mm pilot holes) |
| M2.5 self-tapping screws, ~6 mm, ×4 | PPK II to its base (2.1 mm pilot holes) |
| M3×6 screws, ×4 | FRDM-IMX8MPLUS: from under the base into the board's brass pillars |
| M3×12 screws + nuts, ×4 | optional 40 mm fan on the FRDM-IMX8MPLUS panel |
| Feet Ø8 mm, 2–3 mm thick (felt or rubber, stick-on) | 4 per enclosure, recesses in the base |
