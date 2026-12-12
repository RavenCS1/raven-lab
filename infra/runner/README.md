# GitHub self-hosted runners

| Runner | Host | Extra label | Workflows |
|---|---|---|---|
| `raven-hil-01` | Raspberry Pi 5 (arm64) | `hil` | `hil.yml` (started by hand until the USB hub is in) |
| `raven-build` | build host (x64) | `yocto` | `yocto.yml` |

## Register (RPi 5)

1. Run the Ansible playbook ([`infra/ansible`](../ansible/README.md)). Besides the tools it creates
   the user `gh-runner` that runs the jobs: groups `plugdev` and `dialout` (probes, serial ports), no
   sudo, no password. It also copies probe-rs to `/usr/local/bin` and keeps `/home/raven` at `0700`,
   so jobs can't read the lab user's files (the `gh` token lives there).
2. Check what a job will be able to do:
   ```bash
   sudo -iu gh-runner
   id                     # ... plugdev ... dialout
   probe-rs list          # the probes that are plugged in
   ls -l /dev/raven/
   ls /home/raven         # must say: Permission denied
   exit
   ```
3. *GitHub → repository → Settings → Actions → Runners → New self-hosted runner*: Linux, **ARM64**.
   The page shows the download commands and a registration token (valid for an hour, used once).
4. Install it as `gh-runner`:
   ```bash
   sudo -iu gh-runner
   mkdir ~/actions-runner && cd ~/actions-runner
   # the download + tar commands from the GitHub page, then:
   ./config.sh --url https://github.com/RavenCS1/raven-lab --token <TOKEN> \
               --name raven-hil-01 --labels hil --work _work --unattended
   exit
   ```
5. Start it as a service, from your own account (`gh-runner` has no sudo):
   ```bash
   sudo bash -c 'cd /home/gh-runner/actions-runner && ./svc.sh install gh-runner && ./svc.sh start'
   systemctl status 'actions.runner.*'
   ```
6. *Settings → Actions → Runners* shows `raven-hil-01` as **Idle** with the labels
   `self-hosted, Linux, ARM64, hil`.
7. First job: plug in a board, then *Actions → hil → Run workflow* with `boards` set to its id
   (e.g. `f3discovery`). The JUnit report and the UART log end up in the run's artifacts.

The build host (x64, label `yocto`) is registered the same way, with `--name raven-build --labels yocto`.

## GitHub settings that go with it

*Settings → Actions → General*:

- *Approval for running fork pull request workflows from contributors*: **Require approval for all external contributors**.
- *Workflow permissions*: **Read repository contents and packages permissions** (the workflows ask
  for anything more themselves), and leave *Allow GitHub Actions to create and approve pull requests* off.

## Rules

- Self-hosted jobs never run on `pull_request` (see [ADR 0005](../../docs/adr/0005-self-hosted-runners.md)).
- One HIL job at a time: `hil.yml` uses `concurrency: hil-rack`.
- The Yocto runner keeps `DL_DIR` / `SSTATE_DIR` in `/srv/yocto` (outside `_work`), create it once:
  `sudo install -d -o $USER /srv/yocto`.
