"""Preserve the presentation preparation pack without editing accepted reports."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'presentation'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    receipt=json.loads((OUT/'validation_receipt.json').read_text())
    assert sha(OUT/'tacticmap_five_minute.pptx')==receipt['pptx_sha256']
    assert all(sha(ROOT/n)==h for n,h in receipt['frozen_report_sha256'].items())
    destination=(ROOT.parent/'research_backups/tacticmap-presentation'/receipt['pptx_sha256'][:12]).resolve()
    assert destination.is_relative_to(ROOT.parent.resolve())
    files=[p for p in OUT.rglob('*') if p.is_file() and p.name!='preservation_manifest.json' and '__pycache__' not in p.parts]
    files += [ROOT/n for n in ['README.md','TODO.md','docs/github_issues.md','.github/workflows/checks.yml','.gitattributes','.gitignore','scripts/check_repo.py']]
    records={}
    for p in sorted(files):
        rel=p.relative_to(ROOT);target=destination/rel
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,target)
        assert sha(p)==sha(target),rel
        records[rel.as_posix()]=sha(p)
    record={'backup_path':destination.as_posix(),'files_verified':len(records),'bytes':sum(p.stat().st_size for p in files),
        'files_sha256':records,'pptx_sha256':receipt['pptx_sha256'],
        'scope':'Prepared slides, native previews, script, timing/source records and repository stage documents. Final author recording is not yet part of this snapshot. Accepted report files are unchanged.'}
    content=json.dumps(record,indent=2)+'\n'
    (destination/'backup_manifest.json').write_text(content,encoding='utf-8',newline='\n')
    (OUT/'preservation_manifest.json').write_text(content,encoding='utf-8',newline='\n')
    print(f'Preserved and independently rehashed {len(records)} presentation/source files in {destination}')


if __name__=='__main__':main()
