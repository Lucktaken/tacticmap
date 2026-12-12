"""Build sourced slide inputs and an author-recorded five-minute speaking pack.

Reads accepted results only. Never writes to the frozen report or software.
"""
import csv
import hashlib
import json
from pathlib import Path
import re

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'presentation'


def read(name):
    return list(csv.DictReader((ROOT/name).open(encoding='utf-8')))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


SLIDES = [
    dict(title='Modeling football tactical style from event data', start=0, end=20,
         speech="My project asks whether we can model football tactics with measurable parameters. I built tacticmap to connect coaching ideas with event data, test what those measurements support, and make the results inspectable.",
         cues=["00:00 START with the cover already in full-screen slideshow. Start speaking after the recording begins.",
               "00:18 Finish the opening sentence and take a short breath. At 00:20 CLICK once to slide 2."],
         sources=['Approved report, abstract and Section 1', 'https://github.com/Lucktaken/tacticmap']),
    dict(title='Can tactical schools survive a measurement test?', start=20, end=55,
         speech="Football fans often describe Guardiola, Klopp, Mourinho and Wenger as different schools. The four-quadrant account attributed to Angry Paul motivated my question, but I treated it as a hypothesis rather than a label set. I asked which measurements repeat, whether groups survive possession adjustment, how profiles differ across coaching spells, and whether richer features add predictive information.",
         cues=["00:20 SAY the first two sentences while the motivation panel is visible.",
               "00:38 POINT across RQ1 to RQ4. No build animation or extra click is needed.",
               "00:55 CLICK once to slide 3."],
         sources=['Approved report, Sections 1 and 2.1; RQ table', 'AP04: Salvatore-zz (2024), secondary account of Angry Paul; original full speech remains unverified']),
    dict(title='Sixteen observables connect the data to mining tasks', start=55, end=105,
         speech="I used open Wyscout and StatsBomb events, including two complete English league seasons with twenty clubs each, plus twelve verified coaching spells. Sixteen observables describe passing, progression and recorded defensive activity. I measured temporal stability and separated pooled descriptions from the club means used for clustering. Ward clustering and k-means test group structure, with possession and context adjustment. Logistic regression and random forests test twenty-class club recognition against a baseline using possession and forward passing. I split matches chronologically, fit transformations only on training data, and resampled whole fixtures for uncertainty.",
         cues=["00:55 POINT at the two provider-season labels, then the 16-observable stage.",
               "01:13 POINT to discovery while naming Ward and k-means. Move to prediction while naming logistic regression and forests.",
               "01:35 POINT to the chronological split and whole-fixture evaluation line.",
               "01:45 CLICK once to slide 4."],
         sources=['Approved report, Sections 3-5 and Table 2', 'Pappalardo et al. (2019), Scientific Data 6:236; Hudl StatsBomb Open Data', 'reports/revision_v2/rq_evidence.csv']),
    dict(title='Possession adjustment weakens the discrete groups', start=105, end=145,
         speech="Passing indicators are comparatively stable over time. Raw clusters look stable, but they largely separate teams by possession-related dominance. After possession adjustment, median bootstrap agreement drops to about zero point two in both leagues. Another clustering algorithm does not restore strong conditional structure. With only twenty clubs per league, weak structure and limited power both remain possible. Continuous profiles are the more defensible description in this sample.",
         cues=["01:45 POINT to the raw bars, then to the lower adjusted bars.",
               "02:05 Briefly pause after 'both leagues' so viewers can read the values.",
               "02:25 CLICK once to slide 5."],
         sources=['Approved report, Section 6.2, Table 4 and Appendix A', 'reports/revision_v2/wyscout_clubunit_cluster_diagnostics.csv', 'reports/revision_v2/statsbomb_clubunit_cluster_diagnostics.csv']),
    dict(title='Richer features retain repeatable club information', start=145, end=185,
         speech="The richer features still carry repeatable information. In the strongest comparison, the StatsBomb random forest identifies the club in twenty-two point four percent of later matches, versus eleven percent for the baseline. The paired gain is eleven point four percentage points, and its bootstrap interval excludes zero. Wyscout results are weaker and depend on the learner. Club recognition does not establish coach identity or tactical-school validity.",
         cues=["02:25 POINT at the baseline bar, then the raw-feature bar. Say percent for accuracy and percentage points for the gain.",
               "02:45 POINT to the paired gain interval. Pause for roughly two seconds after 'excludes zero'.",
               "03:05 CLICK once to slide 6."],
         sources=['Approved report, Section 7, Figure 1 and Table 5', 'reports/revision_v2/statsbomb_classification.csv', 'reports/revision_v2/paired_classification_with_holm.csv']),
    dict(title='Quadrants and historical differences need context', start=185, end=225,
         speech="The quadrant analysis is sensitive to its definition. Klopp remains above zero on the adjusted defensive-activity axis, but the quadrant labels change across definitions. These events describe where actions occur rather than a team's complete off-ball organization. The historical comparison also stays narrow: City's wider passing than Barcelona appears on a screened measure, but provider, era and competition remain confounded. None of this establishes causal inheritance between coaches.",
         cues=["03:05 POINT at the Liverpool marker. Its displayed interval is for the defensive axis only, not a joint confidence region.",
               "03:23 POINT to the Barcelona-City wide-pass comparison on the right. These are 2010/11 and 2017/18 samples.",
               "03:45 CLICK once to slide 7."],
         sources=['Approved report, Sections 8 and 9.1, Table 6 and Table 7', 'reports/revision_v2/wyscout_full_season_axes.csv', 'reports/revision_v2/guardiola_barcelona_city.csv', 'Five indicators passed World Cup provider screening; historical transportability is not established']),
    dict(title='The offline explorer makes the evidence inspectable', start=225, end=275,
         speech="I packaged the results in an offline explorer. It separates complete club seasons from verified coaching samples and preserves counts, units and missing intervals. Here I switch the map from raw to possession-adjusted coordinates, then select Liverpool. The panel exposes the estimate and its uncertainty rather than assigning a verified school label. Profile comparisons and exports use the same bundle, with cross-provider comparisons restricted to the five screened indicators. No raw download or retraining is needed.",
         cues=["BEFORE RECORDING: Open software/tacticmap-explorer.html in Chrome. Choose Tactical map, Wyscout England 2017/18, Recovery-only raw. Leave the browser ready behind PowerPoint. Close unrelated tabs and notifications.",
               "03:45 Keep slide 7 visible for the first two sentences.",
               "03:54 SWITCH to the prepared browser window (Alt+Tab). The recorder must capture the screen, not only the PowerPoint window.",
               "04:03 CLICK Axis definition and choose Possession-adjusted. These are menu clicks, not slide advances.",
               "04:13 CLICK the Liverpool / Jurgen Klopp point near x=-0.11, y=1.28. Hover if needed to confirm the tooltip before clicking.",
               "04:22 POINT to Defensive activity 1.28 and its [0.09, 2.34] interval. Continue speaking about the bundle and screened comparisons.",
               "04:31 SWITCH back to slide 7. At 04:35 CLICK once to slide 8. Do not click through the slideshow while Chrome is active."],
         sources=['Approved software release 0.2.0, merged PR23', 'https://github.com/Lucktaken/tacticmap/pull/23', 'software/README.md and src/tacticmap/demo/manifest.json', 'reports/software_v1/browser_verification.json']),
    dict(title='Continuous profiles are the supported modeling layer', start=275, end=300,
         speech="The main finding is that event data support useful continuous tactical profiles, while these samples offer weak evidence for discrete schools after adjustment. A next step is prospective season validation and coach-linked tracking before estimating behavioral controls for a football game. Thank you.",
         cues=["04:35 Deliver the conclusion slowly. Keep the final slide visible.",
               "04:58 Finish 'Thank you'. Hold the final slide silently for two seconds.",
               "05:00 STOP recording. No further slide click or recorded reference appendix is needed."],
         sources=['Approved report, Section 10; limitations and follow-up', 'Yifei Xu developed the project idea, research objectives and overall design. OpenAI Codex assisted with elaboration, methods, programming, analysis, visuals and writing. The author records the narration.']),
]


