# ADR 0005: GitHub Actions with self-hosted runners for hardware and Yocto

**Status:** accepted · **Date:** 2026-12-02

## Context
Hosted runners can't reach the boards, and a Yocto build needs hours of CPU and hundreds of GB of
cache. Cheap jobs (enclosure checks, Zephyr builds) run fine on hosted runners.

## Decision
- Hosted: `ci.yml` (enclosures, lint), `firmware.yml` (Zephyr builds).
- Self-hosted `hil` (RPi 5): `hil.yml`. Self-hosted `yocto` (build host): `yocto.yml`.
- Self-hosted jobs never run on `pull_request`; only `workflow_dispatch`, `schedule` or `workflow_run`
  from `main`.

## Consequences
- The lab keeps working with the repo private or public (see docs/github-setup.md).
- Runner downtime only blocks HIL/Yocto jobs, never the regular CI.
