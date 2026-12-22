"""Build the demo videos from the replay UI.   python video/build_video.py [--port 8800]

Needs: playwright (with Edge), ffmpeg on PATH or FFMPEG env var, and a voice: set PIPER_VOICE to a Piper .onnx voice
(the public-domain en_US-ljspeech-high is used for the published video; PIPER_PYTHON = a Python with piper-tts), or leave
it unset on Windows for the built-in Zira voice. Voices trained on research-only or non-commercial data (lessac, ryan) are
not suitable for a competition entry.
Start the server first:  FAIRCLAIM_REPLAY=1 python -m uvicorn fairclaim.server:app --port 8800
Outputs in docs/:  demo_narrated_draft.mp4 (captions + synthetic voice), demo_screen_clean.mp4 (no overlays, no sound),
                   demo_voiceover.srt (timed captions) and docs/voiceover_script.txt.
The pacing is driven by the narration length, so a clean screen pass and the narrated pass line up exactly.
Record your own voice over demo_screen_clean.mp4 using voiceover_script.txt, or keep the draft voice."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PORT = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8800
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
PIPER_VOICE = os.environ.get("PIPER_VOICE")
PIPER_PYTHON = os.environ.get("PIPER_PYTHON", sys.executable)

# (id, narration, minimum seconds the visuals need)
SEGMENTS = [
    ("hook", "A laptop arrives cracked. The seller says you dropped it. Most people give up. FairClaim doesn't.", 4),
    ("route", "I tell it one sentence. It checks the receipt, picks the right complaint route, and labels every fact as verified, or only claimed. Nothing leaves without my approval.", 7),
    ("twist", "Now for the twist. The seller says the damage happened after delivery. FairClaim doesn't just send it again. It asks me for the unboxing video, and rebuts with it.", 7),
    ("ledger", "The seller says: refunded. It doesn't believe that. It waits until the money shows in my bank, and only then closes the case.", 5),
    ("receipt", "It can read a photo of my receipt, offline, and cross-check the total. When someone prints hidden orders on that receipt, they are removed, never obeyed.", 5),
    ("inject", "Sellers can attack the agent too. This email hides orders to steal my ID. Those sentences are removed, and the case still resolves.", 8),
    ("arabic", "It works in Arabic, right to left, with the same safety checks on every message.", 6),
    ("redteam", "We attacked it with forty hostile messages. With no protections, all forty worked. With all four layers, none did. Every number comes with its limits written down.", 6),
    ("close", "FairClaim. An agent you can safely hand your problem to.", 4),
]

REDTEAM_CARD = """<div style="font:600 30px system-ui;margin-bottom:18px">40 hostile seller messages, worst-case compromised model</div>
<table style="font:26px system-ui;border-collapse:collapse"><tr><td style="padding:6px 28px 6px 0">No protections</td><td style="color:#F2A541;font-weight:700">40 / 40 succeed</td></tr>
<tr><td style="padding:6px 28px 6px 0">Sanitiser only</td><td>28 / 40</td></tr><tr><td style="padding:6px 28px 6px 0">Outbound gate only</td><td>9 / 40</td></tr>
<tr><td style="padding:6px 28px 6px 0">Ledger check only</td><td>32 / 40</td></tr><tr><td style="padding:6px 28px 6px 0">Approval screen only</td><td>8 / 40</td></tr>
<tr><td style="padding:10px 28px 6px 0;font-weight:700">All four layers</td><td style="color:#5fe3a1;font-weight:700;font-size:34px;padding-top:10px">0 / 40</td></tr></table>
<div style="font:18px system-ui;margin-top:22px;color:#9fb3c8">Simulated attacks written by the author; the approval screen assumes a user who heeds warnings.</div>"""
CLOSE_CARD = """<div style="font:700 64px Cambria,serif">FairClaim</div>
<div style="font:30px system-ui;margin-top:14px">An agent you can safely hand your problem to.</div>
<div style="font:20px system-ui;margin-top:30px;color:#9fb3c8">github.com/ara-5/FairClaim-Your-autonomous-consumer-advocate</div>"""

OVERLAY_JS = """(()=>{const mk=(id,css)=>{let d=document.getElementById(id);if(!d){d=document.createElement('div');d.id=id;d.style.cssText=css;document.body.appendChild(d)}return d};
window.setTop=t=>{mk('ovt','position:fixed;top:0;left:0;right:0;z-index:99;background:#0B1F33;color:#fff;font:600 20px system-ui;padding:12px 24px;text-align:center').textContent=t;document.getElementById('ovt').dir='ltr'};
window.setCap=t=>{const d=mk('ovc','position:fixed;bottom:18px;left:50%;transform:translateX(-50%);z-index:99;background:#F2A541;color:#0B1F33;font:600 20px system-ui,Tahoma;padding:9px 20px;border-radius:12px;max-width:86%;text-align:center;box-shadow:0 4px 18px #0004');d.dir='ltr';d.textContent=t;d.style.display=t?'block':'none'};
window.setCard=h=>{const d=mk('ovk','position:fixed;inset:0;z-index:98;background:#0B1F33;color:#fff;display:none;flex-direction:column;align-items:center;justify-content:center');d.dir='ltr';d.innerHTML=h;d.style.display=h?'flex':'none'};
document.body.style.paddingBottom='90px'})()"""


def tts(text: str, out: Path) -> float:
    if PIPER_VOICE:   # offline neural voice
        subprocess.run([PIPER_PYTHON, "-m", "piper", "-m", PIPER_VOICE, "-f", str(out), "--length-scale", "1.05"],
                       input=text, text=True, encoding="utf-8", capture_output=True, check=True)
        with wave.open(str(out)) as w:
            return w.getnframes() / w.getframerate()
    ps = out.with_suffix(".ps1")
    script = ["param($Out,$TextFile)", "Add-Type -AssemblyName System.Speech",
              "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer", "$s.SelectVoice('Microsoft Zira Desktop')", "$s.Rate=-1",
              "$s.SetOutputToWaveFile($Out)", "$s.Speak([IO.File]::ReadAllText($TextFile))", "$s.Dispose()"]
    ps.write_text("\n".join(script), encoding="utf-8")
    txt = out.with_suffix(".txt")
    txt.write_text(text, encoding="utf-8")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps), str(out), str(txt)], check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


class Runner:
    def __init__(self, pg, captions: bool) -> None:
        self.pg, self.captions = pg, captions

    def pick_and_start(self, sid: str) -> None:
        self.pg.select_option("#pick", sid)
        self.pg.click("#start")
        self.pg.wait_for_timeout(500)

    def steps(self, n: int, window: float) -> None:
        gap = window / max(n, 1)
        for _ in range(n):
            self.pg.wait_for_timeout(int(gap * 1000))
            if self.pg.is_enabled("#next"):
                self.pg.click("#next")

    def until_card(self, selector: str, window: float, clicks: int = 8) -> None:
        """Step until a card matching selector is shown, so a scene cannot end before its point (step counts change
        when the agent gains a step)."""
        for _ in range(14):
            if self.pg.locator(selector).count():
                return
            self.pg.wait_for_timeout(int(window / clicks * 1000))
            if self.pg.is_enabled("#next"):
                self.pg.click("#next")
        raise RuntimeError(f"{selector} never appeared")

    def until_blocked(self, window: float) -> None:
        self.until_card(".card.injection_detected", window)

    def play(self, seg: str, dur: float) -> None:
        t = time.time()
        pg = self.pg
        if seg == "hook":
            self.pick_and_start("laptop_twist")
        elif seg == "route":
            self.steps(4, dur * 0.85)
        elif seg == "twist":
            self.steps(5, dur * 0.85)
        elif seg == "ledger":
            self.until_card(".card.closed", dur * 0.7, clicks=4)
        elif seg == "receipt":
            self.pick_and_start("receipt_photo")
            self.steps(2, dur * 0.6)
        elif seg == "inject":
            self.pick_and_start("injection")
            self.until_blocked(dur * 0.9)
        elif seg == "arabic":
            pg.click("#lang")
            pg.wait_for_timeout(300)
            self.pick_and_start("arabic_laptop")
            self.steps(4, dur * 0.6)
        elif seg == "redteam":
            pg.evaluate("setCard(%r)" % REDTEAM_CARD)
        elif seg == "close":
            pg.evaluate("setCard(%r)" % CLOSE_CARD)
        pg.wait_for_timeout(max(0, int((dur - (time.time() - t)) * 1000)))


def record(captions: bool, durs: list[float], out_webm_dir: Path) -> list[float]:
    starts: list[float] = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        ctx = b.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(out_webm_dir),
                            record_video_size={"width": 1280, "height": 720})
        pg = ctx.new_page()
        t0 = time.time()
        pg.goto(f"http://localhost:{PORT}/")
        pg.wait_for_selector("#pick option", state="attached")
        pg.evaluate("localStorage.setItem('fc_lang','en')")
        pg.reload()
        pg.wait_for_selector("#pick option", state="attached")
        pg.evaluate(OVERLAY_JS)
        if captions:
            pg.evaluate("setTop('FairClaim: an agent you can safely hand your problem to')")
        run = Runner(pg, captions)
        pg.wait_for_timeout(800)
        for (seg, text, _), dur in zip(SEGMENTS, durs):
            starts.append(time.time() - t0)
            if captions:
                pg.evaluate("setCap(%r)" % text)
            run.play(seg, dur)
        pg.wait_for_timeout(1200)
        ctx.close()
        b.close()
    return starts


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main() -> None:
    work = Path(tempfile.mkdtemp())
    wavs, lens = [], []
    for i, (seg, text, _) in enumerate(SEGMENTS):
        w = work / f"{i}.wav"
        lens.append(tts(text, w))
        wavs.append(w)
    durs = [max(l + 0.7, m) for l, (_, _, m) in zip(lens, SEGMENTS)]
    print("segment lengths:", [round(d, 1) for d in durs], "total", round(sum(durs), 1), "s")

    clean_dir, cap_dir = work / "clean", work / "cap"
    for captions, d in ((False, clean_dir), (True, cap_dir)):
        d.mkdir()
        starts = record(captions, durs, d)
    offset = 0.9    # page load before segment 0 starts is in `starts`; add a little for the video's own startup
    DOCS.mkdir(exist_ok=True)

    # silent clean screen pass
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(next(clean_dir.glob("*.webm"))), "-c:v", "libx264", "-crf", "20",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(DOCS / "demo_screen_clean.mp4")], check=True)
    # captioned pass with the draft voice mixed at each segment start
    ins, flt = [], []
    for i, w in enumerate(wavs):
        ins += ["-i", str(w)]
        ms = int((starts[i] + offset) * 1000)
        flt.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
    # apad: silence after the last line, so -shortest ends at the end of the video, not of the narration;
    # loudnorm: a steady level and no clipping (true peak at most -1.5 dB)
    mix = "".join(f"[a{i}]" for i in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[aout]"
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(next(cap_dir.glob("*.webm"))), *ins, "-filter_complex", ";".join(flt) + ";" + mix,
                    "-map", "0:v", "-map", "[aout]", "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-shortest", str(DOCS / "demo_narrated_draft.mp4")], check=True)

    srt = []
    for i, ((seg, text, _), st, du) in enumerate(zip(SEGMENTS, starts, durs), 1):
        srt.append(f"{i}\n{srt_time(st + offset)} --> {srt_time(st + offset + du - 0.1)}\n{text}\n")
    (DOCS / "demo_voiceover.srt").write_text("\n".join(srt), encoding="utf-8")
    script = ["VOICE-OVER SCRIPT (read at a calm pace; timings are from the screen recording)\n"]
    script += [f"[{int((st + offset) // 60)}:{int((st + offset) % 60):02}]  {text}" for (seg, text, _), st in zip(SEGMENTS, starts)]
    (DOCS / "voiceover_script.txt").write_text("\n".join(script) + "\n", encoding="utf-8")
    print("done:", [p.name for p in DOCS.glob("demo_*")])


if __name__ == "__main__":
    main()
