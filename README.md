# Enterprise Network Design — Dual-ISP Campus + Branch (Cisco)

A complete, **buildable** enterprise network: dual-ISP Internet edge with BGP, a
redundant multilayer campus core, HSRP first-hop redundancy, RPVST+ switching,
a GRE-over-IPsec branch VPN, and a Python/Ansible/NAPALM automation layer.
Designed to run in **Cisco Packet Tracer 8.x** and written the way it would ship on
real gear.

![Platform](https://img.shields.io/badge/Cisco-Packet%20Tracer%208.x-1BA0D7)
![Routing](https://img.shields.io/badge/Routing-OSPF%20%2B%20BGP-success)
![HA](https://img.shields.io/badge/HA-HSRP%20%7C%20Dual--ISP%20%7C%20Dual--WAN-orange)
![VPN](https://img.shields.io/badge/VPN-GRE--over--IPsec-blueviolet)
![Automation](https://img.shields.io/badge/Automation-Netmiko%20%7C%20Ansible%20%7C%20NAPALM-informational)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Topology

![Reference topology](diagrams/reference-topology.png)

Dual providers (ISP1/ISP2) → HQ Internet edge (HQ1/HQ2/DST) → L3 distribution
(SW1/SW2) → access (SW3, SWA) → a branch (BR) reached over an encrypted WAN overlay.
Full logical diagram and layer model: [`topology/topology.md`](topology/topology.md).

## What this demonstrates

| # | Topic | Highlights |
|---|-------|-----------|
| 1 | **Advanced Routing** | OSPF↔BGP integration, tiered default origination, Null0-backed advertisement |
| 2 | **Advanced OSPF** | multi-area (0/2), MD5 auth, ABR summarization, point-to-point, passive-interface, 10G ref-bw |
| 3 | **BGP Routing** | dual eBGP + iBGP mesh, next-hop-self, local-pref & AS-path prepend traffic engineering |
| 4 | **Advanced VLAN & STP** | RPVST+ root placement, PortFast, BPDU/Root/Loop Guard, native-VLAN hardening |
| 5 | **Layer 2 & 3** | LACP EtherChannel, SVIs, routed ports, router-on-a-stick, DHCP + snooping |
| 6 | **Advanced Troubleshooting** | layered runbook + expected-output test matrix |
| 7 | **Network Redundancy** | HSRP load-sharing, dual uplinks, dual WAN, EtherChannel |
| 8 | **High Availability** | dual-ISP with IP SLA object tracking, deterministic failover drills |
| 9 | **VPN Technologies** | site-to-site GRE-over-IPsec carrying OSPF, primary/backup tunnels |
| 10 | **Network Automation** | Netmiko backup/deploy/audit, Ansible baseline, NAPALM state validation |
| 11 | **Enterprise Design** | addressing/VLAN plan, segmentation, security hardening, operability |

## Repository layout

```
enterprise-network-design/
├── README.md
├── diagrams/            reference topology image (+ your build screenshots)
├── topology/            logical topology & layer model
├── docs/                design docs (01–10): overview, addressing, VLAN, routing,
│                        redundancy/HA, VPN, security, troubleshooting, automation,
│                        and the Packet Tracer build guide
├── configs/             full paste-ready IOS configs for all 10 devices
├── verification/        show-command + failover test matrix with expected output
└── automation/          Netmiko + Ansible + NAPALM (inventory-driven)
```

## Quick start (Packet Tracer)

1. Read [`docs/02-ip-addressing-plan.md`](docs/02-ip-addressing-plan.md) and
   [`topology/topology.md`](topology/topology.md).
2. Follow [`docs/10-packet-tracer-build-guide.md`](docs/10-packet-tracer-build-guide.md)
   to place devices, add the HWIC-2T serial modules, and cable exactly as listed.
3. Paste each [`configs/<DEVICE>.cfg`](configs/) into the device CLI (top to bottom).
4. Validate with [`verification/show-commands.md`](verification/show-commands.md)
   and run the HA failover drills.

> **Note on the `.pkt` file:** the Packet Tracer save format is a proprietary binary
> that can only be produced inside the Packet Tracer application, so it is not
> generated here. The build guide + configs let you assemble an identical `.pkt` in
> ~30 minutes; save it to the repo root if you want to ship the binary too.

## Addressing at a glance

| Block | Use |
|-------|-----|
| `10.1.0.0/16` | HQ campus (VLAN 10/20/30/40/99) |
| `10.2.0.0/16` | Branch |
| `10.0.0.0/24`-ish `/30s` | internal routed links + transit |
| `172.16.12.0/30`, `172.16.13.0/30` | WAN serial |
| `10.100.0.0/29` | GRE overlay |
| `203.0.113.64/26` | enterprise public (BGP-advertised) |
| AS 65000 (ent) · 65001 (ISP1) · 65002 (ISP2) | BGP |

## Automation

```bash
cd automation
pip install -r requirements.txt
export NET_USER=netadmin NET_PASS='Str0ng-Admin!23' NET_SECRET='Enable-S3cret!'

python netmiko/backup_configs.py          # snapshot every device
python netmiko/audit_ospf.py              # assert all adjacencies FULL
ansible-playbook -i ansible/inventory.ini ansible/site.yml --check   # dry-run baseline
python napalm/validate.py                 # verify BGP/interfaces vs expected.yml
```
Run automation against real IOS / CML / GNS3 / EVE-NG (Packet Tracer's SSH is limited).

## Credentials used in the lab configs

`netadmin` / `Str0ng-Admin!23`, enable `Enable-S3cret!` — **lab values; rotate before
any real use.** SSHv2 only, VTY restricted to the management VLAN.

---

*Author: muttakin210 · Licensed MIT.*
