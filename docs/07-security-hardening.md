# 07 — Security Hardening

Defense-in-depth from the device plane to the data plane.

## Device / management plane

| Control | Config |
|---------|--------|
| No plaintext passwords | `service password-encryption`, `enable secret`, `secret` on users |
| Named admin + AAA | `username netadmin … secret`, `aaa new-model`, local authn/authz |
| SSH only (v2) | `ip ssh version 2`, `transport input ssh`, RSA 1024 key, `no` telnet |
| Mgmt-plane ACL | `access-class 20 in` on VTY → only VLAN 99 may SSH |
| Brute-force guard | `login block-for 60 attempts 5 within 30` |
| Legal banner | `banner motd` on every device |
| Session hygiene | `exec-timeout`, `logging synchronous` on console |

## Layer 2 edge

| Threat | Control |
|--------|---------|
| Rogue switch / loop at edge | **BPDU Guard** + PortFast on access ports |
| Access switch hijacking root | **Root Guard** on distribution downlinks |
| MAC flooding / unknown hosts | **Port-security** (sticky, violation restrict) |
| Rogue DHCP server | **DHCP snooping** (trust only uplinks) |
| VLAN hopping | dedicated **native VLAN 999**, no DTP, prune allowed VLANs |
| Broadcast storms | **storm-control** on access ports |
| Unused ports | shut + parked in VLAN 999 |

## Layer 3 / edge

| Control | Where |
|---------|-------|
| Anti-spoofing / bogon drop inbound | `INET-IN` ACL on ISP-facing interfaces (deny RFC1918 sourced from Internet) |
| Permit only required returns | `established`, ICMP echo-reply/unreachable, BGP/ESP/ISAKMP |
| DMZ segmentation | `DMZ-TO-IN` ACL: DMZ may reach servers, is denied the internal campus |
| NAT/PAT | hides internal addressing behind the public edge |
| Routing authentication | OSPF MD5 (area 0) + PPP CHAP on WAN serial |
| VPN confidentiality/integrity | IPsec ESP AES-256 + SHA on branch overlay |

## What a real deployment would add

- TACACS+/RADIUS instead of local AAA, with command accounting.
- 802.1X / MAB port authentication at the access edge.
- Control-plane policing (CoPP) and infrastructure ACLs (iACL) at scale.
- Centralized syslog + NetFlow + NTP-authenticated time.
- Dynamic ARP Inspection + IP Source Guard alongside DHCP snooping.
