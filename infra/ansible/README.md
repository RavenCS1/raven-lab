# Ansible

```bash
cp infra/ansible/inventory.example.ini infra/ansible/inventory.ini     # git-ignored; .local name or the IP
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/hil-node.yml -K   # -K: sudo password on the Pi
```

| Playbook | Host group | Does |
|---|---|---|
| `hil-node.yml` | `hil` | apt tools (uhubctl, OpenOCD, openFPGALoader, bmap-tools, picocom, gh), probe-rs (also in `/usr/local/bin`) and openFPGALoader udev rules, plugdev/dialout groups, the `gh-runner` user, clones the repo, HIL venv, raven-lab udev rules |

Variables: [`group_vars/hil.yml`](group_vars/hil.yml). Set `raven_repo_url` to the real repository first.
