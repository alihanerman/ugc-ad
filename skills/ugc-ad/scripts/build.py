#!/usr/bin/env python3
"""Render a vertical UGC ad from a film.toml: actor clip + screen recordings + captions + music/SFX -> MP4.

Usage: build.py path/to/film.toml [--only-silent]
Text layers are HTML pages rendered frame by frame with headless Chrome; everything else is ffmpeg.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, tomllib
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
W_, H_, FPS = 720, 1280, 24


def find_chrome():
    pw = sorted(pathlib.Path.home().glob("Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")) + \
         sorted(pathlib.Path.home().glob(".cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"))
    for c in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium", shutil.which("google-chrome"),
              shutil.which("chromium"), shutil.which("chromium-browser"), *map(str, reversed(pw))):
        if c and pathlib.Path(c).exists(): return c
    sys.exit("Chrome/Chromium not found. Set CHROME=/path/to/chrome.")


def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


def probe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


uri = lambda p: pathlib.Path(p).resolve().as_uri()
CIRC = lambda r: f"format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='if(lte(hypot(X-W/2,Y-H/2),{r}),255,0)'"
V = f"scale={W_}:{H_}:force_original_aspect_ratio=increase,crop={W_}:{H_},setsar=1,fps={FPS}"
ENC = ["-an", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]

ANIM_JS = """<script>
const T=parseFloat(location.hash.slice(1)||'0');
const cl=x=>Math.max(0,Math.min(1,x)), p=(t0,d)=>cl((T-t0)/d);
const back=x=>{const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}, out=x=>1-Math.pow(1-x,3);
document.querySelectorAll('[data-in]').forEach(e=>{const t0=+e.dataset.in, t1=e.dataset.out?+e.dataset.out:1e9;
  if(T<t0||T>=t1){e.style.display='none';return} const k=p(t0,.25); e.style.opacity=cl(k*2.5);
  const m=e.dataset.fx||'pop', base=e.dataset.base||'';
  if(m==='pop') e.style.transform=`${base} translateY(${(1-out(k))*30}px) scale(${.7+.3*back(k)})`;
  if(m==='up') e.style.transform=`${base} translateY(${(1-out(p(t0,.4)))*(+e.dataset.d||200)}px)`;
  if(m==='left') e.style.transform=`${base} translateX(${(1-out(p(t0,.4)))*-500}px)`;
});
if(window.scene) window.scene(T,p,out,back,cl);
</script>"""


class Film:
    def __init__(self, toml_path):
        self.path = pathlib.Path(toml_path).resolve()
        self.root = self.path.parent
        self.c = tomllib.loads(self.path.read_text())
        self.cache = self.root / self.c.get("cache", "_cache")
        for d in ("html", "frames", "seg"): (self.cache / d).mkdir(parents=True, exist_ok=True)
        self.chrome = find_chrome()
        b = self.c.get("brand", {})
        self.bg, self.accent, self.accent2 = b.get("bg", "#1B141A"), b.get("accent", "#E8B9A8"), b.get("accent2", "#B98A7A")
        self.muted, self.text = b.get("muted", "#B9A8A3"), b.get("text", "#F7EDE8")
        g = self.c.get("grade", {})
        self.grade = {k: ("," + v if v else "") for k, v in g.items()}
        self.screen_vf = self.c.get("screen", {}).get("vf", f"scale={W_}:-2,crop={W_}:{H_}:0:200,setsar=1,fps={FPS}")
        self.face = {"crop": "440:440:40:170", "size": 230, "x": 460, "y": 34, **self.c.get("face", {})}
        fonts = self.c.get("fonts", {}).get("dir")
        self.fonts = (self.root / fonts) if fonts else HERE.parent / "fonts"
        self.sources = {k: self.root / v for k, v in self.c.get("sources", {}).items()}
        self.head = self._head()

    def src(self, key):
        p = self.sources.get(key, self.root / key)
        if not p.exists(): sys.exit(f"missing source: {key} -> {p}")
        return p

    def _head(self):
        F = self.fonts
        return f"""<!doctype html><html lang="en"><meta charset=utf-8><style>
