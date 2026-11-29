#!/usr/bin/env python3
"""Idempotently push a VLAN (id + name) to the access/distribution switches.

Usage:
    export NET_USER=netadmin NET_PASS=... NET_SECRET=...
    python deploy_vlans.py --vlan 50 --name GUEST [--apply]

Without --apply it is a dry-run (prints the config it *would* send).
Only touches switches (roles access / distribution-l3).
"""
from __future__ import annotations
import argparse
import os
from pathlib import Path

import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoBaseException

SWITCH_ROLES = {"access", "distribution-l3"}


def creds() -> dict:
    return {
        "username": os.environ["NET_USER"],
        "password": os.environ["NET_PASS"],
        "secret": os.environ.get("NET_SECRET", os.environ["NET_PASS"]),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vlan", type=int, required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--apply", action="store_true", help="actually push (default: dry-run)")
    args = ap.parse_args()

    cfg = [f"vlan {args.vlan}", f" name {args.name}"]
    inv = yaml.safe_load((Path(__file__).resolve().parents[1] / "inventory.yaml").open())
    base = inv.get("defaults", {})

    for dev in inv["devices"]:
        if dev["role"] not in SWITCH_ROLES:
            continue
        print(f"\n=== {dev['name']} ({dev['host']}) ===")
        if not args.apply:
            print("  DRY-RUN would send:")
            print("    " + "\n    ".join(cfg))
            continue
        try:
            with ConnectHandler(device_type=base.get("device_type", "cisco_ios"),
                                host=dev["host"], **creds(), fast_cli=False) as conn:
                conn.enable()
                out = conn.send_config_set(cfg)
                conn.save_config()
            print("  applied + saved")
        except NetmikoBaseException as exc:
            print(f"  [FAIL] {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
