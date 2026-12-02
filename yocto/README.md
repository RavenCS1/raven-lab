# Yocto

Images for the lab's Linux targets, built with [kas](https://kas.readthedocs.io) on
**Yocto Project 6.0 "wrynose"** (LTS, supported until April 2030).

```
yocto/
├── kas/
│   ├── base.yml      bitbake 2.18, openembedded-core, meta-yocto (poky distro), meta-openembedded
│   └── rpi5.yml      + meta-raspberrypi, MACHINE = raspberrypi5
├── meta-raven/       raven-image, /etc/motd banner
└── layers/           (git-ignored) layer checkouts made by kas
```

Checked so far: kas checkout + `bitbake -p` + `bitbake -g raven-image` for `raspberrypi5` on wrynose
(all layers parse, the image's dependency graph resolves: 344 recipes). A full build hasn't run yet.

## Build

Linux host (or WSL2 with the work dir on the Linux filesystem, not `/mnt/c`), ≥ 32 GB RAM,
≥ 300 GB free, the [Yocto host packages](https://docs.yoctoproject.org/ref-manual/system-requirements.html)
installed, not as root:

```bash
pip install kas
export DL_DIR=$HOME/yocto/downloads SSTATE_DIR=$HOME/yocto/sstate-cache   # shared between builds
kas build yocto/kas/rpi5.yml
```

kas checks the layers out into `yocto/layers/` and builds in `build/` (both git-ignored). The first
build takes a few hours; later ones reuse the sstate cache. The image ends up in
`build/tmp/deploy/images/raspberrypi5/`:

- `raven-image-raspberrypi5.rootfs.wic.bz2`: the SD card image
- `raven-image-raspberrypi5.rootfs.wic.bmap`: block map for `bmaptool`

Write it to a card by hand:

```bash
sudo bmaptool copy build/tmp/deploy/images/raspberrypi5/raven-image-raspberrypi5.rootfs.wic.bz2 /dev/sdX
```

or remotely through the HIL controller: [`hil/rpi-flash/`](../hil/rpi-flash/).

Other useful commands:

```bash
kas shell yocto/kas/rpi5.yml                 # bitbake shell with the same environment
kas shell yocto/kas/rpi5.yml -c "bitbake -c menuconfig virtual/kernel"
kas lock yocto/kas/rpi5.yml                  # pin every layer to the current commit (rpi5.lock.yml)
```

## Adding a target

Copy `kas/rpi5.yml` to `kas/<board>.yml`, swap the BSP repo and `machine`, and add the board to
`linux_targets` in [`hil/inventory.yaml`](../hil/inventory.yaml). The Yocto target board isn't chosen
yet ([roadmap](../docs/roadmap.md), phase 3).

## CI

[`.github/workflows/yocto.yml`](../.github/workflows/yocto.yml) runs on the self-hosted runner with
the `yocto` label (manually for now, nightly once it's stable) and uploads the `.wic.bz2` + `.bmap`.
