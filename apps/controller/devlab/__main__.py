"""CLI entry point:
  python -m devlab [serve] [--host 127.0.0.1] [--port 8800] [--open] [--reload]
  python -m devlab list
  python -m devlab preflight
"""
from __future__ import annotations

import argparse
import sys
import webbrowser

import uvicorn

from .config import Settings
from .db import ProgressStore
from .engine.labs import LabCatalog
from .engine.preflight import FAIL, run_preflight


def _cmd_serve(args: argparse.Namespace) -> int:
    from pathlib import Path

    url = f"http://{args.host}:{args.port}/"
    print(f"DevOps Learning Lab portal: {url}")
    if args.open:
        webbrowser.open(url)
    reload_dirs = [str(Path(__file__).resolve().parent)] if args.reload else None
    uvicorn.run(
        "devlab.main:create_app",
        factory=True,
        host=args.host,
        port=args.port,
        reload=args.reload,
        reload_dirs=reload_dirs,
    )
    return 0


def _cmd_list(_args: argparse.Namespace) -> int:
    settings = Settings()
    catalog = LabCatalog(settings.labs_dir)
    progress = ProgressStore(settings.db_path).all()
    for stage, labs in catalog.by_stage().items():
        if not labs:
            continue
        print(f"Stage {stage}: {labs[0].stage_name}")
        for lab in labs:
            status = progress.get(lab.id, {}).get("status", "not_started")
            ram = lab.resources.get("memory_mb", 1024)
            print(f"  [{status:11}] {lab.id:26} {lab.title} ({ram} MB RAM)")
    if catalog.errors:
        print("\nErrors:")
        for err in catalog.errors:
            print(f"  ! {err}")
        return 1
    return 0


def _cmd_preflight(_args: argparse.Namespace) -> int:
    settings = Settings()
    report = run_preflight(settings.data_dir, settings.vagrant_bin)
    print(f"Pre-flight status: {report['status'].upper()}")
    for item in report["items"]:
        print(f"  [{item['status']:4}] {item['name']}: {item['detail']}")
        if item["fix"]:
            print(f"         Fix: {item['fix']}")
    return 1 if report["status"] == FAIL else 0


def _add_serve_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--host", default="127.0.0.1", help="bind address (default: 127.0.0.1, local only)")
    p.add_argument("--port", type=int, default=8800)
    p.add_argument("--open", action="store_true", help="open the portal in your browser")
    p.add_argument("--reload", action="store_true", help="auto-reload on code changes (development)")


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog="devlab", description="DevOps Learning Lab CLI")
    sub = parser.add_subparsers(dest="command")

    p_serve = sub.add_parser("serve", help="start the local web portal (default)")
    _add_serve_args(p_serve)
    p_serve.set_defaults(func=_cmd_serve)

    p_list = sub.add_parser("list", help="list available labs and local progress")
    p_list.set_defaults(func=_cmd_list)

    p_pre = sub.add_parser("preflight", help="check host requirements (RAM, CPU, VirtualBox, Vagrant)")
    p_pre.set_defaults(func=_cmd_preflight)

    # Default to `serve` when called as `python -m devlab --port 8800`
    if not argv or argv[0].startswith("-"):
        argv = ["serve", *argv]

    args = parser.parse_args(argv)
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
