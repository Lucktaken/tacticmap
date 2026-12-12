# Editorial report template

Template: `editorial-1.0`. The complete report remains 14 pages, including references and appendices. This is a presentation revision of the citation-corrected draft at commit `361b4c72851016a0132069141e7df8272e3845e7`, not a new scientific analysis.

- **Title page:** full-width ink panel, football-pitch line art, large project name and readable title/author/course metadata; no separate cover page.
- **Type:** embedded STIX General at 10.6 pt for body text with 12.8 pt leading, DejaVu Sans for navigation/tables and DejaVu Sans Mono for code. All fonts ship with the pinned Matplotlib environment.
- **Color:** ink `#183B42`, teal `#24766E`, copper `#B96C43`, pale note backgrounds and light table rules. Scientific plots use the same restrained palette.
- **Hierarchy:** copper section markers, teal subsection headings, topic running headers and a visible current/total page counter. Key findings and evaluation boundaries receive labeled inset panels.
- **Tables and references:** light headers and alternating neutral rows; consistent captions and working citation links. The narrow provider header is displayed as SOURCE to avoid splitting a word across lines.

The template initially preserved the citation-corrected manuscript byte for byte. On December 11 the author confirmed review and requested a formal report voice and a clearer contribution/AI statement. The current manuscript incorporates those prose changes; the numerical analyses, source access scopes and figure/table inputs are unchanged. The report builder consumes the accepted CSV outputs without model fitting. The running footer identifies the course research report without an author-review or draft label.

`python scripts/build_stage1_report.py` regenerates both `tacticmap_report_editorial.pdf` and the identical canonical `tacticmap_report.pdf`. The validator checks their byte equality, page count, source hashes, numerical values, citation/access mapping and protected v1 artifacts. The named editorial file is the current review artifact. Page-by-page rendering and visual review are recorded in `layout_review.json`; backup hashes are recorded separately.