def timecode(n):
    return f'{n//60:02d}:{n%60:02d}'


def hyperlink(paragraph, label, url):
    rid = paragraph.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    link = OxmlElement('w:hyperlink'); link.set(qn('r:id'), rid)
    run = OxmlElement('w:r'); props = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'),'24766E'); props.append(color)
    under = OxmlElement('w:u'); under.set(qn('w:val'),'single'); props.append(under)
    run.append(props); txt = OxmlElement('w:t'); txt.text = label; run.append(txt); link.append(run); paragraph._p.append(link)


def build_docx(data):
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = Inches(1)
    for name in ['Normal','Title','Heading 1','Heading 2','Header','Footer','Caption']:
        s=doc.styles[name]; s.font.name='Times New Roman'; s.font.color.rgb=RGBColor(0,0,0)
        s._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Times New Roman')
        for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
            s._element.get_or_add_rPr().rFonts.attrib.pop(qn('w:'+key),None)
    normal=doc.styles['Normal']; normal.font.size=Pt(12); normal.paragraph_format.line_spacing=1.1; normal.paragraph_format.space_after=Pt(6)
    doc.styles['Title'].font.size=Pt(18)
    doc.styles['Heading 1'].font.size=Pt(15)
    doc.styles['Heading 2'].font.size=Pt(13)
    for name in ['Heading 1','Heading 2']:
        doc.styles[name].paragraph_format.keep_with_next=True
    for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
        border.set(qn('w:val'),'nil')
    h=section.header.paragraphs[0]; h.text='tacticmap, five-minute recording script'; h.style='Header'; h.runs[0].font.size=Pt(10)
    f=section.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    f.add_run('Yifei Xu   ')
    fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); f._p.append(fld)
    doc.add_heading('Five-minute presentation and recording plan',0)
    doc.add_paragraph('Read the English SAY paragraphs. ACTION cues are instructions, not spoken text. Every slide is fully visible on arrival: there are no build animations. CLICK advances one slide unless the cue explicitly names a software control.')
    doc.add_paragraph(f"The schedule totals 300 seconds. The script contains {data['spoken_words']} words, averaging {data['spoken_words']/5:.1f} words per minute across the full recording. Allow about 30 seconds for pointers, pauses and the browser switch; spoken delivery will be roughly 110-115 words per minute. Rehearse with a stopwatch and use the cumulative checkpoints below.")
    tab=doc.add_table(rows=1, cols=3); tab.style='Table Grid'; tab.autofit=False
    for col,w in zip(tab.columns,[.55,1.35,4.6]):col.width=Inches(w)
    for c,t in zip(tab.rows[0].cells,['Slide','Time','Topic']):c.text=t
    for i,s in enumerate(SLIDES,1):
        row=tab.add_row().cells
        for c,t in zip(row,[str(i),timecode(s['start'])+'-'+timecode(s['end']),s['title']]):c.text=t
    for row in tab.rows:
        for c,w in zip(row.cells,[.55,1.35,4.6]):
            c.width=Inches(w)
            borders=OxmlElement('w:tcBorders')
            for side in ['top','bottom','left','right']:
                b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'4');b.set(qn('w:color'),'D9D9D9');borders.append(b)
            c._tc.get_or_add_tcPr().append(borders)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(3)
                for run in p.runs:run.font.size=Pt(10.5)
    repeat=OxmlElement('w:tblHeader'); tab.rows[0]._tr.get_or_add_trPr().append(repeat)
    doc.add_paragraph('Use a full-screen recording for the software switch. Keep this script on a second display or phone so the audience sees only the presentation and software. The user supplies their own voice and records the final video.')
    for first in [0,2,4,6]:
        doc.add_page_break()
        for idx in range(first,first+2):
            s=SLIDES[idx]
            doc.add_heading(f"Slide {idx+1}. {s['title']}",1)
            p=doc.add_paragraph(f"{timecode(s['start'])}-{timecode(s['end'])}, {s['end']-s['start']} seconds, {s['words']} spoken words")
            p.runs[0].italic=True
            doc.add_heading('SAY',2)
            doc.add_paragraph(s['speech'])
            doc.add_heading('ACTION',2)
            for cue in s['cues']:
                p=doc.add_paragraph(cue)
                p.paragraph_format.space_after=Pt(4)
                for r in p.runs:r.italic=True;r.font.color.rgb=RGBColor.from_string('555555');r.font.size=Pt(10.5)
    doc.add_page_break()
    doc.add_heading('Recording requirements and practical setup',1)
    doc.add_paragraph('The supplied Final Project Submission Guide requires a five-minute recording or working link in the separate Five-Minute Project Video Canvas assignment. It asks for the problem, approach and main findings; slides are optional. Syllabus Section 5.1.5 calls the presentation a Zoom presentation. Neither supplied document specifies that a camera must be on. No prescribed resolution, frame rate, codec or duration tolerance appears in those supplied instructions.')
    doc.add_paragraph('Recommended setup: Zoom desktop, your own microphone, camera off if preferred, and a screen share that includes both PowerPoint and Chrome. Use a local recording if available. A readable 1920x1080 MP4 with clear audio is a practical choice, not a course specification. Test a 15-second clip before recording the full talk.')
    for txt in [
        '1. Open the final PPTX in PowerPoint. Use manual slideshow mode; the deck has no automatic advance. On a second screen or phone, open this script.',
        '2. Prepare Chrome exactly as the slide-7 ACTION cue specifies. Keep only the required windows visible and turn off distracting notifications.',
        '3. Start a Zoom meeting alone, share the intended screen and record locally. Leave the microphone on. Camera visibility is optional under the supplied instructions.',
        '4. Start the stopwatch with the first spoken word. Advance at 00:20, 00:55, 01:45, 02:25, 03:05, 03:45 and 04:35. Switch to Chrome only during slide 7.',
        '5. End the spoken conclusion at about 04:58 and hold the final slide until 05:00. Trim setup/stop controls from the beginning/end so they do not add time.',
        '6. Replay the exported video. Check the first and last seconds, narration level, graph labels and live software segment. If captions are generated, correct coach names and numerical values against this script.',
        '7. Upload the video or provide an instructor-accessible link in the separate Canvas video assignment. A private GitHub repository link alone does not establish instructor access.'
    ]:doc.add_paragraph(txt)
    doc.add_paragraph('If a rehearsal runs long, shorten pauses or slightly increase delivery pace before cutting scientific caveats. If the browser switch is unreliable, record that short segment separately and insert it at the scheduled time.')
    p=doc.add_paragraph('Sources: supplied course guide, page 1; Fall 2026 syllabus, Section 5.1.5 (page 5), and Section 7.3 (page 8). Practical recording references: ')
    hyperlink(p,'Zoom computer recording','https://support.zoom.com/hc/en/article?id=zm_kb&sysparm_article=KB0076922')
    p.add_run('; ');hyperlink(p,'PowerPoint recording controls','https://support.microsoft.com/en-us/powerpoint/record-your-presentation')
    p=doc.add_paragraph('Scientific sources and numerical provenance: ')
    hyperlink(p,'approved report and software','https://github.com/Lucktaken/tacticmap')
    p.add_run('. Each slide also contains source-specific native speaker notes. The project concept and overall design are by Yifei Xu; OpenAI Codex assisted with elaboration, implementation, analysis, writing and presentation preparation.')
    doc.core_properties.title='tacticmap: Five-minute speaking script and recording cues'
    doc.core_properties.author='Yifei Xu'
    doc.save(OUT/'tacticmap_speaking_script.docx')


