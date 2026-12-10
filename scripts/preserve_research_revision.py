"""Persist research-content outputs and fitted working objects separately from v1."""
from pathlib import Path

from tacticmap.storage import backup_file, write_json, utc_now


def main():
    root=Path(__file__).resolve().parents[1]
    destination=root.parent/'research_backups/tacticmap-revision-v2'
    paths=[]
    for folder in ['reports/revision_v2','artifacts/revision_v2']:
        paths.extend(p for p in (root/folder).rglob('*') if p.is_file() and p.name!='preservation_manifest.json')
    names=['README.md','TODO.md','configs/research_revision_v2.json','configs/research_unit_sensitivity.json',
           'docs/model_contract.md','docs/method_decisions.md','docs/review_response.md','docs/software_stage2.md',
           'src/tacticmap/research_revision.py','src/tacticmap/revision_figures.py','src/tacticmap/features.py',
           'scripts/run_research_revision.py','scripts/run_unit_sensitivity.py','scripts/build_revision_content.py',
           'scripts/validate_research_revision.py','scripts/preserve_research_revision.py','tests/test_research_revision.py']
    paths.extend(root/p for p in names)
    records=[backup_file(p,root,destination) for p in sorted(set(paths))]
    manifest={'verified_at_utc':utc_now(),'files':records,'file_count':len(records),'total_bytes':sum(r['size_bytes'] for r in records),
              'original_inputs':'Pinned raw/processed v1 inputs remain in ../research_backups/tacticmap-data; protected v1 hashes verified separately.',
              'scope':'Persistent separate local tree on the same drive, not offsite protection; no new raw data acquisition.'}
    write_json(destination/'preservation_manifest.json',manifest)
    write_json(root/'reports/revision_v2/preservation_manifest.json',manifest)
    print('Verified research revision backup:',manifest['file_count'],'files,',manifest['total_bytes'],'bytes.')


if __name__=='__main__':main()
