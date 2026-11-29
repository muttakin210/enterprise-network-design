# 09 — Network Automation

The `automation/` folder shows how this network is operated at scale — backups,
config push, and validation — with Python (Netmiko), Ansible, and NAPALM.

> **Packet Tracer note:** PT's SSH server is limited and does not expose the APIs
> these tools expect. Run the automation against **real IOS, Cisco CML/VIRL, GNS3,
> or EVE-NG** running the same configs. The scripts are written against standard
> IOS and the inventory in `automation/inventory.yaml`.

## What's included

| Tool | File | Purpose |
|------|------|---------|
| Netmiko | `netmiko/backup_configs.py` | pull `show run` from every device → timestamped backups |
| Netmiko | `netmiko/deploy_vlans.py` | push a VLAN to the access layer idempotently |
| Netmiko | `netmiko/audit_ospf.py` | collect `show ip ospf neighbor`, flag non-FULL adjacencies |
| Ansible | `ansible/site.yml` | apply the security baseline + NTP/syslog to all devices |
| Ansible | `ansible/backup.yml` | `ios_config` backup via `ios_facts`/`ios_command` |
| NAPALM | `napalm/validate.py` | compare live state to `napalm/expected.yml` (BGP/interfaces up) |

## Design principles

- **Single source of truth:** `inventory.yaml` lists every device, role, and mgmt IP
  (VLAN 99). Credentials come from environment variables, never hard-coded.
- **Idempotent pushes:** config tasks describe desired state; re-runs are no-ops.
- **Read before write:** every change script backs up first and prints a diff.
- **Validation as code:** NAPALM getters assert the network matches intent after any
  change (CI-friendly).

## Typical workflow

```
1. backup_configs.py                 # snapshot current state
2. edit intent (vars / templates)
3. ansible-playbook site.yml --check  # dry-run diff
4. ansible-playbook site.yml          # apply
5. napalm/validate.py                 # assert BGP/OSPF/interfaces healthy
6. audit_ospf.py                      # spot-check adjacencies
```

See each script's header for exact usage.
