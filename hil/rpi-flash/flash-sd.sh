#!/usr/bin/env bash
# Write a Yocto image to the Linux target's SD card through an SD mux, then boot the target.
#
#   flash-sd.sh <image.wic.bz2> [target]        # target id from hil/inventory.yaml (default: rpi5)
#
# Needs: usbsdmux (pip install usbsdmux) + bmaptool (apt install bmap-tools).
# The mux control and block devices come from linux_targets.<target> in hil/inventory.yaml.
set -euo pipefail

IMAGE=${1:?usage: flash-sd.sh <image.wic.bz2> [target]}
TARGET=${2:-rpi5}
HERE=$(cd "$(dirname "$0")/.." && pwd)

read -r MUX BLOCK < <(python3 - "$HERE" "$TARGET" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
from lab import load_inventory, is_todo
t = load_inventory()["linux_targets"][sys.argv[2]]
for key in ("sdmux", "sdmux_block"):
    if is_todo(t.get(key)):
        sys.exit(f"linux_targets.{sys.argv[2]}.{key} is not set in hil/inventory.yaml")
print(t["sdmux"], t["sdmux_block"])
PY
)

BMAP="${IMAGE%.bz2}.bmap"            # core-image-*.wic.bz2 -> core-image-*.wic.bmap
[[ -f "$IMAGE" ]] || { echo "no such image: $IMAGE" >&2; exit 1; }
[[ -f "$BMAP" ]] || { echo "no bmap next to the image: $BMAP" >&2; exit 1; }

echo "== SD card -> HIL controller"
usbsdmux "$MUX" host
for _ in $(seq 20); do [[ -b "$BLOCK" ]] && break; sleep 0.5; done
[[ -b "$BLOCK" ]] || { echo "block device $BLOCK did not appear" >&2; exit 1; }

echo "== writing $IMAGE"
sudo bmaptool copy --bmap "$BMAP" "$IMAGE" "$BLOCK"
sync

echo "== SD card -> target"
usbsdmux "$MUX" dut
echo "done: power-cycle the target to boot the new image"
