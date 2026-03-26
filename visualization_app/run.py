#!/usr/bin/env python3
"""Entry point for running the self-owned visualization app."""
import argparse
import sys
from pathlib import Path

import uvicorn


REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def main():
    parser = argparse.ArgumentParser(description="Run scMR Visualization Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", "-p", type=int, default=8000, help="Port to bind to")
    parser.add_argument(
        "--workers",
        "-w",
        type=int,
        default=1,
        help="Number of workers (keep at 1 for <2GB memory)",
    )
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")

    args = parser.parse_args()

    print(f"""
╔═══════════════════════════════════════════════════════════════╗
║          scMR Visualization Application                       ║
╠═══════════════════════════════════════════════════════════════╣
║  Host:     {args.host:<50} ║
║  Port:     {args.port:<50} ║
║  Workers:  {args.workers:<50} ║
║  Docs:     http://{args.host}:{args.port}/docs{' '*31} ║
╚═══════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "visualization_app.backend.api:app",
        host=args.host,
        port=args.port,
        workers=args.workers,
        reload=args.reload,
        log_level="info"
    )


if __name__ == "__main__":
    main()
