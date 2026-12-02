# ADR 0001: one repository for the whole lab

**Status:** accepted · **Date:** 2026-12-02

## Context
The lab has enclosures, firmware for tests, HIL scripts, Yocto configs and the infrastructure that runs
them. They change together: a new board needs an enclosure, an inventory entry, a flash target and a
test.

## Decision
One repository, one top-level folder per area (`enclosures/`, `firmware/`, `hil/`, `yocto/`, `infra/`).
Generated enclosure models are committed (small, and the printer needs them without a toolchain);
Yocto/Zephyr workspaces and build outputs are not.

## Consequences
- A board is added in one PR across all areas.
- CI jobs filter on paths so a docs change doesn't trigger a Yocto build.
- If Yocto layers grow, `meta-raven` can move to its own repo and be pulled in by kas.
