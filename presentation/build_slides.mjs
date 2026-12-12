// Build native, editable PowerPoint slides using the bundled Artifact Tool.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MODULES = process.env.TACTICMAP_RUNTIME_MODULES;
const PYTHON = process.env.TACTICMAP_RUNTIME_PYTHON;
const SKILL = process.env.TACTICMAP_PRESENTATION_SKILL;
if (!MODULES || !PYTHON || !SKILL) throw new Error('Set the bundled runtime and presentation-skill paths first.');
process.env.RUNTIME_NODE_MODULES=MODULES;
const require = createRequire(import.meta.url);
const {Presentation, PresentationFile} = await import(pathToFileURL(require.resolve('@oai/artifact-tool',{paths:[MODULES]})).href);
const {finalizePresentation, makeSpeakerNotesParagraphs, resolvePresentationFont, applyPresentationChartFont} = await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const {defineLayoutSlot, fillLayoutSlot, addSlideNumber} = await import(pathToFileURL(path.join(SKILL,'container_tools/native_layout_slots.mjs')).href);
const DATA = JSON.parse(await fs.readFile(path.join(ROOT,'presentation/presentation_content.json'),'utf8'));
const TMP = path.join(ROOT,'tmp/presentation_build');
const OUT = path.join(ROOT,'presentation');
await fs.mkdir(TMP,{recursive:true});
const C={ink:'#183B42',teal:'#24766E',copper:'#B96C43',paper:'#F6F6F1',muted:'#60756D',rule:'#D7DFDB',gray:'#A6B5AF',white:'#FFFFFF'};
const FONT=resolvePresentationFont();
const presentation=Presentation.create({slideSize:{width:1280,height:720}});
const noLine={style:'solid',fill:'none',width:0};
function text(slide,name,value,x,y,w,h,pt=20,color=C.ink,bold=false,extra={}) {
  const s=slide.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:noLine});
  s.text=value;s.text.style={typeface:FONT,fontSize:`${pt}pt`,color,bold,insets:0,autoFit:'none',verticalAlignment:'top',...extra};return s;
}
function shape(slide,name,geo,x,y,w,h,fill='none',stroke=C.rule,width=1) {
  return slide.shapes.add({name,geometry:geo,position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width}});
}
function line(slide,name,x,y,w,h=0,fill=C.rule,width=1){return shape(slide,name,'line',x,y,w,h,'none',fill,width)}
const master=presentation.masters.add('Body master');
master.background.fill=C.paper;
master.images.add({blob:new Uint8Array(await fs.readFile(path.join(ROOT,'assets/statsbomb-logo.png'))),contentType:'image/png',position:{left:64,top:665,width:118,height:25},fit:'contain',alt:'StatsBomb attribution'});
addSlideNumber(master,{position:{left:1195,top:665,width:30,height:25},style:{typeface:FONT,fontSize:'10pt',color:C.muted,insets:0,alignment:'right'}});
const bodyLayout=presentation.layouts.add('Research evidence');bodyLayout.setParentLayoutId(master.id);
const titleSlot=defineLayoutSlot(bodyLayout,{name:'Title',type:'title',index:0,position:{left:64,top:55,width:1152,height:64},style:{typeface:FONT,fontSize:'32pt',bold:true,color:C.ink,insets:0}});
const subSlot=defineLayoutSlot(bodyLayout,{name:'Subtitle',type:'subtitle',index:1,position:{left:64,top:127,width:1152,height:52},style:{typeface:FONT,fontSize:'17.5pt',color:C.muted,insets:0}});
const sourceSlot=defineLayoutSlot(bodyLayout,{name:'Source footnote',type:'body',index:2,position:{left:204,top:664,width:956,height:36},style:{typeface:FONT,fontSize:'9pt',italic:true,color:C.muted,insets:0}});
const coverLayout=presentation.layouts.add('Cover');
const coverTitle=defineLayoutSlot(coverLayout,{name:'Title',type:'title',index:0,position:{left:64,top:197,width:770,height:270},style:{typeface:FONT,fontSize:'44pt',bold:true,color:C.white,insets:0}});
function notes(slide,index){const s=DATA.slides[index];slide.speakerNotes.text=makeSpeakerNotesParagraphs({cues:[`TIME ${stamp(s.start)}-${stamp(s.end)}. ${s.words} spoken words.`, `SAY: ${s.speech}`,...s.cues],sources:s.sources});}
function stamp(t){return `${String(Math.floor(t/60)).padStart(2,'0')}:${String(t%60).padStart(2,'0')}`;}
function body(index,title,subtitle,source){const s=presentation.slides.add({layoutId:bodyLayout.id});s.background.fill=C.paper;fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subSlot,subtitle);fillLayoutSlot(s,sourceSlot,source);notes(s,index);return s;}
function chartStyle(c){applyPresentationChartFont(c,{fontFamily:FONT});return c;}
// Excel stores at most fifteen significant digits; keep a one-digit margin.
// Original full-precision results remain in the sourced JSON/CSV inputs.
const N=v=>Number(Number(v).toPrecision(14));
const labels={typeface:FONT,fontSize:'14pt',fill:C.muted};
const grid={style:'solid',fill:C.rule,width:1};
const common={hasLegend:false,chartFill:'none',chartLine:noLine,plotAreaFill:'none',plotAreaLine:noLine};
// Cover: the project's own minimal academic pitch motif, with editable type.
{
 const s=presentation.slides.add({layoutId:coverLayout.id});s.background.fill=C.ink;
 shape(s,'Pitch background','rect',870,0,410,720,'#204D50','none',0);
 shape(s,'Pitch outline','rect',917,74,310,572,'none','#547F78',2);
 line(s,'Halfway line',917,360,310,0,'#547F78',2);
 shape(s,'Centre circle','ellipse',1005,293,134,134,'none','#547F78',2);
 shape(s,'Upper penalty area','rect',984,74,176,95,'none','#547F78',2);
 shape(s,'Lower penalty area','rect',984,551,176,95,'none','#547F78',2);
 for(const [i,x,y] of [[1,992,236],[2,1123,299],[3,1048,431],[4,1180,476]])shape(s,`Illustrative player ${i}`,'ellipse',x,y,17,17,i===2?C.copper:'#A9C6B8','none',0);
 text(s,'Project wordmark','tacticmap',64,62,650,65,34,C.white,true);
 const ct=fillLayoutSlot(s,coverTitle,'Modeling football\ntactical style\nfrom event data');ct.text.color=C.white;
 text(s,'Audience','Yifei Xu\nSI 671 final project',64,516,720,66,20,'#D4E4DC');
 text(s,'Date',DATA.date,64,625,720,30,15,'#B9D3C8',false,{italic:true});notes(s,0);
}
// Motivation and research questions.
{
 const s=body(1,'Can tactical schools survive a measurement test?','An attributed four-quadrant account motivates hypotheses','Sources: Angry Paul account via Salvatore-zz (2024); Xu, tacticmap study, Sections 1-2');
 text(s,'Panel heading','Coaching ideas',64,219,440,40,23,C.ink,true);
 text(s,'Coaches','Guardiola and Klopp\nMourinho and Wenger',64,278,450,102,27,C.teal,true);
 text(s,'Concept scope','Attacking intent and defensive recovery\nprovide a starting vocabulary',64,410,464,92,19);
 text(s,'Provenance limit','The readable account is secondary.\nIt supplies hypotheses, not verified labels.',64,535,464,67,17.5,C.muted);
 line(s,'Column separator',560,219,0,390,C.rule,1);
 const qs=['Which measurements repeat?','Do adjusted groups remain stable?','How do coaching spells differ?','Do richer features add information?'];
 qs.forEach((q,i)=>{const y=224+i*96;text(s,`RQ label ${i+1}`,`RQ${i+1}`,605,y,76,38,17.5,C.teal,true);text(s,`Question ${i+1}`,q,697,y-3,505,62,21.5);});
}
// Data and algorithms are explicit, with the units kept separate.
{
 const s=body(2,'Sixteen observables connect data to mining tasks','Wyscout England 2017/18 and StatsBomb England 2015/16, with selected historical spells','Sources: Pappalardo et al. (2019); Hudl StatsBomb Open Data; Xu, tacticmap study, Sections 3-5');
 text(s,'Dataset summary','20 clubs per reference league     12 verified coaching spells',64,205,1152,45,23,C.teal,true);
 const heads=['Measure','Separate context','Discover','Evaluate'];
 const details=['16 event observables\nTemporal stability\nPooled descriptions','Training club means\nPossession adjustment\nContext sensitivity','Ward and k-means\n20 clubs per league\n100 refitted bootstraps','20-class club recognition\nLogistic / random forest\nTwo-feature baseline'];
 heads.forEach((h,i)=>{const x=64+i*295;text(s,`Stage number ${i+1}`,`0${i+1}`,x,287,100,35,16,C.copper,true);text(s,`Panel heading ${i+1}`,h,x,335,280,42,21.5,C.ink,true);text(s,`Stage details ${i+1}`,details[i],x,403,273,133,17.5);if(i<3)line(s,`Stage rule ${i+1}`,x+278,290,0,235,C.rule,1);});
 line(s,'Temporal split',64,573,1152,0,C.teal,3);
 text(s,'Evaluation split','Earlier fixtures: fit and tune     Later fixtures: 228 team rows per provider',64,593,1152,39,18.5);
}
// Stable raw groups lose agreement after conditioning on possession.
{
 const s=body(3,'Possession adjustment weakens discrete groups','Ward clustering on twenty training club profiles per league','Source: Xu, tacticmap study, Section 6.2 and Appendix A; 100 refitted whole-fixture bootstraps');
 const providers=['wyscout','statsbomb'];const reps=['raw_16','possession_adjusted_15'];
 const c=chartStyle(s.charts.add('bar',{...common,position:{left:64,top:209,width:798,height:385},categories:['Wyscout 2017/18','StatsBomb 2015/16'],
   series:reps.map((rep,i)=>({name:i?'Possession-adjusted':'Raw',values:providers.map(p=>N(DATA.cluster_diagnostics.find(r=>r.provider===p&&r.representation===rep).bootstrap_median_ari)),fill:i?C.teal:C.gray,valuesFormatCode:'0.000'})),
   barOptions:{direction:'column',grouping:'clustered',gapWidth:105},hasLegend:true,legend:{position:'bottom',overlay:false,textStyle:{...labels,fontSize:'14pt'}},
   xAxis:{textStyle:labels,line:noLine},yAxis:{min:0,max:1.1,majorUnit:.25,numberFormatCode:'0.00',textStyle:labels,majorGridlines:grid,line:noLine},
   dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.000',numberFormatSourceLinked:false,textStyle:{typeface:FONT,fontSize:'17.5pt',fill:C.ink}}}));
 text(s,'Panel heading','Median adjusted Rand index',64,181,798,35,17.5,C.ink,true);
 text(s,'Interpretation heading','Conditional groups\nchange across resamples',906,235,310,105,23,C.ink,true);
 text(s,'Interpretation','Raw groups track\npossession dominance.\n\nAt n=20, weak structure\nand limited power remain\npossible explanations.',906,363,310,204,18.5);
 text(s,'Reliability context','Passing indicators are comparatively stable over time',64,610,1152,32,18.5,C.teal,true);
}
// Recognition is a repeatability diagnostic; gain and interval are paired.
{
 const s=body(4,'Richer features retain repeatable club information','StatsBomb 2015/16 random forest, twenty classes and 228 later team rows','Source: Xu, tacticmap study, Section 7; paired whole-fixture bootstrap. Analysis is retrospective exploratory.');
 const baseline=N(DATA.classification.find(r=>r.representation==='two_feature_baseline').accuracy);
 const rich=N(DATA.classification.find(r=>r.representation==='raw_16').accuracy);
 chartStyle(s.charts.add('bar',{...common,position:{left:64,top:220,width:739,height:349},categories:['Two-feature baseline','Raw sixteen features'],
   series:[{name:'Accuracy',values:[baseline,rich],fill:C.teal,points:[{idx:0,fill:C.gray},{idx:1,fill:C.teal}],valuesFormatCode:'0.0%'}],
   barOptions:{direction:'column',grouping:'clustered',gapWidth:160},xAxis:{textStyle:labels,line:noLine},
   yAxis:{min:0,max:.30,majorUnit:.1,numberFormatCode:'0%',textStyle:labels,majorGridlines:grid,line:noLine},
   dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0%',numberFormatSourceLinked:false,textStyle:{typeface:FONT,fontSize:'21pt',bold:true,fill:C.ink}}}));
 text(s,'Panel heading','Paired accuracy gain',867,231,350,42,22,C.ink,true);
 text(s,'Gain',`${(DATA.paired.accuracy_difference*100).toFixed(1)} pp`,867,290,350,92,43,C.teal,true);
 text(s,'Gain interval',`95% interval\n[${(DATA.paired.low*100).toFixed(1)}, ${(DATA.paired.high*100).toFixed(1)}] percentage points`,867,401,350,92,20);
 text(s,'Provider sensitivity','Wyscout evidence is weaker\nand depends on the learner',867,534,350,73,17.5,C.muted);
 text(s,'Recognition scope','Club recognition measures repeatable information, without identifying a coach policy',64,604,1152,41,18.5,C.ink,true);
}
// Native scatter and a separate native historical comparison.
{
 const s=body(5,'Quadrants and historical differences need context','Wyscout full-season descriptions under a fixed training reference','Sources: Xu, tacticmap study, Sections 8-9. Five-field parity screening does not resolve provider, era or league confounding.');
 const clubs=DATA.axes.filter(r=>r.kind==='club_season');const coaches=DATA.axes.filter(r=>r.kind!=='club_season');
 const colors=[C.teal,C.copper,'#68729C','#95875D'];
 const series=[{name:'Twenty clubs',xValues:clubs.map(r=>N(r.attack)),values:clubs.map(r=>N(r.defense)),line:noLine,marker:{symbol:'circle',size:5,fill:C.gray,line:noLine}},
   ...coaches.map((r,i)=>({name:r.coach.split(' ').slice(-1)[0],xValues:[N(r.attack)],values:[N(r.defense)],line:noLine,marker:{symbol:i===1?'diamond':'circle',size:9,fill:colors[i%4],line:noLine}}))];
 chartStyle(s.charts.add('scatter',{...common,position:{left:64,top:245,width:690,height:356},series,scatterOptions:{style:'marker'},hasLegend:true,
   legend:{position:'bottom',overlay:false,textStyle:{typeface:FONT,fontSize:'12pt',fill:C.ink}},
   xAxis:{min:-3,max:3,majorUnit:1,textStyle:labels,majorGridlines:grid,line:{style:'solid',fill:C.muted,width:1}},
   yAxis:{min:-3,max:3,majorUnit:1,textStyle:labels,majorGridlines:grid,line:{style:'solid',fill:C.muted,width:1}}}));
 text(s,'Panel heading','Possession-adjusted coordinates',64,184,690,38,18.5,C.ink,true);
 text(s,'Vertical axis label','Defensive activity (training SD)',64,220,690,28,14.5,C.muted);
 text(s,'Horizontal axis label','Recovery progression (training SD)',64,604,690,28,14.5,C.muted,false,{alignment:'center'});
 text(s,'Panel heading 2','Klopp: defensive activity',813,201,403,35,20,C.ink,true);
 const klopp=coaches.find(r=>r.population_id==='klopp_liverpool_2017');
 text(s,'Klopp interval',`${klopp.defense.toFixed(2)}  [${klopp.defense_low.toFixed(2)}, ${klopp.defense_high.toFixed(2)}]`,813,248,403,54,26,C.teal,true);
 text(s,'Interval scope',`95% marginal interval, training SD\n${klopp.matches} verified appearances\nDescribes defensive actions`,813,310,403,79,16.5,C.muted);
 text(s,'Panel heading 3',"Guardiola's wide-pass share",813,403,403,35,20,C.ink,true);
 chartStyle(s.charts.add('bar',{...common,position:{left:813,top:448,width:403,height:175},categories:['Barcelona 2010/11','City 2017/18'],
   series:[{name:'Wide-pass share',values:[N(DATA.historical.barcelona_value),N(DATA.historical.city_value)],fill:C.teal,points:[{idx:0,fill:C.gray},{idx:1,fill:C.teal}],valuesFormatCode:'0.0%'}],
   barOptions:{direction:'column',grouping:'clustered',gapWidth:180},xAxis:{textStyle:{typeface:FONT,fontSize:'12pt',fill:C.ink},line:noLine},
   yAxis:{min:0,max:.5,majorUnit:.25,numberFormatCode:'0%',textStyle:{typeface:FONT,fontSize:'11pt',fill:C.muted},majorGridlines:grid,line:noLine},
   dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0%',numberFormatSourceLinked:false,textStyle:{typeface:FONT,fontSize:'16pt',fill:C.ink}}}));
 text(s,'Axis scope','Zero is the training reference; points are descriptive estimates',64,634,690,24,12.5,C.muted);
 text(s,'Historical sample',`Barcelona n=${DATA.historical.barcelona_matches}; City n=${DATA.historical.city_matches}, screened field`,813,634,403,24,12.5,C.muted);
}
// Actual accepted interface screenshot, followed by the recorded live interaction.
{
 const s=body(6,'An offline explorer makes the evidence inspectable','Profiles, uncertainty, supported comparisons and mining diagnostics','Source: tacticmap software v0.2.0, author-accepted PR23; the screenshot shows the actual offline application');
 s.images.add({blob:new Uint8Array(await fs.readFile(path.join(ROOT,'reports/software_v1/screenshots/07-report-preview.png'))),contentType:'image/png',position:{left:64,top:191,width:782,height:440},fit:'contain',alt:'Actual offline tacticmap profile interface'});
 text(s,'Panel heading','156 period-specific profiles',883,226,333,70,23,C.teal,true);
 text(s,'Software scope','40 complete club seasons\n12 verified coaching spells\nThree period selections',883,320,333,126,18.5);
 text(s,'Inspection boundary','Counts and units stay visible.\nMissing intervals stay unestimated.\nUnsupported comparisons return\nan explanation.',883,482,333,133,17.5);
}
// Conclusion and visible authorship/AI attribution.
{
 const s=body(7,'Continuous profiles are the supported modeling layer','The next tests concern new seasons and identifiable behavior','Source: Xu, tacticmap study, Section 10; software v0.2.0. Code, data provenance and detailed references accompany the report.');
 text(s,'Main finding','Useful continuous\ntactical profiles',64,231,690,142,35,C.teal,true);
 text(s,'Conclusion detail','Adjusted discrete schools remain weak\nin these samples',64,414,690,91,23,C.ink);
 text(s,'Panel heading','Specific follow-up',844,226,372,44,23,C.ink,true);
 text(s,'Follow-up','Reserve a prospective season\n\nCollect coach-linked tracking\nbefore estimating game controls',844,301,372,196,20);
 text(s,'Author contribution','Concept, research objectives and overall design: Yifei Xu',64,564,1152,27,12.5,C.ink);
 text(s,'AI disclosure','OpenAI Codex assisted with elaboration, methods, code, analysis, writing and presentation preparation',64,601,1152,36,11,C.muted);
}
// Check headings before export and retain an authoring snapshot for provenance.
const headingTexts=[];
for(const s of presentation.slides.items)for(const sh of s.shapes.items){if(/Title|Subtitle|Panel heading/.test(sh.name||'')){const value=String(sh.text||'');if(/\.\s*$/.test(value))throw new Error(`Heading ends in a period: ${value}`);headingTexts.push(value);}}
await fs.writeFile(path.join(TMP,'heading_review.json'),JSON.stringify(headingTexts,null,2));
for(let i=0;i<presentation.slides.items.length;i++){
 const image=await presentation.export({slide:presentation.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(TMP,`slide-${i+1}.png`),new Uint8Array(await image.arrayBuffer()));
}
const candidate=path.join(TMP,'candidate.pptx');await (await PresentationFile.exportPptx(presentation)).save(candidate);
const mapped=spawnSync(PYTHON,[path.join(OUT,'validate_materials.py'),'--chart-sources',candidate],{encoding:'utf8'});
if(mapped.status!==0)throw new Error(mapped.stderr);
const chartSources=JSON.parse(mapped.stdout);
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:path.join(OUT,'tacticmap_five_minute.pptx'),
 pythonExecutable:PYTHON,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry'],
 requiredNativeChartOwnerSlides:[4,5,6],requiredNativeTableOwnerSlides:[],materializeLiteralChartWorkbooks:true,chartSources,
 fontPolicy:{basis:'default'},verifyArtifactToolImport:true,receiptPath:path.join(TMP,'validation.json')});
console.log(JSON.stringify({font:FONT,slides:8,output:'presentation/tacticmap_five_minute.pptx',validation:result},null,2));
