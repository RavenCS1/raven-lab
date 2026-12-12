# GitHub self-hosted runners

| Runner | Host | Extra label | Workflows |
|---|---|---|---|
| `raven-hil-01` | Raspberry Pi 5 (arm64) | `hil` | `hil.yml` |
| `raven-build` | build host (x64) | `yocto` | `yocto.yml` |

## Register

1. *GitHub → repository → Settings → Actions → Runners → New self-hosted runner*, pick Linux and the
   right architecture (ARM64 for the Pi). The page shows the download commands and a one-time token.
2. On the host, as a separate user that only runs jobs (not `raven`, not root). On the Pi it needs
   the probe and serial groups:
   ```bash
   sudo adduser --disabled-password --gecos "" gh-runner
   sudo usermod -aG plugdev,dialout gh-runner
   sudo -iu gh-runner
   ```
   Then:
   ```bash
   mkdir ~/actions-runner && cd ~/actions-runner
   # download + extract as shown on the GitHub page, then:
   ./config.sh --url https://github.com/RavenCS1/raven-lab --token <TOKEN> \
               --name raven-hil-01 --labels hil --work _work --unattended
   exit
   ```
   `gh-runner` has no sudo, so install the service from your own account:
   ```bash
   cd /home/gh-runner/actions-runner
   sudo ./svc.sh install gh-runner && sudo ./svc.sh start
   ```
   For the build host use `--name raven-build --labels yocto`.
3. Check *Settings → Actions → Runners*: the runner shows **Idle** with the labels
   `self-hosted, Linux, ARM64, hil`.

## Rules

- Self-hosted jobs never run on `pull_request` (see [ADR 0005](../../docs/adr/0005-self-hosted-runners.md)).
- One HIL job at a time: `hil.yml` uses `concurrency: hil-rack`.
- The Yocto runner keeps `DL_DIR` / `SSTATE_DIR` in `/srv/yocto` (outside `_work`), create it once:
  `sudo install -d -o $USER /srv/yocto`.
