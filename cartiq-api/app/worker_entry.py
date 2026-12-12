"""Subworker entry point for CartIQ agent tasks.

Starts a fastworker subworker that connects to the control plane and executes
agent tasks defined in agents.handlers.

Usage:
    python worker_entry.py                     # use env defaults
    python worker_entry.py --worker-id sw1     # with custom worker ID

Environment variables:
    FASTWORKER_CONTROL_PLANE_ADDRESS  default: tcp://127.0.0.1:5555
    FASTWORKER_DISCOVERY_ADDRESS      default: tcp://127.0.0.1:5550
    FASTWORKER_WORKER_CONCURRENCY     default: 4
"""

import argparse
import os
import sys

import sentry_sdk
from dotenv import load_dotenv

load_dotenv()

sentry_sdk.init(
    dsn=os.getenv("GLITCHTIP_DSN"),
    environment=os.getenv("DEPLOYMENT_ENV"),
    traces_sample_rate=float(os.getenv("GLITCHTIP_TRACES_SAMPLE_RATE", "1.0")),
    profiles_sample_rate=float(os.getenv("GLITCHTIP_PROFILES_SAMPLE_RATE", "1.0")),
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CartIQ subworker")
    parser.add_argument("--worker-id", default=f"worker-{os.getpid()}")
    parser.add_argument(
        "--control-plane-address",
        default=os.getenv("FASTWORKER_CONTROL_PLANE_ADDRESS", "tcp://127.0.0.1:5555"),
    )
    parser.add_argument("--discovery-address", default=os.getenv("FASTWORKER_DISCOVERY_ADDRESS", "tcp://127.0.0.1:5550"))
    parser.add_argument("--task-modules", nargs="*", default=["agents.handlers"])
    parser.add_argument("--concurrency", type=int, default=int(os.getenv("FASTWORKER_WORKER_CONCURRENCY", "4")))

    args = parser.parse_args()

    # Delegate to fastworker subworker
    from fastworker.cli import start_subworker

    start_subworker(args)
