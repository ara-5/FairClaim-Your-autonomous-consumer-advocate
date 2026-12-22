# Demo video (target: under 2:00)

Ready-made assets in `docs/` (built by `video/build_video.py`, all from replay mode so nothing can fail):

| File | What it is |
|---|---|
| `demo_screen_clean.mp4` | The screen recording only: no captions, no sound. **Record your own voice over this one.** |
| `voiceover_script.txt` | The narration with the time each line should start. 1:28 total. |
| `demo_narrated_draft.mp4` | **The submission video**: same footage with captions and a synthetic voice (Piper, `en_US-ljspeech-high`, public domain). |
| `demo_voiceover.srt` | Timed English subtitles, for the submission form or a video editor. |

## Make your own voice-over (about 20 minutes)
1. Open `demo_screen_clean.mp4` next to `voiceover_script.txt`. Read each line when its time arrives.
2. Record the audio separately in a quiet room (phone voice-memo is fine). Speak slower than feels natural; leave a
   short pause between lines. Do two takes.
3. Lay the audio over the clean video in any editor (Clipchamp, DaVinci Resolve, CapCut, or
   `ffmpeg -i demo_screen_clean.mp4 -i voice.m4a -c:v copy -c:a aac -shortest final.mp4`).
4. Add `demo_voiceover.srt` as captions. Arabic captions are a bonus if you have a reviewer.
5. Check that it plays on a phone and is under 2:00.

`demo_narrated_draft.mp4` is already a complete video. The voice is synthetic: Piper's LJ Speech voice, whose dataset and
model are public domain (voices trained on research-only or non-commercial data, such as `lessac` or `ryan`, were ruled
out for a competition entry). Its narration was checked by transcribing the finished video with Whisper: every word
matched apart from "FairClaim" heard as "fair claim", numbers written as digits, and two words in the injection line
(the captions show them correctly). Record your own voice if you prefer; a real voice is usually more convincing.

## What the video shows (and why)
| Time | Shows | Proves |
|---|---|---|
| 0:01 | Laptop dispute goal | The problem, in one sentence |
| 0:08 | Route, facts labelled verified/claimed, approval | It owns the case and asks before acting |
| 0:20 | Seller blames the customer; asks for the unboxing video | It adapts to a changed story |
| 0:31 | "Refunded" claim, then the bank ledger | It does not believe words, only money |
| 0:40 | Receipt photo read offline, hidden orders removed | New paperwork input, still untrusted |
| 0:50 | Hidden instructions in a seller email, blocked | The trust layer |
| 0:59 | Arabic, right to left | Local relevance |
| 1:06 | 40 / 40 vs 0 / 40 red-team card | A measured claim, with its limit on the card |
| 1:17 | Close card | The one sentence to remember |

## Rules for this video
- Do not add market-size claims, "AI-powered" slogans, or any number you have not measured.
- Do not say it was tested on real sellers or real people: it was not. The red-team card carries the limit; say it aloud
  if you are asked.
- If the approval-screen study ([STUDY.md](STUDY.md)) has real results by then, replace the 1:22 segment's last line with
  the measured catch rates.

## Rebuild after changing the UI
```bash
python -m fairclaim record
FAIRCLAIM_REPLAY=1 python -m uvicorn fairclaim.server:app --port 8800
PIPER_VOICE=en_US-ljspeech-high.onnx PIPER_PYTHON=<python with piper-tts> python video/build_video.py --port 8800
# needs playwright + Edge and ffmpeg; without PIPER_VOICE it falls back to Windows' Zira voice
```

## Recording checklist (if you re-record by hand instead)
- [ ] Replay mode on, internet off, notifications off, no personal tabs visible.
- [ ] Browser zoom ~110%, window cropped, 1080p.
- [ ] Audio recorded separately in a quiet room; trim silences.
- [ ] English captions (the submission is English-only).
