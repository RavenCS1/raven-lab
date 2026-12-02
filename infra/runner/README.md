# GitHub self-hosted runners

| Runner | Host | Extra label | Workflows |
|---|---|---|---|
| `raven-hil-01` | Raspberry Pi 5 (arm64) | `hil` | `hil.yml` |
| `raven-build` | build host (x64) | `yocto` | `yocto.yml` |

## Register

1. *GitHub → repository → Settings → Actions → Runners → New self-hosted runner*, pick Linux and the
   right architecture (ARM64 for the Pi). The page shows the download commands and a one-time token.
2. On the host, as the lab user (not root):
   ```bash
   mkdir ~/actions-runner && cd ~/actions-runner
   # download + extract as shown on the GitHub page, then:
   ./config.sh --url https://github.com/RavenCS1/raven-lab --token <TOKEN> \
               --name raven-hil-01 --labels hil --work _work --unattended
   sudo ./svc.sh install && sudo ./svc.sh start
   ```
   For the build host use `--name raven-build --labels yocto`.
3. Check *Settings → Actions → Runners*: the runner shows **Idle** with the labels
   `self-hosted, Linux, ARM64, hil`.

## Rules

- Self-hosted jobs never run on `pull_request` (see [ADR 0005](../../docs/adr/0005-self-hosted-runners.md)).
- One HIL job at a time: `hil.yml` uses `concurrency: hil-rack`.
- The Yocto runner keeps `DL_DIR` / `SSTATE_DIR` in `/srv/yocto` (outside `_work`), create it once:
  `sudo install -d -o $USER /srv/yocto`.
