# 03 — VLAN, Trunking & STP Design

## VLAN inventory

| VLAN | Name | Scope | L3 gateway |
|------|------|-------|-----------|
| 10 | DATA | HQ users | HSRP on SW1/SW2 (10.1.10.1) |
| 20 | SALES | HQ users | HSRP on SW1/SW2 (10.1.20.1) |
| 30 | SERVERS | Data center | DST subif (10.1.30.1) |
| 40 | DMZ | DMZ users | DST subif (10.1.40.1) |
| 99 | MGMT | all switches | HSRP on SW1/SW2 (10.1.99.1) |
| 100 | TRANSIT | SW1↔SW2 L3 | routed SVI /30 |
| 999 | NATIVE-PARK | trunks native + unused ports | none (black hole) |

## Trunking rules

- Every trunk: `switchport trunk native vlan 999`, explicit `allowed vlan` list,
  `switchport mode trunk` (no DTP auto-negotiation to the access layer).
- Unused access ports are shut and parked in VLAN 999.
- Native VLAN 999 carries no data and has no SVI → mitigates VLAN hopping.

## Spanning Tree (RPVST+)

Rapid-PVST+ gives per-VLAN RSTP convergence. Root bridges are placed to match the
HSRP active gateway so the forwarding L2 path and the active L3 gateway are the
same switch (no tromboning across Po1):

| VLAN | Primary root | Secondary root | HSRP active |
|------|-------------|----------------|-------------|
| 10 | SW1 (pri 24576) | SW2 (28672) | SW1 |
| 99 | SW1 | SW2 | SW1 |
| 20 | SW2 (24576) | SW1 (28672) | SW2 |

### STP protection toolkit (where each is applied)

| Feature | Applied on | Protects against |
|---------|-----------|------------------|
| PortFast | access host ports (SW3, SWA) | slow host port-up |
| BPDU Guard | same access ports | a switch/hub plugged into an edge port |
| Root Guard | distribution downlinks to SW3 | an access switch becoming root |
| Loop Guard (default) | SW1/SW2 globally | unidirectional-link loops on blocked ports |
| Storm-control | access host ports | broadcast storms |

## EtherChannel

SW1↔SW2 bundle **Po1** uses **LACP** (`channel-group 1 mode active`) across
Fa0/23–24 as an 802.1Q trunk carrying VLANs 10,20,99,100. One logical link → STP
sees a single port → no blocked inter-distribution link, double the bandwidth,
and sub-second member failover.
