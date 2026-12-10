"""Render a five-minute narrated research-figure walkthrough, with timed captions.

Requires Windows System.Speech and the optional imageio-ffmpeg dependency.
No voice cloning is used. Intermediate audio is deliberately not committed.
"""
import json
from pathlib import Path
import re
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "artifacts/walkthrough"
SCENES = [
    ("From tactical ideas to a measurable model", "Concepts -> observables -> learned styles -> behavioral controls", None, 35,
     "Football tactics are often described through famous coaches and broad schools. My project asks how those descriptions can become an interpretable model grounded in match evidence. The starting point is a four quadrant framework attributed to Angry Paul. Its original provenance is still incomplete, so I treat it as a source of provisional hypotheses. The project connects documented concepts to observable indicators, discovers match styles with hierarchical clustering, and explores a limited executable movement model."),
    ("The evidence covers 1,032 distinct fixtures", "12 coaching-spell profiles; provider definitions remain consequential", "provider_parity", 40,
     "The event analysis includes Wyscout and StatsBomb records, with twelve eligible coaching spell profiles. Sixty four World Cup fixtures are covered by both providers. That overlap lets me check whether the same indicators agree across sources. Only five of sixteen pass the declared comparability screen. I therefore retain separate provider reference populations. Unknown coach identities are excluded from named profiles rather than guessed. The data include multiple Guardiola, Wenger and Klopp seasons, plus Alonso at Leverkusen."),
    ("The mining model learns descriptive match styles", "Training-only transformations; Ward clustering; frozen medoid assignment", "cluster_heatmap", 40,
     "Each team match has sixteen interpretable features describing progression, passing and defensive activity. Fixtures are split chronologically, keeping both teams together. Imputation and scaling use training data only. Ward hierarchical clustering evaluates two through six groups, using silhouette and refitted bootstrap stability. K means is the comparator. Both full hierarchical models select two groups. Saved training medoids assign new matches, with a fixed distance threshold that flags unsupported observations. These groups summarize observed ball use; they are not automatically the four named tactical schools."),
    ("Holdout results do not establish baseline superiority", "Full profiles: 0.75 top-1 in both providers; paired intervals cross zero", "holdout_stability", 35,
     "For evaluation, each held out coaching spell profile is ranked against the eligible training profiles from the same provider. Full feature profiles achieve top one identification of seventy five percent in both datasets. The simple possession and forward pass baseline matches that result in Wyscout and reaches sixty two point five percent in StatsBomb. Paired bootstrap intervals for the differences cross zero. The evidence therefore does not establish superiority. Distributions over just two learned groups also lose detailed profile identity."),
    ("All four quadrant cases remain uncertain", "Proxy agreement is conditional on measurement choices and fixed cutoffs", "quadrants", 35,
     "The quadrant view combines a quick transition index with recorded defensive activity height. The cutoffs come from the training league and remain fixed. All four focal cases are uncertain under the declared rule requiring both marginal intervals to stay on their expected sides. Every attacking interval crosses the boundary. Klopp shows higher recorded defensive activity, but that does not identify the whole defensive line or establish the full quadrant. This result motivates better construct validation rather than moving the cutoffs to fit the expected story."),
    ("Coaching comparisons describe adaptation", "Same-coach and documented professional-tie pairs; no causal inheritance claim", "style_evolution", 40,
     "The historical analysis includes Wenger across Arsenal seasons and Guardiola compared with Alonso, whose professional connection at Bayern is documented by UEFA. All sixteen feature differences and their uncertainty are exported. Wenger's later sample has fewer long passes and more passes per possession, but many differences remain uncertain. Squad, era, opponent and competition are confounded. Historical observations also often fall outside the reference model's training support. Similarity cannot establish that a coach inherited a tactical system."),
    ("Two controls execute a five-second movement model", "Anonymous Metrica tracking: 82 train segments, 71 held-out segments", "simulation_fidelity", 45,
     "The behavioral extension uses two anonymous Metrica games. A small defensive transition model controls pursuit duration and recovery urgency. It is calibrated on eighty two continuous training segments and tested on seventy one segments from another game. Average displacement error is five point zero eight meters, compared with six point three seven for fixed retreat and five point five nine for constant velocity. The paired advantage over constant velocity remains uncertain, and occupancy is not better. This validates a restricted movement mechanism, not famous coach presets or a full match engine."),
    ("The deliverable is reproducible and explicitly bounded", "Code, fitted models, source manifests, report, results and persistent backups", None, 30,
     "The repository saves source versions, checksums, splits, configurations, fitted models and numerical results. Important data have persistent verified backups. The remaining scientific gaps are authenticated original commentary, expert tactical validation and tracking from known coaches across repeated games. This walkthrough uses synthetic English narration. All conclusions should be read within those evidence limits."),
]


def font(size, bold=False):
    candidates = [Path("C:/Windows/Fonts") / ("arialbd.ttf" if bold else "arial.ttf")]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path),size)
    return ImageFont.load_default(size=size)


