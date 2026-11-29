# Physical / Logical Topology

```
                         ┌───────────────────────┐
                         │        INTERNET        │
                         │   (ISP1 AS65001  /     │
                         │    ISP2 AS65002)       │
                         └──┬──────────┬───────┬──┘
              203.0.113.0/30│          │198.51.100.0/30
                            │          │       │198.51.100.4/30
                        ┌───┴──┐   ┌───┴──┐ ┌──┴───┐
                        │ HQ1  │───│ HQ2  │ │ DST  │──────┐ 10.1.30/40
                        │(edge)│10.│(edge)│ │(DMZ) │   ┌──┴──┐
                        └┬──┬──┘0.1└┬──┬──┘ └┬────┬┘   │ SWA │─ PCA
                  10.0.1 │  │ 2.0/30 │  │     │WAN │    └──┬──┘─ PCB
                     /30 │  └───┐ ┌──┘  │     │172 │       └──── SRV
                         │      │ │     │     │.16 │
                       ┌─┴──┐  ┌┴─┴─┐   │     └─┬──┘
                 Po1   │SW1 │══│SW2 │   │       │ WAN
           (LACP) ═════│(L3)│  │(L3)│   │   ┌───┴──┐
                       └─┬──┘  └─┬──┘   └───│  BR  │── PCC (10.2.10/24)
                         │       │   GRE/   │branch│
                         └──┬────┘   IPsec  └──────┘
                          ┌─┴──┐
                          │SW3 │ (L2 access)
                          └┬──┬┘
                         PC1  PC2
                       (V10) (V20)
```

## Layer model

- **Internet edge / Core:** HQ1, HQ2, DST — dual-homed to two ISPs, eBGP + iBGP,
  NAT/PAT, default-route origination into the campus.
- **Distribution (collapsed core):** SW1, SW2 — Layer-3 multilayer switches.
  Inter-VLAN routing, HSRP first-hop redundancy, OSPF to the core, RPVST+ roots,
  LACP EtherChannel between them.
- **Access:** SW3 (campus users), SWA (servers/DMZ) — Layer-2, PortFast,
  BPDU Guard, port-security, DHCP snooping.
- **WAN / Branch:** BR dual-homed into a private WAN (to HQ2 and DST), protected
  GRE-over-IPsec overlay carrying OSPF (area 2), summarized at the HQ ABRs.

## Redundancy / HA summary

| Layer | Mechanism |
|-------|-----------|
| First hop (host gateway) | HSRP v2 with preempt + uplink tracking (SW1/SW2) |
| Distribution interconnect | LACP EtherChannel (Po1) |
| L2 loop prevention | RPVST+ with per-VLAN root placement, Root/BPDU Guard |
| Core routing | OSPF ECMP + fast hellos; iBGP full mesh among edges |
| Internet | Dual ISP, BGP local-pref (inbound) + AS-path prepend (outbound) |
| WAN / Branch | Dual WAN paths (HQ2 primary, DST backup) via OSPF cost |
| Device mgmt | Out-of-band VLAN99, SSH only, AAA |

> The reference diagram shipped with this project is `diagrams/reference-topology.png`
> (the original requirement sketch). `diagrams/` also holds the build screenshots
> once you assemble it in Packet Tracer.
