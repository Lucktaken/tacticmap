# Software validation record

Version: 0.2.0; schema: 1.0.0. Accepted research: PR18 (`5e7ab76`); accepted report: PR22 (`3830bfc`). The new software is a separate author-review change with no automatic merge. Research results, proposal, archived report/video and raw-input locks are preserved.

| Check | Evidence and scope |
|---|---|
| Research numerical agreement | All 1,920 approved software-summary rows agree with the curated bundle to absolute tolerance 1e-10; tests also check raw sufficient counts, missing values and correct coach/club populations |
| Unit and behavior suite | 39 tests pass, including ten explorer tests; guards cover ambiguity, conditional representations, historical interval direction, cross-provider screening, model units, unsupported seasons and checksum errors |
| Isolated release | `clean_environment.json`: eight commands from an extracted ZIP in a new no-pip venv using Python `-I -S`; no site packages, raw inputs or network required; generated HTML is byte-identical to the release |
| Real browser | `browser_verification.json`: ten acceptance paths in isolated headless Chrome, browser network disabled, no JavaScript errors or external requests; CSV/JSON downloads checked against Python values |
| Visual review | Screenshots 01-06 inspected: desktop profiles, screened historical comparison, adjusted map, learned structure, classifier/reliability evidence and 390px mobile layout. Screenshot 07 is the viewport used in the report |
| Distribution integrity | `software/release_manifest.json`: deterministic ZIP and runtime/source file hashes; no raw events, traces or pickle/joblib artifacts |
| Report synchronization | Section 10.3 and Appendix D updated with actual commands/screenshot; 15 pages rendered with Poppler and inspected; all 104 generated table rows, 46 prose values, 21 active citations and thirteen protected v1 hashes pass validation |
| Persistent copy | `preservation_manifest.json`: independently rehashed source, package, bundle, tests, evidence and synchronized report in a separate local snapshot; raw data/research objects retain their prior backups |

To repeat release checks in the repository: `python scripts/verify_software.py`. Browser checks additionally need `requirements-browser.txt` and Playwright Chromium (`python -m playwright install chromium`), then `python scripts/test_explorer_browser.py`. `--browser` may point to an existing Chrome/Chromium executable. These tools are development dependencies; the software itself requires a browser, or Python 3.11+ for the optional CLI. CI repeats unit, isolated-distribution and offline browser checks on Linux.

The release presents saved observations and mining diagnostics. Conditional representations apply only to reference training club means; no generic new-period/group support threshold is invented. Single-match/new-season assignments, live club/coach predictions and calibrated policy controls are outside the implemented scope. Software checks do not establish tactical-school validity or author acceptance.
