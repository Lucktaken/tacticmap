"""Research-only revision entry point; software product work is a later stage."""
from pathlib import Path
from tacticmap.research_revision import run_revision

if __name__=='__main__':
    run_revision(Path(__file__).resolve().parents[1])
