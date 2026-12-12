# Stage 1 report review and submission mapping

Administrative record, separate from the report. The author confirmed report review on December 11, 2026, requested the contribution/AI statement and formal-prose correction, and subsequently merged PR22 at `3830bfc`. Research baseline: merged PR18, commit `5e7ab765ee5a201b50ecd4de970d8ed6eb071221`. Software #20 and the synchronized software appendix are a separate review change; #21 remains a later stage.

Current presentation: `tacticmap_report_editorial.pdf`, the regenerated editorial edition. Its title panel, STIX text, chapter navigation, interpretation callouts, table rules and figure palette replace the earlier plain template. The complete source content and accepted numerical results are retained. The canonical `tacticmap_report.pdf` has identical bytes; the distinct filename makes the current design easy to distinguish in document viewers.

## Governing requirements

The author supplied a one-page course guide and then pasted a more specific requirement: the detailed final PDF must contain at least ten and no more than fifteen pages. The latest instruction governs. The synchronized report contains 15 pages including references and appendices, with title and individual author Yifei Xu. No separate cover page is excluded from the count. The local course PDF is preserved outside the commit; it is not redistributed.

The guide states December 11, 2026, 11:59 p.m. Eastern. A software/artifact upload or working report link plus brief run/inspection explanation is required. The five-minute video belongs to the separate [Canvas assignment](https://umich.instructure.com/courses/858668/assignments/3362747). Report/deliverable and video each account for 10% of the course grade. No submission receipt or instructor access is claimed.

| Requirement | Report location | Status |
|---|---|---|
| Project title and author | Page 1, PDF metadata | Included |
| Data-mining problem, importance, objective | Abstract, Section 1 and RQ table | Included |
| Data sources, preparation and evaluation | Sections 2-5, Tables 1-2 | Included |
| Algorithms and enough procedural detail | Unit-aligned OLS, Ward/k-means, resampling/null, temporal inner selection, LR/RF and paired inference in Section 5 | Included |
| Results and evidence | Sections 6-9; complete model tables in Appendix A | Included |
| Conclusions, limitations and specific follow-up | Section 10 | Included |
| Individual contributions and AI attribution | Section 10.4, AI01 | Author's concept/objectives/design distinguished from AI-assisted elaboration, implementation, analysis and writing; author review confirmed December 11 |
| Principal material and prior work | Section 2, provenance audit, 21 active bibliography entries and per-reference access records | AP01 retired after connection failures; readable AP04 is explicitly secondary; original-commentary authentication remains unresolved |
| Software/artifact inspection | Section 10.3 and Appendix D | Working offline HTML/CLI, archive path, exact commands, screenshot and scientific boundaries |
| Video | Separate issue #21 | Pending; archived v1 video is not presented as the revised submission |
| Instructor can access artifacts | Section 10.3, #14 | Pending; private GitHub access must be granted/verified or an uploaded bundle supplied |
| 10-15 pages | Complete PDF count | 15 including references and appendices |

## Scientific and artifact checks

- [x] Consume accepted derived outputs; do not refit or retune experiments to improve the report.
- [x] Lead with continuous descriptions and the dominance finding; retain n=20 limits and retrospective inference scope.
- [x] Show all indicators, both algorithms, all sixteen classifier combinations, paired uncertainty and conservative multiplicity diagnostics.
- [x] Retain the accepted quadrant robustness table, all-twenty-club background, exact-boundary state and qualified Klopp result.
- [x] Restrict cross-provider Guardiola comparison to five screened fields; retain complete core-pair figure and accessible raw differences.
- [x] Keep the anonymous simulation in an appendix, with boundary optimum and uncertain ADE difference versus constant velocity.
- [x] Check 104 generated table rows, 46 independent prose-value extractions and the four-coach robustness matrix against source files; see `numeric_audit.csv` and validation receipt.
- [x] Resolve all 21 active citation keys and inspect source-review depth rather than claim unavailable full-text/audio review. Each active URL has an HTTP or ordinary-browser content check; `reference_access.csv` separates abstracts, bibliographic record/author code, page metadata and full text. AP01 is retained only as a retired audit record.
- [x] Embed fonts, inspect every rendered page and check captions, labels, links, page numbering and table readability.
- [x] Verify thirteen frozen v1 files, including proposal and archived PDF/video, by SHA-256.
- [x] Record the author's confirmation of report review on December 11 and apply the requested contribution and prose corrections.
- [x] Remove conversational directions, approval/submission reminders, delivery-stage notes and draft labels from the report, including generated reference text and footers.
- [x] Record author review and merge of PR22; software implementation and synchronized product documentation remain a separate review change.
- [x] Add actual software commands and an interface screenshot in Section 10.3/Appendix D, retaining accepted research results; 15 pages including references and appendices.
- [ ] Verify final links/uploads and retain Canvas submission receipts under #14.

## Build and preservation

`python scripts/build_stage1_report.py` reads `manuscript.md` and named CSV includes, then writes the PDF, fully expanded `report.md`, figures and evidence manifest. `python scripts/validate_stage1_report.py` checks the saved hashes, page plan, numerical values, citation resolution and frozen artifacts using the pinned environment. It does not replace visual inspection. The PDF build is deterministic for the pinned inputs and environment.

The report package is copied to a separate persistent backup under `D:/UMSI/671/research_backups/tacticmap-stage1-report` with independently verified SHA-256 values. Existing raw-data and accepted-research backups remain separate. Production checks and backup verification do not constitute author acceptance, instructor access or submission.
