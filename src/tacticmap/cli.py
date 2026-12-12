"""Command-line workflow; each stage persists its inputs and outputs."""

import argparse
from pathlib import Path
import sys


def main():
    if len(sys.argv) > 1 and sys.argv[1] in {"profile", "compare", "structure", "explore", "verify"}:
        from .explorer import main as explorer_main
        raise SystemExit(explorer_main(sys.argv[1:]))
    parser = argparse.ArgumentParser(description="Evidence-led tactical style mining",
        epilog="Offline software: tacticmap profile --help, compare --help, structure --help, explore --help, verify --help. The portable tacticmap.py launcher needs no research dependencies.")
    parser.add_argument("command", choices=["acquire", "acquire-tracking", "build", "audit", "train", "evaluate", "analyze", "simulate", "plot", "report", "backup", "restore", "predict"])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--backup-root", type=Path)
    parser.add_argument("--providers", nargs="+", default=["wyscout", "statsbomb"])
    parser.add_argument("--provider", choices=["wyscout", "statsbomb"], default="wyscout")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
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
        from .comparisons import paired_comparisons
        paired_comparisons(root)
    elif args.command == "acquire-tracking":
        from .acquire import acquire_tracking
        acquire_tracking(root, backup)
    elif args.command == "backup":
        from .backup import backup as run_backup
        run_backup(root, backup)
    elif args.command == "restore":
        from .backup import restore
        print("Restored files:", restore(root, backup))
    elif args.command == "predict":
        if args.input is None:
            parser.error("predict requires --input with computed team-match features")
        import json
        import pandas as pd
        from .model import assign
        fitted_path = root / "artifacts/model/models.json"
        if not fitted_path.exists():
            fitted_path = root / "models/fitted_models.json"
        models = json.loads(fitted_path.read_text(encoding="utf-8"))
        data = pd.read_parquet(args.input) if args.input.suffix == ".parquet" else pd.read_csv(args.input)
        if "provider" in data and not data.provider.eq(args.provider).all():
            parser.error("Input provider does not match the selected model; do not mix providers")
        model = models[args.provider]["variants"]["full_hierarchical"]
        missing = sorted(set(model["transform"]["features"]) - set(data.columns))
        if missing:
            parser.error("Missing model input features: " + ", ".join(missing))
        if "context" in data and not data.context.eq("all").all():
            parser.error("The main model uses whole-match rows; filter context to 'all'")
        labels, distances, accepted = assign(data, model)
        output = data[[c for c in ["match_id", "team_id", "team", "provider"] if c in data]].copy()
        output["candidate_cluster"] = labels
        output["prototype_distance"] = distances
        output["within_training_support"] = accepted
        output["style_group"] = [str(label) if valid else "unassigned" for label, valid in zip(labels, accepted)]
        path = args.output or root / "reports/predictions.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        output.to_csv(path, index=False)
        print(f"Saved {len(output)} predictions with support flags to {path}")
    elif args.command == "report":
        from .report import render_report
        render_report(root)
    elif args.command == "plot":
        import os
        os.environ.setdefault("MPLCONFIGDIR", str(root / "artifacts/matplotlib-cache"))
        from .plots import render_figures
        render_figures(root)


if __name__ == "__main__":
    main()
