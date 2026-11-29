# IP Addressing & Naming Plan

Enterprise AS: **65000** · ISP1 AS: **65001** · ISP2 AS: **65002**

## 1. Device roles & loopbacks (Router-IDs)

| Device | Role | Model (PT) | Loopback0 / RID |
|--------|------|-----------|-----------------|
| ISP1 | Internet provider 1 (eBGP peer) | 2911 | 10.255.0.1/32 |
| ISP2 | Internet provider 2 (eBGP peer) | 2911 | 10.255.0.2/32 |
| HQ1  | HQ core / Internet edge (ISP1) | 2911 | 10.255.255.1/32 |
| HQ2  | HQ core / Internet edge (ISP2) + WAN | 2911 | 10.255.255.2/32 |
| DST  | DMZ / server edge + WAN (ISP2 #2) | 2911 | 10.255.255.3/32 |
| BR   | Branch router (WAN + GRE/IPsec) | 2911 | 10.255.255.4/32 |
| SW1  | Distribution L3 (HSRP, OSPF) | 3560 | 10.255.255.11/32 |
| SW2  | Distribution L3 (HSRP, OSPF) | 3560 | 10.255.255.12/32 |
| SW3  | Access L2 (HQ users) | 2960 | — (VLAN99 SVI) 10.1.99.13 |
| SWA  | Access L2 (servers / DMZ) | 2960 | — (VLAN99 SVI) 10.1.99.14 |

## 2. Public / ISP links (eBGP, /30)

| Link | Subnet | Near side | Far side |
|------|--------|-----------|----------|
| ISP1 — HQ1 | 203.0.113.0/30 | ISP1 .1 | HQ1 .2 |
| ISP2 — HQ2 | 198.51.100.0/30 | ISP2 .1 | HQ2 .2 |
| ISP2 — DST | 198.51.100.4/30 | ISP2 .5 | DST .6 |

Enterprise provider-independent (PI) block advertised via BGP: **203.0.113.64/26**
(used for NAT/PAT public pool + published services).

## 3. Internal campus point-to-point links (OSPF area 0, /30)

| Link | Subnet | A side | B side |
|------|--------|--------|--------|
| HQ1 — HQ2 | 10.0.12.0/30 | HQ1 .1 | HQ2 .2 |
| HQ1 — SW1 | 10.0.1.0/30  | HQ1 .1 | SW1 .2 |
| HQ2 — SW2 | 10.0.2.0/30  | HQ2 .1 | SW2 .2 |
| HQ1 — SW2 | 10.0.3.0/30  | HQ1 .1 | SW2 .2 |
| HQ2 — SW1 | 10.0.4.0/30  | HQ2 .1 | SW1 .2 |
| HQ1 — DST | 10.0.13.0/30 | HQ1 .1 | DST .2 |

## 4. WAN links (private WAN, OSPF area 2 over GRE/IPsec, /30)

| Link | Subnet | A side | B side |
|------|--------|--------|--------|
| HQ2 — BR (WAN primary) | 172.16.12.0/30 | HQ2 .1 | BR .2 |
| DST — BR (WAN backup)  | 172.16.13.0/30 | DST .1 | BR .2 |
| GRE Tunnel0 HQ2—BR | 10.100.0.0/30 | HQ2 .1 | BR .2 |
| GRE Tunnel1 DST—BR | 10.100.0.4/30 | DST .5 | BR .6 |

## 5. Campus VLANs (HQ)

| VLAN | Name | Subnet | Gateway (HSRP VIP) | Active / Standby |
|------|------|--------|--------------------|------------------|
| 10 | DATA | 10.1.10.0/24 | 10.1.10.1 | SW1 / SW2 |
| 20 | SALES | 10.1.20.0/24 | 10.1.20.1 | SW2 / SW1 |
| 30 | SERVERS | 10.1.30.0/24 | 10.1.30.1 (on DST) | DST |
| 40 | DMZ | 10.1.40.0/24 | 10.1.40.1 (on DST) | DST |
| 99 | MGMT | 10.1.99.0/24 | 10.1.99.1 | SW1 / SW2 |
| 999 | NATIVE-PARK | — | — | trunk native, unused |

## 6. Branch LAN

| VLAN | Name | Subnet | Gateway |
|------|------|--------|---------|
| 10 | BR-DATA | 10.2.10.0/24 | 10.2.10.1 (on BR) |

## 7. Host addressing (static or DHCP)

| Host | VLAN | Address | Gateway |
|------|------|---------|---------|
| PC1 | 10 | DHCP (10.1.10.10+) | 10.1.10.1 |
| PC2 | 20 | DHCP (10.1.20.10+) | 10.1.20.1 |
| PCA | 40 | DHCP (10.1.40.10+) | 10.1.40.1 |
| PCB | 40 | DHCP (10.1.40.11+) | 10.1.40.1 |
| SRV | 30 | 10.1.30.10 (static) | 10.1.30.1 |
| PCC | 10 (branch) | DHCP (10.2.10.10+) | 10.2.10.1 |

DHCP is served from **DST** (central) with `ip helper-address` on distribution SVIs,
or locally per device — see configs.
