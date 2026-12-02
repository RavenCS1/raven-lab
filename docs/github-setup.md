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

From the unpacked folder (the repository already has its history):

```bash
gh repo create raven-lab --private --source . --remote origin --push \
  --description "Embedded homelab: parametric 3D-printed raven enclosures for nRF52840, nRF5340 + nRF7002 and STM32 dev boards (Bambu Lab A1), hardware-in-the-loop testing and remote flashing on a Raspberry Pi 5, Yocto (kas) builds and CI pipelines."

gh repo edit --add-topic "homelab,embedded,hardware-in-the-loop,hil,yocto,kas,raspberry-pi-5,zephyr,nrf52840,nrf5340,nrf7002,stm32,nucleo,probe-rs,3d-printing,bambu-lab,enclosure,parametric-design,github-actions,ci-cd"
```

Without `gh`: create an empty repo on github.com (no README, no .gitignore), then

```bash
git remote add origin https://github.com/RavenCS1/raven-lab.git
git push -u origin main
```

## Public or private?

The HIL and Yocto jobs run on **self-hosted runners in your home network**. On a public repo,
anyone who opens a pull request from a fork could try to run code on them. The workflows here only
run self-hosted jobs on `workflow_dispatch`, on a schedule, or after a run on `main`, never on
`pull_request`. If you make the repo public:

- *Settings → Actions → General → Fork pull request workflows*: **Require approval for all external contributors**.
- Keep runner groups restricted to this repository.
- Never put secrets (Wi-Fi passwords, tokens) in `hil/inventory.yaml` or the kas files.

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

Not chosen yet. A common split for repos like this: MIT for the code and CERN-OHL-P-2.0 or
CC-BY-4.0 for the enclosure models. Add `LICENSE` before making the repo public.
