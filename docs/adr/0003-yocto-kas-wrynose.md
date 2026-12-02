# ADR 0003: Yocto with kas, on the 6.0 "wrynose" LTS

**Status:** accepted · **Date:** 2026-12-02

## Context
Yocto builds need a pinned set of layers that is the same on the build host, in CI and on a laptop.
The combined `poky` repository has no branches after 5.2 (walnascar); for whinlatter and wrynose the
layers come from openembedded-core, bitbake and meta-yocto separately.

## Decision
- [kas](https://kas.readthedocs.io) describes the layer set in `yocto/kas/*.yml`.
- Base release: **6.0 wrynose** (LTS, supported until April 2030), bitbake 2.18.
- BSP: `meta-raspberrypi` (branch `wrynose`, machine `raspberrypi5`).
- Own layer `meta-raven` holds the image and lab-specific tweaks.
- Lock the exact commits with `kas lock` once the first build works.

## Consequences
- `kas build yocto/kas/rpi5.yml` is the whole build instruction.
- Moving to the next LTS means changing the branch names in `base.yml` and `rpi5.yml`.
