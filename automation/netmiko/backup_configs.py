#!/usr/bin/env python3
"""Backup running-config from every device in inventory.yaml.

Usage:
    export NET_USER=netadmin NET_PASS=... NET_SECRET=...
    python backup_configs.py [--out backups]

Writes backups/<name>-<YYYYmmdd-HHMMSS>.cfg and prints a summary.
Read-only on the devices (only `show running-config`).
"""
from __future__ import annotations
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoBaseException


def load_inventory(path: Path) -> dict:
    with path.open() as fh:
        return yaml.safe_load(fh)


def creds() -> dict:
    try:
        return {
            "username": os.environ["NET_USER"],
            "password": os.environ["NET_PASS"],
            "secret": os.environ.get("NET_SECRET", os.environ["NET_PASS"]),
        }
    except KeyError as exc:
        sys.exit(f"Missing environment variable: {exc}. Set NET_USER/NET_PASS[/NET_SECRET].")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default=Path(__file__).resolve().parents[1] / "inventory.yaml")
    ap.add_argument("--out", default="backups")
    args = ap.parse_args()

    inv = load_inventory(Path(args.inventory))
    base = inv.get("defaults", {})
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    ok, failed = 0, 0
    for dev in inv["devices"]:
        conn_args = {
            "device_type": base.get("device_type", "cisco_ios"),
            "host": dev["host"],
            **creds(),
            "fast_cli": False,
        }
        try:
            with ConnectHandler(**conn_args) as conn:
                conn.enable()
                running = conn.send_command("show running-config")
            target = out_dir / f"{dev['name']}-{stamp}.cfg"
            target.write_text(running)
            print(f"[ok]   {dev['name']:5} -> {target}")
            ok += 1
        except NetmikoBaseException as exc:
            print(f"[FAIL] {dev['name']:5} {dev['host']}: {exc}")
            failed += 1

    print(f"\nDone: {ok} ok, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
