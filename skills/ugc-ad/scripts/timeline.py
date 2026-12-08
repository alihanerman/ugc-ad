#!/usr/bin/env python3
"""Word timestamps for the actor clip -> phrases -> suggested cut points for film.toml.

Usage: timeline.py actor.mp4 [--out timeline.json] [--gap 0.35] [--model small]
Backend, first one available: whisperx, faster-whisper (local), OpenAI API (OPENAI_API_KEY, model whisper-1).
A phrase ends at a pause longer than --gap or at . ? ! ,  Each cut sits just before the next phrase starts,
so a screen shot that covers a phrase shows while the actor says it.
"""
import argparse, json, os, pathlib, subprocess, sys, tempfile


def words_whisperx(wav, model):
    import whisperx
    m = whisperx.load_model(model, "cpu", compute_type="int8")
    r = m.transcribe(whisperx.load_audio(str(wav)), language="en")
    a, meta = whisperx.load_align_model(language_code="en", device="cpu")
    r = whisperx.align(r["segments"], a, meta, str(wav), "cpu")
    return [{"w": w["word"], "s": w["start"], "e": w["end"]} for s in r["segments"] for w in s.get("words", []) if "start" in w]


def words_faster(wav, model):
    from faster_whisper import WhisperModel
    import numpy as np, wave
    with wave.open(str(wav)) as f: audio = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel(model, device="cpu", compute_type="int8").transcribe(audio, language="en", word_timestamps=True)
    return [{"w": w.word.strip(), "s": float(w.start), "e": float(w.end)} for s in segs for w in s.words]


def words_openai(wav, _model):
    import urllib.request, uuid
    key = os.environ["OPENAI_API_KEY"]; b = uuid.uuid4().hex
    body = b"".join([f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in
                     (("model", "whisper-1"), ("response_format", "verbose_json"), ("timestamp_granularities[]", "word"))])
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.wav\"\r\nContent-Type: audio/wav\r\n\r\n".encode()
    body += pathlib.Path(wav).read_bytes() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://api.openai.com/v1/audio/transcriptions", body,
                                 {"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={b}"})
    r = json.load(urllib.request.urlopen(req))
    return [{"w": w["word"], "s": w["start"], "e": w["end"]} for w in r["words"]]


def transcribe(wav, model):
    for name, fn in (("whisperx", words_whisperx), ("faster-whisper", words_faster), ("openai", words_openai)):
        try:
            if name == "openai" and not os.environ.get("OPENAI_API_KEY"): continue
            w = fn(wav, model); print(f"backend: {name}", file=sys.stderr); return w
        except ImportError:
            continue
    sys.exit("No speech backend. pip install faster-whisper, or set OPENAI_API_KEY.")


def phrases(words, gap):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or nxt["s"] - w["e"] > gap or w["w"].rstrip()[-1:] in ".?!,":
            out.append({"text": " ".join(x["w"].strip() for x in cur), "start": round(cur[0]["s"], 2), "end": round(cur[-1]["e"], 2)})
            cur = []
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("--out", default="timeline.json")
    ap.add_argument("--gap", type=float, default=0.35); ap.add_argument("--model", default="small")
    a = ap.parse_args()
    wav = pathlib.Path(tempfile.mkdtemp()) / "a.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.clip, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    ws = transcribe(wav, a.model)
    ph = phrases(ws, a.gap)
    # cut = 0.1 s before the next phrase, clamped to the middle of the pause
    cuts = [0.0] + [round(max(ph[i]["end"], ph[i + 1]["start"] - 0.1), 2) for i in range(len(ph) - 1)] + [round(ph[-1]["end"] + 0.25, 2)]
    pathlib.Path(a.out).write_text(json.dumps({"words": ws, "phrases": ph, "cuts": cuts}, indent=1))
    for i, p in enumerate(ph):
        print(f"{cuts[i]:6.2f} - {cuts[i + 1]:6.2f}  \"{p['text']}\"")
    print(f"\ncuts = {cuts}\nwrote {a.out}")