def timestamp(t):
    ms = round(t * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def prepare():
    WORK.mkdir(parents=True,exist_ok=True)
    rows=[]
    script=["# Five-minute research walkthrough", "", "Author: Yifei Xu. Synthetic English narration using a standard Windows voice. Figures and findings correspond to the December 9, 2026 research release.", ""]
    for i,(title,subtitle,figure,duration,narration) in enumerate(SCENES):
        script.extend([f"## {i+1}. {title} ({duration} seconds)", "", narration, ""])
        sentences=re.split(r"(?<=[.!?])\s+",narration)
        rows.extend({"text":s,"path":str(WORK/f"speech_rate1_{i}_{j}.wav"),"scene":i} for j,s in enumerate(sentences))
        canvas=Image.new("RGB",(1280,720),"white")
        d=ImageDraw.Draw(canvas)
        d.rectangle((0,0,1280,9),fill="#21618c")
        d.text((40,30),title,font=font(32,True),fill="#15374e")
        d.text((40,80),subtitle,font=font(21),fill="#506273")
        if figure:
            picture=Image.open(ROOT/"reports/figures"/(figure+".png")).convert("RGB")
            picture=ImageOps.contain(picture,(1190,520))
            canvas.paste(picture,((1280-picture.width)//2,125+(520-picture.height)//2))
        else:
            lines=(["Documented tactical concepts", "16 observable event indicators", "Learned match groups and spell profiles", "Two-control local movement prototype"] if i==0 else ["Pinned data and reproducible software", "Frozen holdout and uncertainty", "Persistent, checksum-verified evidence", "Next: expert validation and coach-linked tracking"])
            for j,line in enumerate(lines):
                y=155+j*110
                d.rounded_rectangle((135,y,1145,y+80),radius=12,fill="#eaf1f7")
                d.text((165,y+22),line,font=font(27,True),fill="#245878")
        d.text((40,679),f"tacticmap | Yifei Xu | SI 671 | Research release 2026-12-09 | {i+1}/8",font=font(17),fill="#506273")
        canvas.save(WORK/f"scene_{i}.png")
    (WORK/"speech.json").write_text(json.dumps(rows),encoding="utf-8")
    (ROOT/"reports/presentation_script.md").write_text("\n".join(script),encoding="utf-8")
    return rows


def main():
    rows=prepare()
    ps=WORK/"speak.ps1"
    ps.write_text("""$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speaker.SelectVoice('Microsoft Zira Desktop')
$speaker.Rate = 1
$entries = Get-Content -Raw -LiteralPath $args[0] | ConvertFrom-Json
foreach ($entry in $entries) {
    if (-not (Test-Path -LiteralPath $entry.path)) {
        $speaker.SetOutputToWaveFile($entry.path)
        $speaker.Speak($entry.text)
        $speaker.SetOutputToNull()
    }
}
$speaker.Dispose()
""",encoding="utf-8")
    subprocess.run(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-File",str(ps),str(WORK/"speech.json")],check=True)
    try:
        import imageio_ffmpeg
        ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ffmpeg=subprocess.check_output([str(ROOT/"artifacts/repro_env/Scripts/python.exe"),"-c","import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],text=True).strip()
    captions=[]; elapsed=0; number=1; receipts=[]
    for i,(_,_,_,duration,_) in enumerate(SCENES):
        paths=[Path(r["path"]) for r in rows if r["scene"]==i]
        audio=[]; params=None; lengths=[]
        for path in paths:
            with wave.open(str(path),"rb") as wav:
                params=wav.getparams()
                audio.append(wav.readframes(wav.getnframes()))
                lengths.append(wav.getnframes()/wav.getframerate())
        speech=sum(lengths)
        if speech > duration-1:
            raise ValueError(f"Scene {i} exceeds time budget: {speech:.1f} / {duration}; increase voice rate")
        gap=(duration-speech)/(len(paths)+1)
        silence=lambda seconds: b"\0"*(round(seconds*params.framerate)*params.nchannels*params.sampwidth)
        combined=bytearray(silence(gap)); offset=gap
        for row,chunk,length in zip([r for r in rows if r["scene"]==i],audio,lengths):
            captions.extend([str(number),f"{timestamp(elapsed+offset)} --> {timestamp(elapsed+offset+length)}",row["text"],""])
            number+=1; combined.extend(chunk); combined.extend(silence(gap)); offset+=length+gap
        wavpath=WORK/f"scene_{i}.wav"
        with wave.open(str(wavpath),"wb") as wav:
            wav.setparams(params); wav.writeframes(combined)
        outfile=WORK/f"scene_{i}.mp4"
        subprocess.run([ffmpeg,"-y","-loglevel","error","-loop","1","-framerate","12","-i",str(WORK/f"scene_{i}.png"),"-i",str(wavpath),"-t",str(duration),"-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ar","48000",str(outfile)],check=True)
        receipts.append({"scene":i+1,"duration_seconds":duration,"speech_seconds":speech})
        elapsed+=duration
    concat=WORK/"concat.txt"
    concat.write_text("\n".join(f"file 'scene_{i}.mp4'" for i in range(len(SCENES))),encoding="utf-8")
    output=ROOT/"reports/project_presentation.mp4"
    subprocess.run([ffmpeg,"-y","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(output)],check=True)
    (ROOT/"reports/presentation_captions.srt").write_text("\n".join(captions),encoding="utf-8")
    (ROOT/"reports/presentation_receipt.json").write_text(json.dumps({"duration_seconds":elapsed,"voice":"Microsoft Zira Desktop; synthetic standard English voice", "scenes":receipts,"video_bytes":output.stat().st_size,"captions":"presentation_captions.srt","version":"2026-12-09 research release"},indent=2)+"\n",encoding="utf-8")
    print("Saved",output,elapsed,"seconds",flush=True)


if __name__=="__main__":
    main()
