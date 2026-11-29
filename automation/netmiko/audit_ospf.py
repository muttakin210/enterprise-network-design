#!/usr/bin/env python3
"""Audit OSPF adjacencies across routers/L3 switches.

Flags any neighbor that is not FULL (or FULL/DR, FULL/BDR).
Exit code is non-zero if any adjacency is unhealthy -> usable in CI.

Usage:
    export NET_USER=netadmin NET_PASS=... NET_SECRET=...
    python audit_ospf.py
"""
from __future__ import annotations
import os
import re
import sys
from pathlib import Path

import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoBaseException

L3_ROLES = {"edge-core", "edge-core-abr", "dmz-edge-abr", "branch", "distribution-l3"}
HEALTHY = re.compile(r"\bFULL\b", re.IGNORECASE)


def creds() -> dict:
    return {
        "username": os.environ["NET_USER"],
        "password": os.environ["NET_PASS"],
        "secret": os.environ.get("NET_SECRET", os.environ["NET_PASS"]),
    }


def main() -> int:
    inv = yaml.safe_load((Path(__file__).resolve().parents[1] / "inventory.yaml").open())
    base = inv.get("defaults", {})
    unhealthy = 0

    for dev in inv["devices"]:
        if dev["role"] not in L3_ROLES:
            continue
        try:
            with ConnectHandler(device_type=base.get("device_type", "cisco_ios"),
                                host=dev["host"], **creds(), fast_cli=False) as conn:
                conn.enable()
                out = conn.send_command("show ip ospf neighbor")
        except (NetmikoBaseException, KeyError) as exc:
            print(f"[FAIL] {dev['name']}: {exc}")
            unhealthy += 1
            continue

        print(f"\n=== {dev['name']} ({dev['host']}) ===")
        lines = [l for l in out.splitlines() if l.strip() and "Neighbor ID" not in l]
        if not lines:
            print("  (no OSPF neighbors seen)")
            unhealthy += 1
            continue
        for line in lines:
            state = "OK " if HEALTHY.search(line) else "BAD"
            if state == "BAD":
                unhealthy += 1
            print(f"  [{state}] {line.strip()}")

    print(f"\nUnhealthy adjacencies/devices: {unhealthy}")
    return 1 if unhealthy else 0


if __name__ == "__main__":
    raise SystemExit(main())
