"""Verify media decoding, artifact consistency and create a release receipt."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import wave

import numpy as np
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ffmpeg=subprocess.check_output([str(ROOT/"artifacts/repro_env/Scripts/python.exe"),"-c","import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],text=True).strip()
    video=ROOT/"reports/project_presentation.mp4"
    info=subprocess.run([ffmpeg,"-hide_banner","-i",str(video)],capture_output=True,text=True).stderr
    match=re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)",info)
    duration=sum(float(v)*scale for v,scale in zip(match.groups(),[3600,60,1]))
    assert 299.8<=duration<=300.2, duration
    assert "Audio: aac" in info and "Video: h264" in info
    subprocess.run([ffmpeg,"-v","error","-i",str(video),"-f","null","-"],check=True,capture_output=True)
    frames=ROOT/"artifacts/walkthrough/decoded"
    frames.mkdir(exist_ok=True)
    for i,t in enumerate([10,50,95,130,165,205,250,285]):
        subprocess.run([ffmpeg,"-y","-v","error","-ss",str(t),"-i",str(video),"-frames:v","1",str(frames/f"frame_{i}.png")],check=True)
    rms=[]
    for path in sorted((ROOT/"artifacts/walkthrough").glob("scene_*.wav")):
        with wave.open(str(path),"rb") as wav:
            assert wav.getsampwidth()==2
            signal=np.frombuffer(wav.readframes(wav.getnframes()),dtype=np.int16).astype(float)/32768
        rms.append(float(np.sqrt(np.mean(signal**2))))
    assert len(rms)==8 and min(rms)>.005
    pdf=PdfReader(ROOT/"reports/final_report.pdf")
    assert len(pdf.pages)==13
    text="\n".join(p.extract_text() for p in pdf.pages)
    assert "[AP01]" in text and "[R09]" in text and "[S01]" in text
    assert "\ufffd" not in text and "\u25a0" not in text
    lock=json.loads((ROOT/"reports/evaluation_lock.json").read_text())
    assert digest(ROOT/"models/fitted_models.json")==lock["hashes"]["model_sha256"]
    versions={name:importlib.metadata.version(name) for name in ["numpy","pandas","scipy","scikit-learn","matplotlib","pyarrow","reportlab","pytest","pypdf"]}
    artifacts=["reports/final_report.pdf","reports/project_presentation.mp4","reports/presentation_captions.srt","models/fitted_models.json","configs/model_protocol.json","configs/cohorts.json","configs/simulation_protocol.json"]
    result={"release":"tacticmap-research-v1", "research_date":"2026-12-09", "base_numerical_commit":"7e5c8cb", "versions":versions,"report_pages":len(pdf.pages),"video_duration_seconds":duration,"video_full_decode":"passed", "audio_rms_per_scene":rms,"fitted_export_matches_evaluation_lock":True,"artifact_sha256":{p:digest(ROOT/p) for p in artifacts}, "source_manifests":{p.name:digest(p) for p in (ROOT/"data").glob("*download_manifest.json")},"course_submission":"not performed; exact Canvas cutoff and author review unverified", "visual_inspection":"See reports/visual_review.json; automated checks do not replace page/frame inspection."}
    (ROOT/"reports/delivery_receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"pages":len(pdf.pages),"duration":duration,"video_decode":"passed","audio_signal":"present in all 8 scenes","model_export":"hash matched"}))


if __name__=="__main__":
    main()
