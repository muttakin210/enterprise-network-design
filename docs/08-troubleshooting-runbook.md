# 08 — Advanced Troubleshooting Runbook

A structured, layer-by-layer method plus the specific gotchas in this design.

## Method (always top-down or bottom-up, never random)

1. **Define** the symptom precisely (who, to where, what error).
2. **Isolate** the layer: can hosts reach their gateway? the gateway reach the next hop?
3. **Use `show` before `debug`.** Confirm state, then watch events.
4. **Change one thing**, re-test, document.

## L1/L2

| Symptom | Likely cause | Commands |
|---------|-------------|----------|
| Link down | wrong port / shutdown / cable type | `show ip int brief`, `show interface status` |
| EtherChannel not forming | mismatched mode/allowed-vlan/duplex | `show etherchannel summary`, `show run int range` |
| VLAN not passing trunk | not in `allowed vlan`, native mismatch | `show interfaces trunk` |
| STP loop / flapping | missing BPDU guard, duplicate root | `show spanning-tree`, `show spanning-tree inconsistentports` |
| Host no DHCP | snooping untrusted uplink, no helper on active SVI | `show ip dhcp snooping binding`, `show ip dhcp binding` |

## HSRP

| Symptom | Cause | Commands |
|---------|-------|----------|
| Both Active | SVIs can't hear each other (trunk/VLAN down) | `show standby`, `show interfaces trunk` |
| No failover | missing `preempt` or tracking | `show standby`, `show track` |
| Wrong router active | priority/preempt mismatch | `show standby brief` |

## OSPF

| Symptom | Cause | Commands |
|---------|-------|----------|
| Neighbor stuck INIT | one-way hello, auth mismatch | `show ip ospf neighbor`, `show ip ospf interface` |
| Neighbor stuck EXSTART | MTU mismatch (tunnels!) | check `ip mtu 1400` both tunnel ends |
| Adjacency flaps | duplicate RID, timer mismatch | `show ip ospf`, `debug ip ospf adj` |
| No inter-area summary | `area range` on wrong ABR/area | `show ip ospf`, `show ip route ospf` |
| Default not learned | `default-information originate` missing/route absent | `show ip route 0.0.0.0` on edge |

## BGP

| Symptom | Cause | Commands |
|---------|-------|----------|
| Neighbor Idle/Active | L3 unreachable, wrong remote-as, ACL dropping 179 | `show ip bgp summary`, `show run \| sec bgp` |
| iBGP route not installed | next-hop unreachable (needs `next-hop-self`) | `show ip bgp`, `show ip route <nh>` |
| Prefix not advertised | no matching route for `network` stmt | add `ip route ... Null0` |
| Traffic engineering wrong | local-pref / prepend applied on wrong direction | `show route-map`, `show ip bgp <prefix>` |

## VPN (IPsec/GRE)

| Symptom | Cause | Commands |
|---------|-------|----------|
| ISAKMP not up | pre-shared key / peer address / policy mismatch | `show crypto isakmp sa`, `debug crypto isakmp` |
| IPsec SA no packets | crypto ACL (interesting traffic) mismatch | `show crypto ipsec sa`, check `VPN-GRE` ACL |
| Tunnel up, no routes | OSPF not enabled on Tunnel / MTU | `show ip ospf neighbor`, `ip mtu 1400` |
| Works then drops | SA lifetime / flapping serial | `show crypto session`, `show interface serial` |

## NAT

| Symptom | Cause | Commands |
|---------|-------|----------|
| No Internet from hosts | missing `ip nat inside/outside` or ACL | `show ip nat translations`, `show ip nat statistics` |
| Return traffic asymmetry | two NAT exits, no state on return path | prefer one exit via routing, or PBR |

## Fast triage one-liners

```
show ip interface brief | exclude unassigned
show ip route summary
show ip ospf neighbor
show ip bgp summary
show standby brief
show etherchannel summary
show crypto session brief
```
