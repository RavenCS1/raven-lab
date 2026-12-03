# ADR 0006: open-source FPGA flow for Gowin, vendor tools only where unavoidable

**Status:** accepted · **Date:** 2026-12-03

## Context
The Tang Nano 20K (Gowin GW2AR-18) joined the lab. Gowin's IDE works but is closed, x86-only and
needs a license file; HIL and CI want something that installs with pip and also runs on ARM64.

## Decision
- Gowin boards: Yosys → nextpnr-himbaechel → gowin_pack (Project Apicula), simulation in Icarus
  Verilog, loading with openFPGALoader. CI uses the YoWASP builds (`pip install`).
- The HIL node only loads bitstreams (openFPGALoader); it never synthesizes.
- AMD/Xilinx boards, if they come: Vivado on an x86 host builds the bitstream, openFPGALoader on the
  HIL node loads it. Vivado doesn't run on ARM64.

## Consequences
- `fpga.yml` runs on a hosted runner in under a minute; the same Makefile works on any OS.
- Gowin IP that only exists in the vendor tool (some PLL / DDR wrappers) needs care or a vendor build.