def main():
    OUT.mkdir(exist_ok=True)
    for s in SLIDES:
        s['words']=len(re.findall(r"\b[\w]+(?:[-'][\w]+)*\b",s['speech']))
    bundle=json.loads((ROOT/'src/tacticmap/demo/bundle.json').read_text())
    diagnostics=[r for r in bundle['cluster_diagnostics'] if r['algorithm']=='ward_euclidean' and r['representation'] in ['raw_16','possession_adjusted_15']]
    models=[r for r in bundle['classification'] if r['provider']=='statsbomb' and r['algorithm']=='random_forest' and r['representation'] in ['raw_16','two_feature_baseline']]
    paired=next(r for r in bundle['paired_classification'] if r['provider']=='statsbomb' and r['algorithm']=='random_forest' and r['comparison']=='raw_16_minus_two_feature_baseline')
    axes=[r for r in bundle['axes'] if r['provider']=='wyscout' and r['representation']=='possession_adjusted_axis']
    historical=next(r for r in bundle['historical_guardiola'] if r['barcelona_profile']=='guardiola_barcelona_2010' and r['feature']=='wide_pass_share')
    assert SLIDES[-1]['end']==300 and all(a['end']==b['start'] for a,b in zip(SLIDES,SLIDES[1:]))
    data={'title':'tacticmap: Modeling Football Tactical Style from Event Data','author':'Yifei Xu',
        'date':'December 11, 2026','duration_seconds':300,'spoken_words':sum(s['words'] for s in SLIDES),
        'slides':SLIDES,'cluster_diagnostics':diagnostics,'classification':models,'paired':paired,'axes':axes,'historical':historical,
        'research_commit':'5e7ab765ee5a201b50ecd4de970d8ed6eb071221','software_merge':'1a470ab7d9c321f02e770a90168d898531386df1',
        'report_pdf_sha256':sha(ROOT/'reports/stage1_report/tacticmap_report.pdf'),
        'software_html_sha256':sha(ROOT/'software/tacticmap-explorer.html')}
    (OUT/'presentation_content.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8',newline='\n')
    md=['# tacticmap: Five-minute speaking script','',f"Author: Yifei Xu. Planned duration: 300 seconds. Spoken words: {data['spoken_words']}. Narration is recorded by the author.",'','Read SAY text only. ACTION cues are not spoken. Slides use manual advance and have no build animations.','']
    for i,s in enumerate(SLIDES,1):
        md += [f"## Slide {i}: {s['title']}",'',f"{timecode(s['start'])}-{timecode(s['end'])}; {s['words']} spoken words",'', '**SAY**','',s['speech'],'','**ACTION**','']+[f'- {c}' for c in s['cues']]+['','**Sources**','']+[f'- {c}' for c in s['sources']]+['']
    (OUT/'speaking_script.md').write_text('\n'.join(md),encoding='utf-8',newline='\n')
    build_docx(data)
    print(json.dumps({'slides':len(SLIDES),'seconds':300,'spoken_words':data['spoken_words'],'slide_word_counts':[s['words'] for s in SLIDES]}))


if __name__=='__main__':main()
