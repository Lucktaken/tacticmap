"""Command-line workflow; each stage persists its inputs and outputs."""

import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Evidence-led tactical style mining")
    parser.add_argument("command", choices=["acquire", "build", "audit", "train", "evaluate", "analyze", "simulate"])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--backup-root", type=Path)
    parser.add_argument("--providers", nargs="+", default=["wyscout", "statsbomb"])
    args = parser.parse_args()
    root = args.root.resolve()
    backup = args.backup_root or root.parent / "research_backups" / "tacticmap-data"
    if args.command == "acquire":
        from .acquire import acquire_statsbomb_events, acquire_wyscout
        if "wyscout" in args.providers:
            acquire_wyscout(root, backup)
        if "statsbomb" in args.providers:
            acquire_statsbomb_events(root, backup)
    elif args.command == "build":
        from .build import build
        result = build(root, tuple(args.providers))
        print(f"Saved {len(result)} team-match-context rows")
    elif args.command == "audit":
        from .audit import run_audits
        run_audits(root)
    elif args.command == "train":
        from .model import train_all
        train_all(root)
    elif args.command == "evaluate":
        from .evaluate import evaluate
        print(evaluate(root))
    elif args.command == "simulate":
        from .simulation import run_simulation
        run_simulation(root)
    elif args.command == "analyze":
        from .analyses import run_analyses
        run_analyses(root)


if __name__ == "__main__":
    main()
