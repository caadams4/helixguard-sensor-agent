#!/usr/bin/env python3
"""Helix Guard host sensor agent."""

from __future__ import annotations

import argparse
import platform
import socket
import sys
import time
from pathlib import Path
from typing import Any

import requests
import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parent / "agent.yaml"


def load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Invalid configuration in {path}")
    return data


def collect_host_snapshot() -> dict[str, Any]:
    return {
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "machine": platform.machine(),
    }


def build_envelope(config: dict[str, Any], snapshot: dict[str, Any]) -> dict[str, Any]:
    return {
        "source": "helixguard-sensor-agent",
        "cohort": config.get("cohort"),
        "host": snapshot,
    }


def post_telemetry(api_url: str, token: str, payload: dict[str, Any]) -> int:
    response = requests.post(
        f"{api_url.rstrip('/')}/v1/ingest",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "HelixGuard-SensorAgent/1.0",
        },
        json=payload,
        timeout=30,
    )
    return response.status_code


def run_once(config: dict[str, Any]) -> int:
    api_url = str(config["api_url"])
    token = str(config["HELIX_INGEST_TOKEN"])
    snapshot = collect_host_snapshot()
    payload = build_envelope(config, snapshot)
    status = post_telemetry(api_url, token, payload)
    print(f"ingest status={status} host={snapshot['hostname']}")
    return 0 if 200 <= status < 300 else 1


def run_loop(config: dict[str, Any]) -> int:
    interval = int(config.get("poll_interval_seconds", 60))
    while True:
        run_once(config)
        time.sleep(interval)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Helix Guard host sensor agent")
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Path to agent.yaml",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Send one telemetry envelope and exit",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    config = load_config(args.config)
    if args.once:
        return run_once(config)
    return run_loop(config)


if __name__ == "__main__":
    raise SystemExit(main())
