# 01 — Enterprise Network Design Overview

## Purpose

A single, buildable reference design that demonstrates **enterprise-grade** routing,
switching, redundancy, security, VPN, and automation on Cisco IOS — sized to run in
**Cisco Packet Tracer 8.x** but written the way it would be deployed on real gear.

## Business requirements (the design targets these)

1. **Dual-ISP Internet** with automatic failover and traffic engineering.
2. **No single point of failure** in the campus core/distribution.
3. **Sub-second-ish host failover** for default gateway (FHRP).
4. **Segmentation** of users, sales, servers and DMZ by VLAN + ACL.
5. **Secure branch connectivity** over an untrusted/limited WAN (encrypted overlay).
6. **Scalable routing** — multi-area OSPF internally, BGP at the edge.
7. **Operable at scale** — SSH/AAA management and config automation.

## Topic-to-implementation map

| Required topic | Where it lives |
|----------------|----------------|
| Advanced Routing | `docs/04-routing-design.md`, all router configs (OSPF⇄BGP, redistribution, default origination) |
| Advanced OSPF | Multi-area (0/2), MD5 auth, ABR summarization, passive-interface, reference-bandwidth, fast-hello |
| BGP Routing | HQ1/HQ2/DST eBGP to ISPs + iBGP mesh; local-pref, AS-path prepend, next-hop-self, network advertisement |
| Advanced VLAN & STP | SW1/SW2/SW3/SWA — VLAN design, RPVST+, root placement, PortFast, BPDU/Root/Loop Guard |
| Layer 2 & Layer 3 Tech | LACP EtherChannel, trunks, SVIs, routed ports, router-on-a-stick (DST), DHCP |
| Advanced Troubleshooting | `docs/08-troubleshooting-runbook.md` + `verification/show-commands.md` |
| Network Redundancy | HSRP, EtherChannel, dual uplinks, dual WAN |
| High Availability | Dual ISP + FHRP + redundant core + object tracking |
| VPN Technologies | `docs/06-vpn-design.md` — GRE-over-IPsec site-to-site (HQ↔Branch) |
| Network Automation | `automation/` — Netmiko, Ansible, NAPALM |
| Enterprise Network Design | this document + `docs/03-vlan-plan.md` + addressing plan |

## Design principles applied

- **Deterministic paths:** HSRP active role and STP root co-located per VLAN to avoid
  traffic crossing the inter-distribution link unnecessarily.
- **Fail closed at the edge, fail open inside:** infrastructure ACLs on ISP links;
  OSPF ECMP internally.
- **Least privilege management:** dedicated MGMT VLAN 99, SSHv2, AAA, VTY ACL.
- **Summarize at boundaries:** campus (10.1.0.0/16) and branch (10.2.0.0/16) are
  summarized at OSPF area borders to keep tables small and stable.

## How to use this repo

1. Read `topology/topology.md` and `docs/02-ip-addressing-plan.md`.
2. Build the topology in Packet Tracer using `docs/10-packet-tracer-build-guide.md`.
3. Paste each device file from `configs/` (they are full running-configs).
4. Validate with `verification/show-commands.md` and the test matrix.
5. (Real gear / CML) run the automation in `automation/`.
