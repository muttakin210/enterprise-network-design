#!/usr/bin/env python3
"""Validate live network state against expected.yml using NAPALM getters.

Checks, per device in expected.yml:
  * BGP neighbors in `bgp_neighbors_up` are established (is_up)
  * interfaces in `interfaces_up` are up

Exit non-zero on any mismatch -> drop-in for CI after a change.

Usage:
    export NET_USER=netadmin NET_PASS=... NET_SECRET=...
    python validate.py
"""
from __future__ import annotations
import os
import sys
from pathlib import Path

import yaml
from napalm import get_network_driver

INV = yaml.safe_load((Path(__file__).resolve().parents[1] / "inventory.yaml").open())
EXPECT = yaml.safe_load((Path(__file__).resolve().parent / "expected.yml").open())
HOST_BY_NAME = {d["name"]: d["host"] for d in INV["devices"]}


def check_device(name: str, intent: dict) -> list[str]:
    problems: list[str] = []
    driver = get_network_driver("ios")
    dev = driver(
        hostname=HOST_BY_NAME[name],
        username=os.environ["NET_USER"],
        password=os.environ["NET_PASS"],
        optional_args={"secret": os.environ.get("NET_SECRET", os.environ["NET_PASS"])},
    )
    dev.open()
    try:
        if "interfaces_up" in intent:
            live = dev.get_interfaces()
            for intf in intent["interfaces_up"]:
                if not live.get(intf, {}).get("is_up"):
                    problems.append(f"{name}: interface {intf} is DOWN/absent")
        if "bgp_neighbors_up" in intent:
            bgp = dev.get_bgp_neighbors()
            peers = bgp.get("global", {}).get("peers", {})
            for nbr in intent["bgp_neighbors_up"]:
                if not peers.get(nbr, {}).get("is_up"):
                    problems.append(f"{name}: BGP neighbor {nbr} not established")
    finally:
        dev.close()
    return problems


def main() -> int:
    all_problems: list[str] = []
    for name, intent in EXPECT.items():
        if name not in HOST_BY_NAME:
            all_problems.append(f"{name}: not in inventory")
            continue
        try:
            found = check_device(name, intent)
        except Exception as exc:  # noqa: BLE001 - surface any driver error
            found = [f"{name}: error {exc}"]
        if found:
            all_problems.extend(found)
        else:
            print(f"[ok] {name}: compliant")

    if all_problems:
        print("\nCOMPLIANCE FAILURES:")
        for p in all_problems:
            print("  - " + p)
        return 1
    print("\nAll devices compliant.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
