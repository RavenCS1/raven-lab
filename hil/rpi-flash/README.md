# Remote flashing of Linux targets

Goal: a CI job writes a fresh Yocto image to the target and boots it, with nobody touching an SD card.

## Option A: SD mux (planned first)

An SD mux sits between the target's SD slot and the card. The HIL controller switches the card to
itself, writes the image, and switches it back to the target.

| Mux | Control | Notes |
|---|---|---|
| Linux Automation **USB-SD-Mux** | `usbsdmux <dev> host\|dut` | well supported, also used by labgrid |
| **SDWire** (Tizen / Badgerd) | `sd-mux-ctrl` | cheaper, open hardware |

`flash-sd.sh` is written for the USB-SD-Mux. It reads the devices from `linux_targets.rpi5` in
`hil/inventory.yaml` and writes the card with `bmaptool`, which only writes the used blocks: a
~200 MB image takes seconds instead of minutes.

Power: the RPi 5 has no way to cut its own power from software. Put the target on a smart plug or a
relay driven by the HIL controller's GPIO and add it as `linux_targets.rpi5.power`.

## Option B: network boot (no SD card wear)

The RPi 5 bootloader can boot over the network (EEPROM `BOOT_ORDER` with network boot enabled; HTTP
boot is also supported in newer EEPROM releases). The HIL controller (or the build host) serves the
boot files over TFTP/HTTP and the root filesystem over NFS. Every boot picks up the latest image
without writing anything.

- More setup (DHCP options, TFTP, NFS export, EEPROM config), but nothing wears out.
- Good fit for a nightly job; option A is closer to how a real device is deployed.

## Option C: Compute Module 5

A CM5 on an IO board can be flashed over USB with `rpiboot` (it shows up as mass storage), so no
mux is needed. Worth considering if the Yocto target ends up being a CM5.

## Console

Connect the target's UART (RPi 5: the 3-pin JST debug connector, or GPIO14/15) to a 3.3 V USB-UART on
the controller and give it a udev name (`/dev/raven/rpi5-uart`). `ENABLE_UART = "1"` is set in
`yocto/kas/rpi5.yml`.
