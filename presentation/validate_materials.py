"""Inspect native slides, timing, sources and the accepted-report freeze."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
from zipfile import ZipFile
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
NS={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart','p':'http://schemas.openxmlformats.org/presentationml/2006/main','r':'http://schemas.openxmlformats.org/package/2006/relationships'}


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def chart_sources(pptx, prepare=False):
    z=ZipFile(pptx)
    sources={}
    records={n:z.read(n) for n in z.namelist()}
    for slide in range(1,9):
        rel=f'ppt/slides/_rels/slide{slide}.xml.rels'
        if rel not in z.namelist():continue
        for r in ET.fromstring(z.read(rel)):
            if r.attrib.get('Type','').endswith('/chart'):
                part=posixpath.normpath(posixpath.join('ppt/slides',r.attrib['Target'])).lstrip('/')
                chart=ET.fromstring(z.read(part))
                if slide==4:
                    source='Xu, tacticmap study, Section 6.2 and Appendix A. Club-unit Ward diagnostics, raw and possession-adjusted median bootstrap ARI. Twenty clubs per league, one hundred refitted whole-fixture bootstraps. Exact inputs: wyscout_clubunit_cluster_diagnostics.csv and statsbomb_clubunit_cluster_diagnostics.csv.'
                elif slide==5:
                    source='Xu, tacticmap study, Section 7. StatsBomb 2015/16 random forest: two-feature baseline and raw sixteen features, 228 later team rows. Source: statsbomb_classification.csv. Retrospective exploratory evidence.'
                elif slide==6 and chart.find('.//c:scatterChart',NS) is not None:
                    source='Xu, tacticmap study, Section 8. Wyscout full-season possession-adjusted axes, twenty complete club seasons and four verified coaching subsets. Source: wyscout_full_season_axes.csv. Fixed training reference; descriptive positions.'
                elif slide==6:
                    source='Xu, tacticmap study, Section 9.1. Guardiola Barcelona 2010/11 and City 2017/18, verified-coach wide-pass share. Source: guardiola_barcelona_city.csv. Provider, era and competition remain confounded.'
                else:raise AssertionError((slide,part))
                sources[part]=source+' Chart values retain fourteen significant digits for Excel compatibility. Original research inputs retain full precision.'
    assert len(sources)==4
    if prepare:
        from openpyxl import load_workbook
        from openpyxl.styles import Font
        convert={}
        for part,source in sources.items():
            chart=ET.fromstring(records[part])
            external=chart.find('.//c:externalData',NS)
            if external is None:
                convert[part]=source
                continue
            rid=external.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
            relpart=posixpath.join(posixpath.dirname(part),'_rels',posixpath.basename(part)+'.rels')
            rel=next(r for r in ET.fromstring(records[relpart]) if r.attrib['Id']==rid)
            workbook=posixpath.normpath(posixpath.join(posixpath.dirname(part),rel.attrib['Target'])).lstrip('/')
            book=load_workbook(io.BytesIO(records[workbook]));sheet=book.active
            source_row=sheet.max_row+2
            sheet.cell(source_row,1,'Source');sheet.cell(source_row+1,1,source)
            for row in sheet:
                for cell in row:
                    if cell.value is not None:cell.font=Font(name='Arial',size=12,bold=cell.row==1 or cell.row==source_row)
            sheet.column_dimensions['A'].width=38
            for col in ['B','C','D','E','F']:sheet.column_dimensions[col].width=24
            stream=io.BytesIO();book.save(stream)
            # openpyxl serializes binary floats to sixteen significant digits.
            # Preserve the authored fourteen-digit literals in the sheet XML,
            # so the worksheet and chart cache agree exactly as decimals.
            fixed=io.BytesIO()
            with ZipFile(io.BytesIO(stream.getvalue())) as original, ZipFile(fixed,'w') as revised:
                for member in original.infolist():
                    content=original.read(member.filename)
                    if re.fullmatch(r'xl/worksheets/sheet\d+.xml',member.filename):
                        sheet_xml=ET.fromstring(content)
                        spreadsheet='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
                        for cell in sheet_xml.findall('.//{'+spreadsheet+'}c'):
                            value=cell.find('{'+spreadsheet+'}v')
                            if cell.attrib.get('t','n')=='n' and value is not None:
                                value.text=format(float(value.text),'.14g')
                        content=ET.tostring(sheet_xml,encoding='utf-8',xml_declaration=True)
                    revised.writestr(member,content)
            records[workbook]=fixed.getvalue()
        z.close()
        with ZipFile(pptx,'w') as output:
            for name,content in records.items():output.writestr(name,content)
        return convert
    return sources


def main():
    p=argparse.ArgumentParser();p.add_argument('--chart-sources',type=Path);args=p.parse_args()
    if args.chart_sources:
        print(json.dumps(chart_sources(args.chart_sources,prepare=True)));return
    out=ROOT/'presentation';data=json.loads((out/'presentation_content.json').read_text())
    assert len(data['slides'])==8 and data['duration_seconds']==300
    assert sum(s['end']-s['start'] for s in data['slides'])==300
    assert sum(s['words'] for s in data['slides'])==data['spoken_words']==500
    pptx=out/'tacticmap_five_minute.pptx'
    with ZipFile(pptx) as z:
        slides=[n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+.xml',n)]
        notes=[n for n in z.namelist() if re.fullmatch(r'ppt/notesSlides/notesSlide\d+.xml',n)]
        assert len(slides)==len(notes)==8
        for i,s in enumerate(data['slides'],1):
            root=ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            txt=' '.join(t.text or '' for t in root.findall('.//a:t',NS))
            assert 'Notes' in txt and 'Sources' in txt and s['speech'] in txt, i
            assert 'CLICK' in txt or i==8
            assert root.findall('.//a:buChar',NS),i
            paragraphs=root.findall('.//a:p',NS)
            heading=next(j for j,x in enumerate(paragraphs) if ''.join(t.text or '' for t in x.findall('.//a:t',NS))=='Sources')
            assert all(not ''.join(t.text or '' for t in x.findall('.//a:t',NS)) for x in paragraphs[heading-2:heading]),i
        media=[n for n in z.namelist() if n.startswith('ppt/media/') and n.endswith('.png')]
        assert len(media)>=2 and all(len(z.read(n))>10000 for n in media)
        embeds=[n for n in z.namelist() if n.endswith('.xlsx')]
        assert len(embeds)==4
        chart_sources(pptx)
        charts=[n for n in z.namelist() if '/charts/' in n and n.endswith('.xml') and '/_rels/' not in n]
        values=[]
        for n in charts:
            r=ET.fromstring(z.read(n));values.extend(float(v.text) for v in r.findall('.//c:numCache/c:pt/c:v',NS))
        assert any(abs(v-.2236842105263158)<1e-12 for v in values)
        assert any(abs(v-.19715334148782387)<1e-12 for v in values)
    freeze_path=ROOT/'tmp/frozen_report_before_presentation.json'
    frozen=json.loads(freeze_path.read_text()) if freeze_path.exists() else json.loads((out/'validation_receipt.json').read_text())['frozen_report_sha256']
    assert all(digest(ROOT/n)==h for n,h in frozen.items())
    assert digest(ROOT/'reports/stage1_report/tacticmap_report.pdf')==data['report_pdf_sha256']
    receipt={'slides':8,'planned_seconds':300,'spoken_words':500,'slide_seconds':[s['end']-s['start'] for s in data['slides']],
        'manual_slide_advance':True,'build_animations':False,'speaker_notes_and_sources_retained':True,
        'native_editable_charts':4,'embedded_source_workbooks':4,'report_files_unchanged':len(frozen),
        'frozen_report_sha256':frozen,'pptx_sha256':digest(pptx),'docx_sha256':digest(out/'tacticmap_speaking_script.docx'),
        'scope':'Prepared presentation and timing plan. Author rehearsal, actual narration, final video duration and Canvas submission remain unperformed.'}
    (out/'validation_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='frozen_report_sha256'},indent=2))


if __name__=='__main__':main()
