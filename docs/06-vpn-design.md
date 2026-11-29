# 06 — VPN Design (Site-to-Site GRE-over-IPsec)

## Why GRE-over-IPsec

The branch reaches HQ over a private WAN we treat as **untrusted**. Requirements:
encrypt branch↔HQ traffic **and** run a dynamic routing protocol across it for
automatic failover. Plain IPsec (crypto map) can't carry OSPF multicast hellos;
GRE can carry any protocol but isn't encrypted. **GRE-over-IPsec** gives both:
OSPF rides inside GRE, and IPsec encrypts the GRE packets.

## Building blocks

```
  OSPF (area 2)                 ┌──────── encrypted ────────┐
  10.100.0.0/30  ──►  GRE Tunnel0  ──►  IPsec ESP  ──►  Serial WAN  ──► BR
  (branch + campus routes)        (tunnel src/dst = serial /30 endpoints)
```

| Element | Value |
|---------|-------|
| IKE phase 1 | AES-256, SHA, pre-shared key, DH group 2, lifetime 86400 |
| IPsec phase 2 | ESP-AES-256 + ESP-SHA-HMAC, tunnel mode |
| Interesting traffic | `permit gre host <localWAN> host <remoteWAN>` |
| Overlay | GRE Tunnel0/1, `ip ospf network point-to-point`, `ip mtu 1400`, `ip tcp adjust-mss 1360` |

## Tunnels & failover

| Tunnel | Endpoints | OSPF cost | Role |
|--------|-----------|-----------|------|
| Tunnel0 | HQ2 10.100.0.1 ↔ BR 10.100.0.2 | default | **primary** |
| Tunnel1 | DST 10.100.0.5 ↔ BR 10.100.0.6 | 500 | backup |

Because both tunnels run OSPF in area 2, the branch automatically fails over to the
DST tunnel when the HQ2 path drops — no static tracking needed on the overlay.

## MTU / fragmentation note

GRE (24B) + IPsec ESP overhead shrinks the usable MTU. We set `ip mtu 1400` on the
tunnels and `ip tcp adjust-mss 1360` so TCP sessions (the common case) negotiate a
safe segment size and avoid black-holed large packets — a classic, easily-missed
VPN failure mode.

## Verify

```
show crypto isakmp sa      ! phase 1 up (QM_IDLE)
show crypto ipsec sa       ! encaps/decaps counters rising
show crypto session        ! UP-ACTIVE per peer
show ip ospf neighbor      ! BR FULL over Tunnel0 (and Tunnel1 backup)
```

## Real-world extensions (noted, not built here)

- **DMVPN** (mGRE + NHRP) to scale many branches without per-spoke tunnels.
- **IKEv2 + next-gen crypto** (AES-GCM) on modern IOS-XE.
- **Remote-access VPN** (AnyConnect/SSL) for roaming users terminating on HQ1.