@font-face{{font-family:Bebas;src:url({uri(F/'bebas-neue-latin-400-normal.woff2')})}}
@font-face{{font-family:Inter;font-weight:600;src:url({uri(F/'inter-latin-600-normal.woff2')})}}
@font-face{{font-family:Mont;font-weight:600;src:url({uri(F/'montserrat-latin-600-normal.woff2')})}}
*{{margin:0;box-sizing:border-box}}html,body{{width:{W_}px;height:{H_}px;overflow:hidden;background:BG;font-family:Inter,sans-serif;color:{self.text}}}
.tt{{position:absolute;left:40px;right:40px;text-align:center;font-family:Inter;font-weight:600;font-size:56px;line-height:1.12;color:#fff;
 text-shadow:-3px -3px 0 #000,3px -3px 0 #000,-3px 3px 0 #000,3px 3px 0 #000,0 3px 0 #000,0 -3px 0 #000,3px 0 0 #000,-3px 0 0 #000,0 6px 14px rgba(0,0,0,.5)}}
.pill{{position:absolute;left:50%;transform:translateX(-50%);background:rgba(27,20,26,.82);color:#fff;font-family:Inter;font-weight:600;font-size:30px;padding:12px 26px;border-radius:40px}}
.chip{{position:absolute;top:56px;left:30px;background:{self.accent};color:{self.bg};font-family:Mont;font-weight:600;font-size:26px;letter-spacing:3px;padding:12px 22px;border-radius:30px}}
</style><body>BODY{ANIM_JS}"""

    # ---------- primitives ----------
    def html(self, name, body, bg=None):
        f = self.cache / "html" / f"{name}.html"
        f.write_text(self.head.replace("BG", bg or self.bg).replace("BODY", body)); return f

    def _shot(self, a):
        f, t, out, transparent = a
        d = tempfile.mkdtemp(prefix="ugc")
        cmd = [self.chrome, *([] if "headless-shell" in self.chrome else ["--headless=new"]), "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}",
               f"--window-size={W_},{H_}", "--virtual-time-budget=1500", f"--screenshot={out}"]
        if transparent: cmd.append("--default-background-color=00000000")
        subprocess.run(cmd + [f"{f.as_uri()}#{t:.4f}"], check=True, capture_output=True); shutil.rmtree(d, ignore_errors=True)

    def frames(self, name, f, dur, transparent):
        fd = self.cache / "frames" / name; shutil.rmtree(fd, ignore_errors=True); fd.mkdir(parents=True)
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(self._shot, [(f, i / FPS, fd / f"{i:04d}.png", transparent) for i in range(max(1, round(dur * FPS)))]))
        return fd

    def seg(self, name, src_filter, inputs, dur, over=None):
        o = self.cache / "seg" / f"{name}.mp4"; args = [*inputs]
        if over:
            idx = sum(1 for x in inputs if x == "-i")
            args += ["-framerate", FPS, "-i", over / "%04d.png"]
            fc = f"{src_filter};[{idx}]tpad=stop_mode=clone:stop_duration={dur}[t];[b][t]overlay=shortest=1[o]"
        else: fc = src_filter.replace("[b]", "[o]")
        ff(*args, "-filter_complex", fc, "-map", "[o]", "-t", dur, *ENC, o); return o

    def overlay(self, s, name):
        """Transparent text layer for a shot: chip, caption, pill and/or custom html. None if the shot has none."""
        parts, dur = [], s.get("overlay_dur", 0.6)
        if "caption" in s:
            parts.append(f'<div class=tt data-in="0.04" style="top:{s.get("caption_y", 170)}px">{s["caption"]}</div>')
        if "chip" in s: parts.append(f'<div class=chip>{s["chip"]}</div>')
        if "pill" in s:
            out = f' data-out="{s["pill_out"]}"' if "pill_out" in s else ""
            parts.append(f'<div class=pill data-in="0"{out} data-base="translateX(-50%)" style="top:{s.get("pill_y", 580)}px">{s["pill"]}</div>')
        if "html" in s: parts.append((self.root / s["html"]).read_text())
        if not parts: return None
        return self.frames(f"ov_{name}", self.html(f"ov_{name}", "".join(parts), "transparent"), dur, True)

    def anim(self, name, body, dur):
        fd = self.frames(name, self.html(name, body), dur, False)
        o = self.cache / "seg" / f"{name}.mp4"; ff("-framerate", FPS, "-i", fd / "%04d.png", "-vf", V, *ENC, o); return o

    # ---------- shot types ----------
    def dur(self, s):
        return s["to"] - s["from"] if "from" in s else s["dur"]

    def shot_actor(self, s, n):
        a, d = s["from"], self.dur(s)
        return self.seg(n, f"[0]trim={a}:{a + d},setpts=PTS-STARTPTS,{V}{self.grade.get('actor', '')}[b]",
                        ["-i", self.src(s.get("source", "actor"))], d, self.overlay(s, n))

    def shot_screen(self, s, n):
        a, d = s["at"], self.dur(s)
        return self.seg(n, f"[0]trim={a}:{a + d},setpts=PTS-STARTPTS,{self.screen_vf}{self.grade.get('screen', '')}{s.get('vf', '')}[b]",
                        ["-i", self.src(s["source"])], d, self.overlay(s, n))

    def shot_screen_face(self, s, n):
        a, d, fa, F = s["at"], self.dur(s), s["from"], self.face
        size, ring = F["size"], F["size"] + 12
        fc = (f"[0]trim={a}:{a + d},setpts=PTS-STARTPTS,{self.screen_vf}{self.grade.get('screen', '')}[bg];"
              f"[1]trim={fa}:{fa + d},setpts=PTS-STARTPTS,crop={F['crop']},scale={size}:{size},fps={FPS}{self.grade.get('actor', '')},{CIRC(size // 2 - 1)}[face];"
              f"color=white:s={ring}x{ring}:r={FPS}:d={d},{CIRC(ring // 2 - 1)}[ring];"
              f"[bg][ring]overlay={F['x'] - 6}:{F['y'] - 6}[r1];[r1][face]overlay={F['x']}:{F['y']}[b]")
        return self.seg(n, fc, ["-i", self.src(s["source"]), "-i", self.src(s.get("face_source", "actor"))], d, self.overlay(s, n))

    def shot_still(self, s, n):
        d = self.dur(s)
        z = f"zoompan=z='1.0+0.0012*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W_}x{H_}:fps={FPS}"
        prep = s.get("prep", "scale=1440:-2,crop=1440:2560:0:400")
        return self.seg(n, f"[0]{prep},{z},setsar=1{self.grade.get('screen', '')}[b]",
                        ["-loop", "1", "-t", d, "-i", self.src(s["image"])], d, self.overlay(s, n))

    def _img(self, item, n, i):
        if isinstance(item, str): return uri(self.src(item))
        o = self.cache / "frames" / f"{n}-{i}.png"
        ff("-i", self.src(item["image"]), "-vf", item.get("vf", "null") + self.grade.get(item.get("grade", ""), ""), o)
        return uri(o)

    def shot_grid(self, s, n):
        imgs = [self._img(it, n, i) for i, it in enumerate(s["images"])]
        k = len(imgs); step = 0.6
        cards = "".join(
            f'<div data-in="{0.15 + i * 0.12}" data-fx="up" data-d="120" style="flex:1;height:760px;border-radius:26px;overflow:hidden;'
            f'position:relative;background:url({img}) center 30%/cover;border:5px solid transparent" id=k{i}><div id=n{i} '
            f'style="position:absolute;bottom:18px;left:50%;transform:translateX(-50%);width:84px;height:84px;border-radius:50%;'
            f'background:#fff;color:{self.bg};font-family:Bebas;font-size:66px;line-height:88px;text-align:center">{i + 1}</div></div>'
            for i, img in enumerate(imgs))
        all_at = 0.9 + k * step
        body = (f'<div class=tt data-in="0.05" style="top:90px;font-size:84px">{s.get("title", "1, 2 or 3?")}</div>'
                f'<div style="position:absolute;top:260px;left:24px;right:24px;display:flex;gap:12px">{cards}</div>'
                + (f'<div class=tt data-in="{all_at + 0.2:.1f}" data-fx="up" data-d="60" style="top:1080px;font-size:40px">{s["footer"]}</div>' if "footer" in s else "")
                + f"""<script>window.scene=(T,p)=>{{[...Array({k}).keys()].forEach(i=>{{const on=T>=0.9+i*{step}&&T<0.9+(i+1)*{step},all=T>={all_at};
 const k=document.getElementById('k'+i),n=document.getElementById('n'+i);
 k.style.borderColor=on||all?'{self.accent}':'transparent';n.style.background=on?'{self.accent}':'#fff';
 k.style.filter=on||all||T<0.9?'none':'brightness(.55)'}})}}</script>""")
        return self.anim(n, body, self.dur(s))

    def shot_end(self, s, n):
        lines = s.get("lines", [])
        big = "".join(f'<div data-in="{0.15 * i:.2f}" data-fx="left" style="font-size:112px{";color:" + self.accent2 if i % 2 else ""}">{t}</div>'
                      for i, t in enumerate(lines))
        body = (f'<div style="position:absolute;top:400px;left:0;right:0;text-align:center;font-family:Bebas;line-height:.95">{big}'
                f'<div data-in="0.45" data-fx="up" data-d="60" style="font-family:Mont;font-weight:600;font-size:46px;letter-spacing:10px;margin-top:90px">{s.get("brand", "")}</div>'
                f'<div data-in="0.6" data-fx="up" data-d="60" style="font-family:Mont;font-weight:600;font-size:28px;color:{self.muted};margin-top:26px">{s.get("cta", "")}</div></div>')
        return self.anim(n, body, self.dur(s))

    def shot_html(self, s, n):
        return self.anim(n, (self.root / s["html"]).read_text(), self.dur(s))

    # ---------- film ----------
    def build(self, silent_only=False):
        shots = self.c["shot"]
        parts = []
        for s in shots:
            n = s["name"]; t = s["type"]
            fn = getattr(self, f"shot_{t}", None)
            if not fn: sys.exit(f"unknown shot type '{t}' in shot '{n}'")
            print(f"  {n:<12} {t:<12} {self.dur(s):5.2f}s", flush=True)
            parts.append((n, t, fn(s, n)))
        lst = self.cache / "list.txt"; lst.write_text("".join(f"file '{p}'\n" for _, _, p in parts))
        silent = self.cache / "silent.mp4"; ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent)
        t, at, kinds = 0.0, {}, {}
        for n, k, p in parts:
            at[n] = t; d = probe_dur(p); t += d; kinds[k] = kinds.get(k, 0) + d
        total = t
        report = {"total": round(total, 3), "shots": {n: round(v, 3) for n, v in at.items()},
                  "seconds_by_type": {k: round(v, 2) for k, v in kinds.items()},
                  "screen_share": round(sum(v for k, v in kinds.items() if k.startswith("screen") or k == "still") / total, 3),
                  "card_share": round(sum(v for k, v in kinds.items() if k in ("grid", "end", "html")) / total, 3),
                  "cuts": len(parts) - 1}
        (self.cache / "report.json").write_text(json.dumps(report, indent=2))
        out = self.root / self.c.get("output", "final.mp4")
        if silent_only or "audio" not in self.c:
            shutil.copy(silent, out); print(out, report); return
        self.mix(silent, at, total, out)
        print(out, json.dumps(report))

    def mix(self, silent, at, total, out):
        A = self.c["audio"]; sfx = A.get("sfx", {})
        inputs = ["-i", silent, "-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        n, f, labels = 2, [], ["[1:a]"]  # silent bed fixes the mix length

        def add(path):
            nonlocal n
            inputs.extend(["-i", self.src(path)]); n += 1; return n - 1

        if "music" in A:
            i = add(A["music"])
            drop_shot, drop = A.get("drop_at_shot"), A.get("music_drop", 0.0)
            off = (at[drop_shot] - drop) if drop_shot else A.get("music_start", 0.0)
            steps = A.get("music_levels", [["", 0.8]])
            vol = f"{steps[-1][1]}"
            for j in range(len(steps) - 2, -1, -1):
                vol = f"if(lt(t,{at[steps[j + 1][0]]:.2f}),{steps[j][1]},{vol})"
            om = int(off * 1000)
            head = f"adelay={om}|{om}," if om >= 0 else f"atrim=start={-off:.3f},asetpts=PTS-STARTPTS,"
            f.append(f"[{i}:a]{head}atrim=0:{total:.3f},volume='{vol}':eval=frame,afade=t=out:st={total - 0.6:.3f}:d=0.6[m]")
            labels.append("[m]")
        if "voice" in A:
            i = add(A["voice"])
            until = A.get("voice_until") or max(s["to"] for s in self.c["shot"] if "to" in s)
            f.append(f"[{i}:a]atrim=0:{until:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={until - 0.3:.3f}:d=0.3,volume={A.get('voice_gain', 1.0)}[v]")
            labels.append("[v]")
        for k, cue in enumerate(A.get("cue", [])):
            name = cue["sfx"]; i = add(sfx[name]["file"])
            ms = int((at[cue["shot"]] + cue.get("offset", 0.0)) * 1000)
            f.append(f"[{i}:a]volume={sfx[name].get('gain', 0.5)},adelay={ms}|{ms}[s{k}]"); labels.append(f"[s{k}]")
        f.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,"
                 f"loudnorm=I={A.get('lufs', -14)}:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.7:level=false[a]")
        ff(*inputs, "-filter_complex", ";".join(f), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-t", f"{total:.3f}", "-movflags", "+faststart", out)


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    Film(sys.argv[1]).build(silent_only="--only-silent" in sys.argv)
