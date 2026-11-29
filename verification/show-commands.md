# Verification & Test Matrix

Run these after the build. Each row says **where**, **command**, and **what good
looks like**.

## A. Layer 1/2 — switching

| Where | Command | Expected |
|-------|---------|----------|
| SW1/SW2 | `show etherchannel summary` | `Po1(SU)` members `Fa0/23(P) Fa0/24(P)` |
| SW1 | `show spanning-tree vlan 10` | `This bridge is the root` |
| SW2 | `show spanning-tree vlan 20` | `This bridge is the root` |
| SW3 | `show spanning-tree vlan 10` | one uplink `Root FWD`, other `Altn BLK` |
| SW3 | `show port-security interface fa0/10` | `Secure-up`, sticky MAC learned |
| SW3 | `show ip dhcp snooping` | VLAN 10,20 snooped; trunks trusted |
| any sw | `show interfaces trunk` | native 999, allowed list correct |

## B. First-hop redundancy (HSRP)

| Where | Command | Expected |
|-------|---------|----------|
| SW1 | `show standby brief` | V10 **Active** (P), V20 Standby, V99 Active |
| SW2 | `show standby brief` | V20 **Active** (P), V10 Standby, V99 Standby |
| test | shut SW1 Gi0/1, `show standby vlan10` on SW2 | SW2 becomes Active (track decremented SW1) |

## C. Routing — OSPF

| Where | Command | Expected |
|-------|---------|----------|
| HQ1 | `show ip ospf neighbor` | HQ2, SW1 `FULL` |
| HQ2 | `show ip ospf neighbor` | HQ1, SW2, **BR via Tunnel0** `FULL` |
| HQ2 | `show ip ospf border-routers` / `show ip ospf` | flagged **ABR**, areas 0 and 2 |
| BR | `show ip route ospf` | default `O*E1`, campus as **inter-area `O IA 10.1.0.0/16`** (summarized) |
| SW1 | `show ip route ospf` | branch as `O IA 10.2.0.0/16` (summarized) |
| any | `show ip ospf interface gi0/1` | `Message digest authentication enabled` |

## D. Routing — BGP

| Where | Command | Expected |
|-------|---------|----------|
| HQ1 | `show ip bgp summary` | ISP1 (65001) + iBGP HQ2/DST `Established` |
| HQ1 | `show ip bgp` | routes from ISP1 have **LocPrf 200** |
| ISP1 | `show ip bgp 203.0.113.64` | best path **AS 65000** (short, via HQ1) |
| ISP2 | `show ip bgp 203.0.113.64` | AS-path shows **65000 65000 65000** (prepended) |
| HQ1 | `show ip route 8.8.8.8` | learned via BGP from ISP1 |

> Result: outbound Internet prefers **ISP1/HQ1** (local-pref); inbound Internet to
> the enterprise prefix also prefers **ISP1** (ISP2 path is prepended → longer).

## E. VPN (GRE-over-IPsec)

| Where | Command | Expected |
|-------|---------|----------|
| HQ2 | `show crypto isakmp sa` | peer 172.16.12.2 state `QM_IDLE`/ACTIVE |
| HQ2 | `show crypto ipsec sa` | `#pkts encaps`/`decaps` incrementing |
| BR | `show ip interface brief` | Tunnel0 up/up (primary), Tunnel1 up/up (backup) |
| BR | `show ip route ospf` | next-hop via **Tunnel0** (lower cost) |
| test | shut BR Se0/0/0, re-check route | path reconverges via **Tunnel1/DST** |

## F. High availability — failover drills

| Drill | Action | Pass criteria |
|-------|--------|---------------|
| ISP failover | shut HQ1 Gi0/0 (ISP1) | IP SLA track down → default via HQ2/ISP2; PC1 keeps `ping 8.8.8.8` |
| Core node loss | power off HQ1 | OSPF reroutes via HQ2/SW2; <~5 pkt loss |
| Gateway loss | power off SW1 | HSRP V10/V99 move to SW2; hosts keep gateway 10.1.10.1 |
| Dist link loss | shut Po1 | STP/OSPF reconverge; no loop |
| WAN primary loss | shut BR Se0/0/0 | branch reconverges to backup tunnel via DST |

## G. End-to-end reachability (from hosts)

| From | To | Expect |
|------|----|--------|
| PC1 (V10) | PCC 10.2.10.10 (branch) | success (via VPN overlay) |
| PC1 | SRV 10.1.30.10 | success |
| PC1 | 8.8.8.8 (Internet) | success (NAT/PAT) |
| PCA (DMZ V40) | 10.1.10.10 (campus) | **blocked** by `DMZ-TO-IN` ACL |
| PCA (DMZ V40) | SRV 10.1.30.10 | success (DMZ→servers permitted) |
| PCC (branch) | SRV 10.1.30.10 | success |

> On HQ1/HQ2: `show ip nat translations` should show PC public-mapped entries
> after an Internet ping.
