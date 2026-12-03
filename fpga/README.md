# FPGA

Gateware for the lab's FPGA boards, built with the **open-source flow**: no vendor IDE, runs on any
Linux / macOS / Windows box and in CI.

| Board | FPGA | Flow | Programmer |
|---|---|---|---|
| Sipeed Tang Nano 20K | Gowin GW2AR-LV18QN88C8/I7 | Yosys → nextpnr-himbaechel → gowin_pack ([Project Apicula](https://github.com/YosysHQ/apicula)) | on-board BL616 via openFPGALoader |

| Design | What it proves |
|---|---|
| [`hil-smoke/`](hil-smoke/) | the bitstream loads and runs: LED0 blinks and the USB UART prints `raven-lab hil-smoke board=tangnano20k tick=NNNNN` every second, the same banner as the Zephyr boards, so `hil/tests/test_smoke.py` checks both |

## Tools

Either the [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) (prebuilt yosys, nextpnr,
apicula, openFPGALoader, iverilog; also for Linux arm64), or pip:

```bash
pip install yowasp-yosys yowasp-nextpnr-himbaechel-gowin apycula
```

## Build, simulate, load

```bash
cd fpga/hil-smoke
make sim                     # Icarus Verilog: decodes the UART, expects 12 banners (ticks 00000..00011)
make                         # build/hil-smoke.fs
make YOSYS=yowasp-yosys NEXTPNR=yowasp-nextpnr-himbaechel-gowin      # same, with the pip tools
make flash                   # openFPGALoader -b tangnano20k (SRAM)
```

On the HIL rack: `python hil/flash/flash.py tangnano20k build/hil-smoke.fs`.

Checked: the simulation passes; the design places and routes on the GW2AR-18 (236 LUT4, ~250 MHz
max against the 27 MHz clock).

## Xilinx / Vivado

Vivado runs only on x86-64, never on the RPi 5. For an AMD/Xilinx board, build the bitstream on the
PC or the build host (`vivado -mode batch -source build.tcl`) and let the HIL node load it: most
Artix-7 boards with an FTDI JTAG are supported by openFPGALoader, so `flash.py` needs only an
inventory entry with `tool: openfpgaloader` and the board name. An open flow exists for 7-series
too (Yosys + nextpnr-xilinx), but it's far less mature than the Gowin one.
