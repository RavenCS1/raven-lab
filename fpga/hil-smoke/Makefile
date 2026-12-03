# Tang Nano 20K hil-smoke: open-source flow (Yosys -> nextpnr-himbaechel -> gowin_pack -> openFPGALoader)
#
#   make            bitstream  build/hil-smoke.fs
#   make sim        UART banner check in Icarus Verilog
#   make flash      load into SRAM (lost on power-off; what HIL uses)
#   make flash-persist  write to the on-board SPI flash
#
# With YoWASP instead of native tools:
#   make YOSYS=yowasp-yosys NEXTPNR=yowasp-nextpnr-himbaechel-gowin

YOSYS      ?= yosys
NEXTPNR    ?= nextpnr-himbaechel
GOWIN_PACK ?= gowin_pack
IVERILOG   ?= iverilog
VVP        ?= vvp
LOADER     ?= openFPGALoader

DEVICE := GW2AR-LV18QN88C8/I7
FAMILY := GW2A-18C
BOARD  := tangnano20k
SRC    := top.v uart_tx.v
BUILD  := build

all: $(BUILD)/hil-smoke.fs

$(BUILD):
	mkdir -p $@

$(BUILD)/synth.json: $(SRC) | $(BUILD)
	$(YOSYS) -q -l $(BUILD)/yosys.log -p "read_verilog $(SRC); synth_gowin -top top -family gw2a -json $@"

$(BUILD)/pnr.json: $(BUILD)/synth.json $(BOARD).cst
	$(NEXTPNR) -q -l $(BUILD)/nextpnr.log --json $< --write $@ --device $(DEVICE) \
		--vopt family=$(FAMILY) --vopt cst=$(BOARD).cst --freq 27

$(BUILD)/hil-smoke.fs: $(BUILD)/pnr.json
	$(GOWIN_PACK) -d $(FAMILY) -o $@ $<

sim: | $(BUILD)
	$(IVERILOG) -g2012 -o $(BUILD)/tb.vvp tb_top.v $(SRC)
	$(VVP) -n $(BUILD)/tb.vvp

flash: $(BUILD)/hil-smoke.fs
	$(LOADER) -b $(BOARD) $<

flash-persist: $(BUILD)/hil-smoke.fs
	$(LOADER) -b $(BOARD) -f $<

clean:
	rm -rf $(BUILD)

.PHONY: all sim flash flash-persist clean
