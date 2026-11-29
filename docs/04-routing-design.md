# 04 — Routing Design (OSPF + BGP)

## Interior: OSPF process 1, multi-area

```
        Area 0 (backbone)                     Area 2 (WAN/branch)
  HQ1 ── HQ2 ── DST ── SW2 ── SW1        HQ2 ─(Tun0)─ BR ─(Tun1)─ DST
   (loopbacks, routed /30s, SVIs)         (GRE-over-IPsec, branch LAN)
```

Design choices:
- **`auto-cost reference-bandwidth 10000`** everywhere (consistent cost @ 10G scale).
- **`ip ospf network point-to-point`** on all /30 links and tunnels → no DR/BDR
  election, faster adjacency, no broadcast overhead.
- **MD5 authentication** on area 0 (`area 0 authentication message-digest`
  + per-interface `message-digest-key 1`).
- **Passive interfaces** on loopbacks and user SVIs (advertise the subnet, send no
  hellos where there are no routers).
- **ABRs HQ2 and DST** bridge area 0 ⇄ area 2 and **summarize** at the boundary:
  - `area 2 range 10.2.0.0/16` → branch appears as one Type-3 LSA in the backbone.
  - `area 0 range 10.1.0.0/16` → the whole campus appears as one route to the branch.
- **Default route** is injected into OSPF by the Internet edges with
  `default-information originate metric-type 1` and tiered metrics
  (HQ1=10 < HQ2=20 < DST=30) so the campus deterministically prefers HQ1,
  then HQ2, then DST.

## Exterior: BGP AS 65000

- **eBGP** sessions: HQ1↔ISP1 (65001), HQ2↔ISP2 (65002), DST↔ISP2 (65002, 2nd link).
- **iBGP full mesh** HQ1/HQ2/DST over **loopbacks** (`update-source Loopback0`,
  `next-hop-self`) — loopbacks are reachable via OSPF, so iBGP stays up even if a
  physical link fails.
- **Advertisement:** the PI block `203.0.113.64/26` via a `network` statement backed
  by a `Null0` static (so BGP always has the route to originate).

### Traffic engineering

| Direction | Goal | Lever |
|-----------|------|-------|
| Outbound (enterprise → Internet) | prefer ISP1 | `route-map PREFER-ISP1-IN` sets **local-preference 200** on HQ1 |
| Inbound (Internet → enterprise) | prefer ISP1 | `route-map PREPEND-OUT` **AS-path prepends** 65000 on the ISP2 links so the ISP2 path is longer |
| Failover | automatic | if ISP1/HQ1 drops, local-pref/prepend no longer apply and ISP2 carries all traffic |

## OSPF ⇄ BGP interaction

The interior is pure OSPF; BGP lives only at the edge. Internet reachability enters
the campus as the **OSPF default route**, not by redistributing the full table —
keeping the IGP small and stable. Enterprise public services are reachable inbound
because the `/26` is advertised via BGP from all three edges.
