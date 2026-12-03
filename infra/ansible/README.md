# Ansible

```bash
cp infra/ansible/inventory.example.ini infra/ansible/inventory.ini     # git-ignored, put the real IP in
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/hil-node.yml
```

| Playbook | Host group | Does |
|---|---|---|
| `hil-node.yml` | `hil` | apt tools (uhubctl, OpenOCD, openFPGALoader, bmap-tools, picocom, gh), probe-rs and openFPGALoader udev rules, plugdev/dialout groups, clones the repo, HIL venv, raven-lab udev rules |

Variables: [`group_vars/hil.yml`](group_vars/hil.yml). Set `raven_repo_url` to the real repository first.
