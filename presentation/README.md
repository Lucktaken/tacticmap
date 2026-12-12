# Five-minute presentation materials

The author records the final narration and software demonstration. This package prepares the English slides, speaking text and action cues; it does not claim that a final video has been recorded or submitted.

- `tacticmap_five_minute.pptx`: eight editable 16:9 slides, four native charts with embedded source workbooks, source-specific speaker notes and the actual accepted software screenshot. Slides advance manually and have no build animations.
- `tacticmap_speaking_script.docx`: six-page speaking pack with the full 500-word narration, cumulative timecodes, all seven slide advances, pointer cues, software clicks and recording guidance.
- `speaking_script.md`: the same English narration and action cues in plain text, with sources per slide.
- `recording_guide.md`: supplied course requirements, practical recording recommendations and software preparation.
- `presentation_content.json`: sourced exact values, timing and narration. Displayed chart values preserve fourteen significant digits for Excel compatibility; original research outputs remain unchanged.
- `validation_receipt.json`: native slide/notes/chart checks, timing-plan checks and hashes confirming that all seventeen accepted-report files remain unchanged.

The schedule is 300 seconds, including a short hold at the end. Speak at roughly 110-115 words per minute and reserve about thirty seconds for pauses and actions. Actual duration depends on the author's rehearsal. Read only **SAY**, never the **ACTION** cues. Presenter notes repeat the speaking text and cues, followed by sources. The author should rehearse once with a stopwatch before recording.

| Slide | Time | Content |
|---|---|---|
| 1 | 00:00-00:20 | Project and modeling objective |
| 2 | 00:20-00:55 | Principal material and four research questions |
| 3 | 00:55-01:45 | Data, observables, mining algorithms and evaluation |
| 4 | 01:45-02:25 | Discovery weakens after possession adjustment |
| 5 | 02:25-03:05 | Richer features add repeatable club information |
| 6 | 03:05-03:45 | Qualified quadrants and historical comparison |
| 7 | 03:45-04:35 | Actual offline software, browser switch and map interaction |
| 8 | 04:35-05:00 | Main conclusion, follow-up and final hold |

Sources are the accepted research in PR18, report PR22 and software PR23. The report is frozen: no manuscript, report PDF, references or report-production records are edited in this stage. The pitch motif and ink/teal/copper palette follow the existing tacticmap product/report style. Yifei Xu supplied the project concept, objectives and overall study design; OpenAI Codex assisted with elaboration, methods, implementation, analysis, writing and presentation preparation. The final slide retains that attribution.

`make_materials.py` builds the inputs and DOCX using the bundled document runtime. `build_slides.mjs` uses the bundled Artifact Tool and presentation finalizer; its runtime/skill paths come from the desktop workspace dependencies. `validate_materials.py` verifies the delivered artifact with the standard Python library. Development rendering and validation files remain under ignored `tmp/`. The presentation package is preserved separately from the accepted report and software snapshots.

Recording, audio/caption verification, author review of the final video and Canvas submission remain under #21 and #14. The prepared materials are a separate PR and are not merged automatically.
