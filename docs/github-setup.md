# GitHub setup

## Description

> Embedded homelab: parametric 3D-printed raven enclosures for nRF52840, nRF5340 + nRF7002 and STM32 dev boards (Bambu Lab A1), hardware-in-the-loop testing and remote flashing on a Raspberry Pi 5, Yocto (kas) builds and CI pipelines.

## Topics

```
homelab, embedded, hardware-in-the-loop, hil, yocto, kas, raspberry-pi-5, zephyr, nrf52840,
nrf5340, nrf7002, stm32, nucleo, probe-rs, 3d-printing, bambu-lab, enclosure, parametric-design,
github-actions, ci-cd
```

(20 topics, the GitHub maximum.)

## Create the repository

Create an **empty** repository on GitHub (no README, no .gitignore, no license: they're all in
here already), then from the unpacked folder:

```bash
git remote add origin https://github.com/RavenCS1/raven-lab.git
git push -u origin main --tags
```

Or create it from the command line in one go:

```bash
gh repo create raven-lab --public --source . --remote origin --push \
  --description "Embedded homelab: parametric 3D-printed raven enclosures for nRF52840, nRF5340 + nRF7002 and STM32 dev boards (Bambu Lab A1), hardware-in-the-loop testing and remote flashing on a Raspberry Pi 5, Yocto (kas) builds and CI pipelines."

gh repo edit --add-topic "homelab,embedded,hardware-in-the-loop,hil,yocto,kas,raspberry-pi-5,zephyr,nrf52840,nrf5340,nrf7002,stm32,nucleo,probe-rs,3d-printing,bambu-lab,enclosure,parametric-design,github-actions,ci-cd"
```

## Public or private?

The repo is **public**. The HIL and Yocto jobs run on **self-hosted runners in the home network**,
and on a public repo anyone who opens a pull request from a fork could try to run code on them. The
workflows here only run self-hosted jobs on `workflow_dispatch`, on a schedule, or after a run on
`main`, never on `pull_request`. On top of that:

- *Settings → Actions → General → Fork pull request workflows*: **Require approval for all external contributors**.
- Keep runner groups restricted to this repository.
- Never put secrets (Wi-Fi passwords, tokens) in `hil/inventory.yaml` or the kas files.
- `gh` on the RPi 5 logs in with a fine-grained token limited to this repository with *Actions:
  read-only* (enough for `gh run download`), not with a full OAuth login.
- Manufacturer design files that came under NDA stay outside the repo (`RAVEN_HW_DIR`).

## Self-hosted runners

| Runner | Host | Labels (on top of `self-hosted`, OS, arch) |
|---|---|---|
| raven-hil-01 | Raspberry Pi 5 | `hil` |
| raven-build | build host | `yocto` |

*Settings → Actions → Runners → New self-hosted runner* shows the download commands and a token. On
`./config.sh` add `--labels hil` (or `yocto`) and `--name raven-hil-01`, then install it as a service:
`sudo ./svc.sh install && sudo ./svc.sh start`. Details: [infra/runner/README.md](../infra/runner/README.md).

## Branches

- `main` is protected: CI (`ci.yml`) must pass before merging.
- Work on `feat/...`, `fix/...`, `print/...` (enclosure tweaks after a test print).
- Tag enclosure releases that were actually printed: `enclosures-v10`, `enclosures-v11`, …

## License

MIT ([LICENSE](../LICENSE)), for the code and the enclosure models alike.
