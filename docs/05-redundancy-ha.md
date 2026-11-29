# 05 — Redundancy & High Availability

Every tier has a planned failure response. Nothing in the forwarding path is a
single point of failure.

## 1. First-hop (host gateway) — HSRP v2

- One virtual IP per user VLAN; hosts point at the VIP, never a real switch IP.
- **Load sharing:** SW1 is Active for V10/V99, SW2 Active for V20 → both boxes
  forward in steady state.
- **Preempt + delay 30s:** a recovered switch reclaims Active, but only after OSPF/
  uplinks settle (avoids black-holing during boot).
- **Interface tracking:** `standby 10 track Gi0/1 20` drops priority by 20 if the
  uplink to the core fails, handing Active to the peer that still has a path up.

## 2. Distribution interconnect — LACP EtherChannel

Po1 (2× Fa) means a single member failure halves bandwidth but never breaks the
link or triggers an STP topology change.

## 3. L2 topology — RPVST+

Redundant SW3 uplinks (to SW1 **and** SW2); RSTP keeps one forwarding and one
blocking, failing over in well under a second. Root placement matches HSRP so the
active path is also the root path.

## 4. Core routing — OSPF

- Dual routed uplinks (SW1→HQ1, SW2→HQ2) plus the SW1↔SW2 transit SVI give at least
  two L3 paths from any distribution switch to the core.
- Point-to-point OSPF + consistent reference-bandwidth → fast, loop-free reconvergence
  and ECMP where costs tie.

## 5. Internet edge — dual ISP

- Two providers, three eBGP sessions (ISP1 via HQ1; ISP2 via HQ2 and DST).
- **IP SLA + object tracking** on the default static: HQ1 pings the ISP1 next hop
  every 5s; if it fails, `track 1` withdraws HQ1's default and the campus shifts to
  HQ2/ISP2 automatically — this catches "link up but ISP dead" grey failures that a
  line-protocol check would miss.
- BGP local-pref/prepend converge the remaining traffic onto the surviving provider.

## 6. WAN / Branch

- BR is dual-homed: primary serial to HQ2, backup serial to DST, each with its own
  GRE-over-IPsec tunnel in OSPF area 2.
- The backup tunnel (via DST) carries `ip ospf cost 500` so it is used **only** when
  the primary is down; recovery is automatic via OSPF.

## HA summary table

| Failure | Detected by | Recovery | Expected impact |
|---------|-------------|----------|-----------------|
| Access uplink | RSTP | alternate port forwards | sub-second |
| Po1 member | LACP | surviving member | none (reduced BW) |
| Distribution switch | HSRP + OSPF | peer becomes Active | a few packets |
| Core router | OSPF | reroute via peer | < ~5s |
| ISP / Internet link | IP SLA track + BGP | other ISP | a few seconds |
| WAN primary | OSPF cost | backup tunnel | a few seconds |
