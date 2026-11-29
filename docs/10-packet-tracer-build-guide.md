# 10 — Packet Tracer Build Guide

> Target: **Cisco Packet Tracer 8.2+**. This guide tells you exactly which devices
> to drop, which modules to add, how to cable them, and how to load the configs.
> Allow ~30–40 minutes. A `.pkt` binary can't be generated outside the Packet Tracer
> app, so you build the canvas once from this guide and paste the configs.

## 0. Topology to replicate

![Packet Tracer topology — devices, ports and cabling](../diagrams/packet-tracer-topology.png)

Lay the devices out like this, then cable them using the exact ports in section 2.
Cable colors above: grey = copper straight, amber = copper crossover,
violet = EtherChannel (Po1), red dashed = serial WAN.

## 1. Drop these devices onto the canvas

| Label | Packet Tracer device | Notes |
|-------|----------------------|-------|
| ISP1, ISP2 | Router **2911** | internet cloud substitute |
| HQ1 | Router **2911** | onboard GE only |
| HQ2 | Router **2911** | **add HWIC-2T** (serial) |
| DST | Router **2911** | **add HWIC-2T** (serial) |
| BR  | Router **2911** | **add HWIC-2T** (serial) |
| SW1, SW2 | Switch **3560-24PS** | multilayer (L3) |
| SW3 | Switch **2960-24TT** | access |
| SWA | Switch **2960-24TT** | access |
| PC1, PC2, PCA, PCB, PCC | **PC** | end hosts |
| SRV | **Server** | DNS/web test host 10.1.30.10 |

### Adding the HWIC-2T serial module (HQ2, DST, BR)
1. Click the router → **Physical** tab.
2. Power **off** (click the power switch on the chassis image).
3. Drag **HWIC-2T** from the module list into an empty HWIC slot.
4. Power **on**. You now have `Serial0/0/0` and `Serial0/0/1`.

## 2. Cabling map (use the exact ports — the configs assume them)

**Internet / edge**
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| ISP1 | Gi0/0 | HQ1 | Gi0/0 | Copper straight |
| ISP2 | Gi0/0 | HQ2 | Gi0/0 | Copper straight |
| ISP2 | Gi0/1 | DST | Gi0/0 | Copper straight |

**Core**
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| HQ1 | Gi0/1 | HQ2 | Gi0/1 | Copper straight |
| HQ1 | Gi0/2 | SW1 | Gi0/1 | Copper straight |
| HQ2 | Gi0/2 | SW2 | Gi0/1 | Copper straight |
| DST | Gi0/1 | SW2 | Gi0/2 | Copper straight |

**Distribution / access (L2)**
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| SW1 | Fa0/23 | SW2 | Fa0/23 | Copper cross (EtherChannel Po1) |
| SW1 | Fa0/24 | SW2 | Fa0/24 | Copper cross (EtherChannel Po1) |
| SW1 | Fa0/1 | SW3 | Fa0/1 | Copper cross |
| SW2 | Fa0/1 | SW3 | Fa0/2 | Copper cross |
| DST | Gi0/2 | SWA | Gi0/1 | Copper straight |

**WAN (serial)**
| From | Port | To | Port | Cable |
|------|------|----|------|-------|
| HQ2 | Se0/0/0 | BR | Se0/0/0 | **Serial DCE** (clock on HQ2) |
| DST | Se0/0/0 | BR | Se0/0/1 | **Serial DCE** (clock on DST) |

**Hosts**
| Host | To | Port |
|------|----|------|
| PC1 | SW3 Fa0/10 | Copper straight |
| PC2 | SW3 Fa0/11 | Copper straight |
| SRV | SWA Fa0/1 | Copper straight |
| PCA | SWA Fa0/2 | Copper straight |
| PCB | SWA Fa0/3 | Copper straight |
| PCC | BR  Gi0/0  | Copper straight |

> Serial DCE: the end with the little clock icon must be the side that has
> `clock rate` in the config (HQ2 and DST). If you cabled it the other way,
> just move `clock rate 2000000` to whichever side shows DCE.

## 3. Load the configs

For each device: click it → **CLI** tab → press Enter → paste the matching file
from `configs/<DEVICE>.cfg` **top to bottom**. The files start at `enable`, drop to
exec to generate the SSH key, re-enter config mode, and end with `write memory`.

**Recommended load order** (so neighbors are ready as adjacencies form):
1. ISP1, ISP2
2. HQ1, HQ2, DST
3. SW1, SW2
4. SW3, SWA
5. BR
6. Hosts (set PC1/PC2/PCA/PCB/PCC to **DHCP**; set SRV static 10.1.30.10/24 gw 10.1.30.1)

## 4. Host settings

| Host | IP config | Gateway |
|------|-----------|---------|
| PC1 | DHCP | (auto) 10.1.10.1 |
| PC2 | DHCP | (auto) 10.1.20.1 |
| PCA | DHCP | (auto) 10.1.40.1 |
| PCB | DHCP | (auto) 10.1.40.1 |
| PCC | DHCP | (auto) 10.2.10.1 |
| SRV | Static 10.1.30.10 /24 | 10.1.30.1 — enable DNS service, add A record `srv.entnet.local` |

## 5. First-light checks (in order)

1. `show ip interface brief` on every device — all used links **up/up**.
2. `show etherchannel summary` on SW1/SW2 — Po1 = `(SU)` with both ports `P`.
3. `show spanning-tree vlan 10` — SW1 is root; one SW3 uplink `BLK`.
4. `show standby brief` on SW1/SW2 — HSRP `Active`/`Standby` as designed.
5. `show ip ospf neighbor` — full adjacencies incl. BR over Tunnel0/1.
6. `show ip bgp summary` on HQ1/HQ2/DST — eBGP + iBGP `Established`.
7. `show crypto isakmp sa` / `show crypto ipsec sa` on HQ2/DST/BR — VPN up.
8. From PC1: `ping 10.2.10.10` (branch), `ping 8.8.8.8` (internet), `ping 10.1.30.10`.

If any step fails, go to `docs/08-troubleshooting-runbook.md`.

## 6. Save

`File → Save As → enterprise-network-design.pkt` and drop that file into the repo
root (it is git-ignored by size by default — remove it from `.gitignore` if you
want to commit it).
