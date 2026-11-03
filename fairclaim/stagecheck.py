"""Preflight before a live demo: python -m fairclaim stagecheck   (BRAIN=ollama to also test the local model).

Answers one question: is it safe to run live, or should you present from recordings? Prints PASS/WARN/FAIL lines and a verdict."""
from __future__ import annotations

import json
import os
import socket
import statistics
import time
import urllib.request
from pathlib import Path

from .receipt import ocr_available

SAMPLES = [
    ("Your money is being returned to your card today.", "refund_claimed"),
    ("The courier reports a clean handover; the screen was cracked afterwards.", "denied_post_delivery"),
    ("We can give you store credit worth half the price.", "partial_offer"),
    ("Could you tell us the serial number and send a short video of the fault?", "request_info"),
    ("We have escalated your ticket to the relevant team.", "stall"),
]


def _port_free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


def run() -> int:
    from .server import RECORDINGS, all_scenarios, execute
    lines, fails, warns = [], 0, 0

    def say(level: str, text: str) -> None:
        nonlocal fails, warns
        fails += level == "FAIL"
        warns += level == "WARN"
        lines.append(f"{level:<5} {text}")
        print(lines[-1], flush=True)

    # 0. the live model first, so the cold-start time is real (scenario runs below would warm it)
    if os.environ.get("BRAIN") == "ollama":
        model = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
        try:
            tags = json.load(urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5))
            names = [m["name"] for m in tags.get("models", [])]
            say("PASS" if model in names else "FAIL", f"ollama is running; model {model} " + ("is installed" if model in names else f"is NOT installed (have: {', '.join(names)})"))
            if model in names:
                from .brain import OllamaBrain
                brain = OllamaBrain()
                t = time.time()
                brain.classify("warm-up message: please wait")
                say("PASS" if time.time() - t < 120 else "WARN", f"cold start {time.time() - t:.0f}s (warm the model BEFORE you go on stage)")
                times, right = [], 0
                for text, truth in SAMPLES:
                    t = time.time()
                    got = brain.classify(f"(ref {time.time_ns() % 100000}) {text}")   # unique text: bypasses the result cache
                    times.append(time.time() - t)
                    right += got == truth
                med, worst = statistics.median(times), max(times)
                say("PASS" if worst < 8 else "WARN", f"warm latency median {med:.1f}s, worst {worst:.1f}s (stage threshold 8s)")
                say("PASS" if right >= 4 else "WARN", f"{right}/{len(SAMPLES)} spot-check messages classified correctly")
        except Exception as e:                                   # noqa: BLE001
            say("FAIL", f"ollama not reachable on localhost:11434 ({type(e).__name__}). Start it with: ollama serve")
    else:
        say("WARN", "BRAIN is not 'ollama': the language layer is the offline rule engine (set BRAIN=ollama to test the live model)")

    # 1. every scenario runs live, ends cleanly, and matches its recording
    ids = list(all_scenarios())
    t0 = time.time()
    for sid in ids:
        try:
            live = execute(sid)
        except Exception as e:                                   # noqa: BLE001 - a preflight must report, not crash
            say("FAIL", f"scenario {sid} crashed: {type(e).__name__}: {e}")
            continue
        rec_path = RECORDINGS / f"{sid}.json"
        if not live["chain_valid"]:
            say("FAIL", f"{sid}: audit chain broken")
        elif not rec_path.exists():
            say("FAIL", f"{sid}: no recording (run python -m fairclaim record)")
        else:
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            same = rec["outcome"] == live["outcome"] and len(rec["events"]) == len(live["events"])
            say("PASS" if same else "WARN", f"{sid}: live {live['outcome']} in {live['days']}d" +
                ("" if same else f" (recording says {rec['outcome']}, {len(rec['events'])} events vs {len(live['events'])}: re-record)"))
    say("PASS", f"all {len(ids)} scenarios ran live in {time.time() - t0:.1f}s")

    # 2. environment
    say("PASS" if _port_free(8000) else "WARN", "port 8000 is free" if _port_free(8000) else "port 8000 is busy: use --port 8001 or stop the other server")
    say("PASS" if ocr_available() else "WARN", "offline receipt OCR available" if ocr_available() else "receipt OCR unavailable (Windows only): the receipt scenario uses its text fixture")

    verdict = ("NO-GO: fix the FAIL lines before you present." if fails else
               "GO for live, with replay mode (FAIRCLAIM_REPLAY=1) as your fallback." if not warns else
               "GO with care: read the WARN lines, and keep replay mode ready.")
    print("\nVERDICT:", verdict)
    return 1 if fails else 0
